#include "EWConversationData.h"

#include "Dom/JsonObject.h"
#include "Dom/JsonValue.h"
#include "EWSaveSubsystem.h"
#include "ExoworldCore.h"
#include "HAL/IConsoleManager.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"

namespace
{
	TOptional<FEWConversationData>& Instance()
	{
		static TOptional<FEWConversationData> Data;
		return Data;
	}

	/** Een string of een lijst strings (alinea's, gescheiden door een witregel). */
	FText ReadTextField(const FJsonObject& Object, const TCHAR* Field)
	{
		FString Value;
		if (Object.TryGetStringField(Field, Value))
		{
			return FText::FromString(Value);
		}
		const TArray<TSharedPtr<FJsonValue>>* Parts = nullptr;
		if (Object.TryGetArrayField(Field, Parts))
		{
			TArray<FString> Paragraphs;
			for (const TSharedPtr<FJsonValue>& Part : *Parts)
			{
				FString Paragraph;
				if (Part.IsValid() && Part->TryGetString(Paragraph))
				{
					Paragraphs.Add(Paragraph);
				}
			}
			return FText::FromString(FString::Join(Paragraphs, TEXT("\n\n")));
		}
		return FText::GetEmpty();
	}

	FName ReadNameField(const FJsonObject& Object, const TCHAR* Field)
	{
		FString Value;
		return Object.TryGetStringField(Field, Value) && !Value.IsEmpty() ? FName(*Value) : NAME_None;
	}

	void ReadLines(const FJsonObject& Object, const TCHAR* Field, TArray<FEWTalkLine>& Out)
	{
		const TArray<TSharedPtr<FJsonValue>>* Lines = nullptr;
		if (!Object.TryGetArrayField(Field, Lines))
		{
			return;
		}
		for (const TSharedPtr<FJsonValue>& Value : *Lines)
		{
			const TSharedPtr<FJsonObject>* LineObject = nullptr;
			if (!Value.IsValid() || !Value->TryGetObject(LineObject))
			{
				continue;
			}
			FEWTalkLine Line;
			Line.Text = ReadTextField(**LineObject, TEXT("text"));
			if (Line.Text.IsEmpty())
			{
				continue;
			}
			Line.IfFact = ReadNameField(**LineObject, TEXT("if_fact"));
			(*LineObject)->TryGetNumberField(TEXT("if_value"), Line.IfValue);
			Line.IfFact2 = ReadNameField(**LineObject, TEXT("if_fact2"));
			(*LineObject)->TryGetNumberField(TEXT("if_value2"), Line.IfValue2);
			Line.SetFact = ReadNameField(**LineObject, TEXT("set_fact"));
			(*LineObject)->TryGetNumberField(TEXT("set_value"), Line.SetValue);
			(*LineObject)->TryGetNumberField(TEXT("cost"), Line.Cost);
			Line.NoMoney = ReadTextField(**LineObject, TEXT("no_money"));
			Line.GiveItem = ReadNameField(**LineObject, TEXT("give_item"));
			(*LineObject)->TryGetNumberField(TEXT("give_count"), Line.GiveCount);
			Out.Add(MoveTemp(Line));
		}
	}
}

const FEWConversationData& FEWConversationData::Get()
{
	TOptional<FEWConversationData>& Data = Instance();
	if (!Data.IsSet())
	{
		Data.Emplace();
		Data->Load();
	}
	return Data.GetValue();
}

void FEWConversationData::Reload()
{
	Instance().Reset();
	Get();
}

FString FEWConversationData::GetFilePath()
{
	return FPaths::Combine(FPaths::ProjectConfigDir(), TEXT("EWGesprekken.json"));
}

void FEWConversationData::Load()
{
	const FString Path = GetFilePath();
	FString Json;
	if (!FFileHelper::LoadFileToString(Json, *Path))
	{
		UE_LOG(LogExoworld, Warning, TEXT("Gesprekken: %s niet gevonden; NPC's praten niet, leesteksten blijven zoals ingesteld"), *Path);
		return;
	}

	TSharedPtr<FJsonObject> Root;
	const TSharedRef<TJsonReader<>> Reader = TJsonReaderFactory<>::Create(Json);
	if (!FJsonSerializer::Deserialize(Reader, Root) || !Root.IsValid())
	{
		UE_LOG(LogExoworld, Error, TEXT("Gesprekken: %s is geen geldige JSON (%s)"), *Path, *Reader->GetErrorMessage());
		return;
	}

	const TSharedPtr<FJsonObject>* ProfilesObject = nullptr;
	if (Root->TryGetObjectField(TEXT("profiles"), ProfilesObject))
	{
		for (const TPair<FString, TSharedPtr<FJsonValue>>& Pair : (*ProfilesObject)->Values)
		{
			const TSharedPtr<FJsonObject>* P = nullptr;
			if (!Pair.Value.IsValid() || !Pair.Value->TryGetObject(P))
			{
				continue;
			}
			FEWTalkProfile Profile;
			Profile.Name = ReadTextField(**P, TEXT("name"));
			Profile.Action = ReadTextField(**P, TEXT("action"));
			if (Profile.Action.IsEmpty())
			{
				Profile.Action = NSLOCTEXT("Exoworld", "TalkDefaultAction", "Praten");
			}
			double RadiusM = 0.0;
			(*P)->TryGetNumberField(TEXT("greet_radius_m"), RadiusM);
			Profile.GreetRadius = static_cast<float>(FMath::Max(RadiusM, 0.0) * 100.0);
			(*P)->TryGetNumberField(TEXT("greet_cooldown_s"), Profile.GreetCooldown);
			Profile.GreetActivity = ReadNameField(**P, TEXT("greet_activity"));
			ReadLines(**P, TEXT("greet"), Profile.Greet);
			ReadLines(**P, TEXT("talk"), Profile.Talk);
			Profiles.Add(FName(*Pair.Key), MoveTemp(Profile));
		}
	}

	const TSharedPtr<FJsonObject>* ReadablesObject = nullptr;
	if (Root->TryGetObjectField(TEXT("readables"), ReadablesObject))
	{
		for (const TPair<FString, TSharedPtr<FJsonValue>>& Pair : (*ReadablesObject)->Values)
		{
			const TSharedPtr<FJsonObject>* R = nullptr;
			if (!Pair.Value.IsValid() || !Pair.Value->TryGetObject(R))
			{
				continue;
			}
			FEWReadableText Text;
			Text.Name = ReadTextField(**R, TEXT("name"));
			Text.Title = ReadTextField(**R, TEXT("title"));
			Text.Body = ReadTextField(**R, TEXT("body"));
			Readables.Add(FName(*Pair.Key), MoveTemp(Text));
		}
	}

	UE_LOG(LogExoworld, Display, TEXT("Gesprekken: %d profielen, %d leesteksten uit %s"), Profiles.Num(), Readables.Num(), *Path);
}

int32 FEWConversationData::PickLine(const TArray<FEWTalkLine>& Lines, const UObject* WorldContext, int32& RotateCounter)
{
	const UEWSaveSubsystem* Save = UEWSaveSubsystem::Get(WorldContext);
	return PickLine(Lines, [Save](FName Fact) { return Save ? Save->GetFact(Fact, 0) : 0; }, RotateCounter);
}

int32 FEWConversationData::PickLine(const TArray<FEWTalkLine>& Lines, TFunctionRef<int32(FName)> GetFact, int32& RotateCounter)
{
	for (int32 Index = 0; Index < Lines.Num(); ++Index)
	{
		const FEWTalkLine& Line = Lines[Index];
		if (Line.HasCondition())
		{
			const bool bFirst = Line.IfFact.IsNone() || GetFact(Line.IfFact) == Line.IfValue;
			const bool bSecond = Line.IfFact2.IsNone() || GetFact(Line.IfFact2) == Line.IfValue2;
			if (bFirst && bSecond)
			{
				return Index;
			}
			continue;
		}

		// eerste passende regel heeft geen voorwaarde: alle regels zonder voorwaarde om de beurt
		TArray<int32> Free;
		for (int32 Other = 0; Other < Lines.Num(); ++Other)
		{
			if (!Lines[Other].HasCondition())
			{
				Free.Add(Other);
			}
		}
		const int32 Pick = Free[RotateCounter % Free.Num()];
		RotateCounter = (RotateCounter + 1) % Free.Num();
		return Pick;
	}
	return INDEX_NONE;
}

void FEWConversationData::ApplyLineFact(const FEWTalkLine& Line, const UObject* WorldContext)
{
	if (Line.SetFact.IsNone())
	{
		return;
	}
	if (UEWSaveSubsystem* Save = UEWSaveSubsystem::Get(WorldContext))
	{
		Save->SetFact(Line.SetFact, Line.SetValue);
	}
}

static FAutoConsoleCommand GEWReloadConversationsCommand(
	TEXT("ew.ReloadGesprekken"),
	TEXT("Leest Config/EWGesprekken.json opnieuw in (nieuwe regels gelden bij het volgende gesprek; prompts na herstart)."),
	FConsoleCommandDelegate::CreateLambda([]()
	{
		FEWConversationData::Reload();
	}));
