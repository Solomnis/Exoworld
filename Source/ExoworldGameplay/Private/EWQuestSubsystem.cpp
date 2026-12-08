#include "EWQuestSubsystem.h"
#include "Dom/JsonObject.h"
#include "Dom/JsonValue.h"
#include "Engine/Engine.h"
#include "Engine/GameInstance.h"
#include "Engine/World.h"
#include "EWSaveSubsystem.h"
#include "EWSubtitleSubsystem.h"
#include "ExoworldCore.h"
#include "HAL/IConsoleManager.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"

namespace
{
	FString QuestFile() { return FPaths::Combine(FPaths::ProjectConfigDir(), TEXT("EWQuests.json")); }
}

UEWQuestSubsystem* UEWQuestSubsystem::Get(const UObject* WorldContext)
{
	const UWorld* World = GEngine ? GEngine->GetWorldFromContextObject(WorldContext, EGetWorldErrorMode::ReturnNull) : nullptr;
	const UGameInstance* GameInstance = World ? World->GetGameInstance() : nullptr;
	return GameInstance ? GameInstance->GetSubsystem<UEWQuestSubsystem>() : nullptr;
}

void UEWQuestSubsystem::Initialize(FSubsystemCollectionBase& Collection)
{
	Super::Initialize(Collection);
	UEWSaveSubsystem* Saves = Collection.InitializeDependency<UEWSaveSubsystem>();
	if (Saves)
	{
		FactHandle = Saves->OnFactChanged.AddUObject(this, &UEWQuestSubsystem::HandleFactChanged);
	}
	Reload();
	HintTicker = FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateUObject(this, &UEWQuestSubsystem::TickHints), 1.f);
}

void UEWQuestSubsystem::Deinitialize()
{
	FTSTicker::GetCoreTicker().RemoveTicker(HintTicker);
	if (UEWSaveSubsystem* Saves = GetGameInstance() ? GetGameInstance()->GetSubsystem<UEWSaveSubsystem>() : nullptr)
	{
		Saves->OnFactChanged.Remove(FactHandle);
	}
	Super::Deinitialize();
}

bool UEWQuestSubsystem::ParseQuests(const FString& Json, TArray<FEWQuestDef>& Out, FString& Error)
{
	Out.Reset();
	TSharedPtr<FJsonObject> Root;
	if (!FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Json), Root) || !Root.IsValid())
	{
		Error = TEXT("geen geldige JSON");
		return false;
	}
	const TArray<TSharedPtr<FJsonValue>>* QuestValues = nullptr;
	if (!Root->TryGetArrayField(TEXT("quests"), QuestValues))
	{
		Error = TEXT("veld 'quests' ontbreekt");
		return false;
	}
	for (const TSharedPtr<FJsonValue>& QV : *QuestValues)
	{
		const TSharedPtr<FJsonObject> Q = QV->AsObject();
		if (!Q.IsValid()) { continue; }
		FEWQuestDef Def;
		Def.Id = FName(Q->GetStringField(TEXT("id")));
		Q->TryGetStringField(TEXT("titel"), Def.Title);
		FString StartFact;
		if (Q->TryGetStringField(TEXT("start_feit"), StartFact)) { Def.StartFact = FName(StartFact); }
		Q->TryGetNumberField(TEXT("start_waarde"), Def.StartValue);
		Q->TryGetNumberField(TEXT("hulp_na_s"), Def.HintAfterSeconds);
		const TArray<TSharedPtr<FJsonValue>>* StepValues = nullptr;
		if (Def.Id.IsNone() || !Q->TryGetArrayField(TEXT("stappen"), StepValues) || StepValues->Num() == 0)
		{
			Error = FString::Printf(TEXT("quest '%s' zonder id of stappen"), *Def.Id.ToString());
			return false;
		}
		for (const TSharedPtr<FJsonValue>& SV : *StepValues)
		{
			const TSharedPtr<FJsonObject> S = SV->AsObject();
			if (!S.IsValid()) { continue; }
			FEWQuestStep Step;
			Step.Id = FName(S->GetStringField(TEXT("id")));
			S->TryGetStringField(TEXT("doel"), Step.Goal);
			FString Fact;
			if (!S->TryGetStringField(TEXT("feit"), Fact) || Fact.IsEmpty())
			{
				Error = FString::Printf(TEXT("%s stap '%s' zonder feit"), *Def.Id.ToString(), *Step.Id.ToString());
				return false;
			}
			Step.Fact = FName(Fact);
			S->TryGetNumberField(TEXT("waarde"), Step.Value);
			S->TryGetStringField(TEXT("hulp"), Step.Hint);
			S->TryGetStringField(TEXT("hulp_spreker"), Step.HintSpeaker);
			Def.Steps.Add(Step);
		}
		Out.Add(MoveTemp(Def));
	}
	return true;
}

int32 UEWQuestSubsystem::EvaluateStep(const FEWQuestDef& Quest, TFunctionRef<int32(FName)> GetFact)
{
	if (!Quest.StartFact.IsNone() && GetFact(Quest.StartFact) < Quest.StartValue)
	{
		return 0;
	}
	for (int32 i = 0; i < Quest.Steps.Num(); ++i)
	{
		if (GetFact(Quest.Steps[i].Fact) < Quest.Steps[i].Value)
		{
			return i + 1;
		}
	}
	return Quest.Steps.Num() + 1;
}

FName UEWQuestSubsystem::StepFactName(FName Quest)
{
	return FName(*(Quest.ToString() + TEXT(".Stap")));
}

const FEWQuestDef* UEWQuestSubsystem::FindQuest(FName Quest) const
{
	return Quests.FindByPredicate([Quest](const FEWQuestDef& Q) { return Q.Id == Quest; });
}

int32 UEWQuestSubsystem::GetStep(FName Quest) const
{
	const FEWQuestDef* Def = FindQuest(Quest);
	const UEWSaveSubsystem* Saves = GetGameInstance() ? GetGameInstance()->GetSubsystem<UEWSaveSubsystem>() : nullptr;
	if (!Def || !Saves) { return 0; }
	return EvaluateStep(*Def, [Saves](FName F) { return Saves->GetFact(F); });
}

bool UEWQuestSubsystem::IsComplete(FName Quest) const
{
	const FEWQuestDef* Def = FindQuest(Quest);
	return Def && GetStep(Quest) > Def->Steps.Num();
}

FString UEWQuestSubsystem::GetCurrentGoal(FName Quest) const
{
	const FEWQuestDef* Def = FindQuest(Quest);
	const int32 Step = GetStep(Quest);
	return (Def && Step >= 1 && Step <= Def->Steps.Num()) ? Def->Steps[Step - 1].Goal : FString();
}

void UEWQuestSubsystem::Refresh()
{
	UEWSaveSubsystem* Saves = GetGameInstance() ? GetGameInstance()->GetSubsystem<UEWSaveSubsystem>() : nullptr;
	if (!Saves || bRefreshing) { return; }
	TGuardValue<bool> Guard(bRefreshing, true);
	for (const FEWQuestDef& Q : Quests)
	{
		const int32 Step = EvaluateStep(Q, [Saves](FName F) { return Saves->GetFact(F); });
		const FName StepFact = StepFactName(Q.Id);
		if (Saves->GetFact(StepFact) != Step)
		{
			Saves->SetFact(StepFact, Step);
			UE_LOG(LogExoworld, Display, TEXT("[EW] quest %s: stap %d/%d %s"), *Q.Id.ToString(), Step, Q.Steps.Num(),
				Step > Q.Steps.Num() ? TEXT("(klaar)") : *GetCurrentGoal(Q.Id));
			OnQuestStep.Broadcast(Q.Id, Step);
			TimeInStep.Add(Q.Id, 0.f);
			// quest klaar: meteen opslaan (QUESTS/HQ01 S6 "stand niet kwijt na laden"); alleen in een speelwereld
			const UWorld* World = GetGameInstance() ? GetGameInstance()->GetWorld() : nullptr;
			if (Step > Q.Steps.Num() && World && World->IsGameWorld())
			{
				Saves->SaveToSlot(UEWSaveSubsystem::QuickSlot);
				UE_LOG(LogExoworld, Display, TEXT("[EW] quest %s klaar: opgeslagen in '%s'"), *Q.Id.ToString(), *UEWSaveSubsystem::QuickSlot);
			}
		}
	}
}

static TAutoConsoleVariable<float> CVarEWQuestHintSeconds(TEXT("ew.QuestHintSeconds"), 0.f,
	TEXT("Overschrijft hulp_na_s van alle quests (0 = waarde uit Config/EWQuests.json). Voor tests."));

bool UEWQuestSubsystem::TickHints(float DeltaSeconds)
{
	const UWorld* World = GetGameInstance() ? GetGameInstance()->GetWorld() : nullptr;
	if (!World || !World->IsGameWorld() || World->IsPaused())
	{
		return true;
	}
	const double Now = World->GetTimeSeconds();
	const float Elapsed = (LastHintTick < 0.0 || Now < LastHintTick) ? 0.f : float(Now - LastHintTick);   // nieuwe kaart: opnieuw
	LastHintTick = Now;
	for (const FEWQuestDef& Q : Quests)
	{
		const float After = CVarEWQuestHintSeconds.GetValueOnGameThread() > 0.f ? CVarEWQuestHintSeconds.GetValueOnGameThread() : Q.HintAfterSeconds;
		const int32 Step = GetStep(Q.Id);
		if (After <= 0.f || Step < 1 || Step > Q.Steps.Num() || Q.Steps[Step - 1].Hint.IsEmpty())
		{
			continue;
		}
		float& T = TimeInStep.FindOrAdd(Q.Id);
		T += Elapsed;
		if (T >= After)
		{
			T = 0.f;   // na een hulpzin opnieuw wachten
			const FEWQuestStep& S = Q.Steps[Step - 1];
			if (UEWSubtitleSubsystem* Subs = UEWSubtitleSubsystem::Get(World))
			{
				Subs->ShowLine(FText::FromString(S.HintSpeaker), FText::FromString(S.Hint), 6.f, false);
			}
			UE_LOG(LogExoworld, Display, TEXT("[EW] quest %s: hulp bij stap %d: %s"), *Q.Id.ToString(), Step, *S.Hint);
		}
	}
	return true;
}

void UEWQuestSubsystem::HandleFactChanged(FName Fact, int32 Value)
{
	if (!bRefreshing)
	{
		Refresh();
	}
}

bool UEWQuestSubsystem::Reload()
{
	FString Json;
	if (!FFileHelper::LoadFileToString(Json, *QuestFile()))
	{
		UE_LOG(LogExoworld, Warning, TEXT("[EW] quests: %s niet gevonden"), *QuestFile());
		return false;
	}
	FString Error;
	TArray<FEWQuestDef> Parsed;
	if (!ParseQuests(Json, Parsed, Error))
	{
		UE_LOG(LogExoworld, Error, TEXT("[EW] quests: %s"), *Error);
		return false;
	}
	Quests = MoveTemp(Parsed);
	UE_LOG(LogExoworld, Display, TEXT("[EW] quests: %d geladen"), Quests.Num());
	Refresh();
	return true;
}

static FAutoConsoleCommandWithWorldAndArgs GEWQuestCommand(
	TEXT("ew.Quest"), TEXT("ew.Quest [reload] - toont de stap en het doel van elke quest (reload: leest Config/EWQuests.json opnieuw)."),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		UEWQuestSubsystem* Quests = UEWQuestSubsystem::Get(World);
		if (!Quests) { return; }
		if (Args.Num() > 0 && Args[0] == TEXT("reload")) { Quests->Reload(); }
		for (const FEWQuestDef& Q : Quests->GetQuests())
		{
			UE_LOG(LogExoworld, Display, TEXT("[EW] quest %s '%s': stap %d/%d  doel: %s"), *Q.Id.ToString(), *Q.Title,
				Quests->GetStep(Q.Id), Q.Steps.Num(), *Quests->GetCurrentGoal(Q.Id));
		}
	}));
