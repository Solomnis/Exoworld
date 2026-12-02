#include "EWMusicSubsystem.h"

#include "Components/AudioComponent.h"
#include "Dom/JsonObject.h"
#include "Engine/World.h"
#include "EWTimeWeatherSubsystem.h"
#include "ExoworldCore.h"
#include "HAL/IConsoleManager.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "Sound/SoundBase.h"

static TAutoConsoleVariable<float> CVarEWMusicVolume(TEXT("ew.MuziekVolume"), -1.f,
	TEXT("Volume van de muziek 0..1 (-1 = waarde uit Config/EWMuziek.json)."));

bool UEWMusicSubsystem::DoesSupportWorldType(const EWorldType::Type WorldType) const
{
	return WorldType == EWorldType::Game || WorldType == EWorldType::PIE;
}

TStatId UEWMusicSubsystem::GetStatId() const
{
	RETURN_QUICK_DECLARE_CYCLE_STAT(UEWMusicSubsystem, STATGROUP_Tickables);
}

void UEWMusicSubsystem::OnWorldBeginPlay(UWorld& InWorld)
{
	Super::OnWorldBeginPlay(InWorld);
	LoadConfig();
}

void UEWMusicSubsystem::LoadConfig()
{
	bLoaded = true;
	Tracks.Reset();
	FString Text;
	const FString Path = FPaths::Combine(FPaths::ProjectConfigDir(), TEXT("EWMuziek.json"));
	if (!FFileHelper::LoadFileToString(Text, *Path))
	{
		UE_LOG(LogExoworld, Display, TEXT("[EW] muziek: geen %s, stilte"), *Path);
		return;
	}
	TSharedPtr<FJsonObject> Root;
	if (!FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), Root) || !Root.IsValid())
	{
		UE_LOG(LogExoworld, Warning, TEXT("[EW] muziek: EWMuziek.json niet te lezen"));
		return;
	}
	Root->TryGetNumberField(TEXT("volume"), Volume);
	Root->TryGetNumberField(TEXT("fade_s"), Fade);
	const TArray<TSharedPtr<FJsonValue>>* Pause = nullptr;
	if (Root->TryGetArrayField(TEXT("pauze_s"), Pause) && Pause->Num() == 2)
	{
		PauseMin = (*Pause)[0]->AsNumber();
		PauseMax = FMath::Max(PauseMin, (float)(*Pause)[1]->AsNumber());
	}
	const FString MapName = UWorld::RemovePIEPrefix(GetWorld()->GetMapName());
	const TSharedPtr<FJsonObject>* Maps = nullptr;
	const TSharedPtr<FJsonObject>* Map = nullptr;
	if (Root->TryGetObjectField(TEXT("kaarten"), Maps) && (*Maps)->TryGetObjectField(MapName, Map))
	{
		for (const auto& Pair : (*Map)->Values)
		{
			TArray<FString>& List = Tracks.FindOrAdd(FString(Pair.Key));
			for (const TSharedPtr<FJsonValue>& V : Pair.Value->AsArray())
			{
				List.Add(V->AsString());
			}
		}
	}
	UE_LOG(LogExoworld, Display, TEXT("[EW] muziek: kaart %s, %d standen, volume %.2f, pauze %.0f-%.0f s"),
		*MapName, Tracks.Num(), Volume, PauseMin, PauseMax);
}

FString UEWMusicSubsystem::CurrentState() const
{
	if (!Forced.IsEmpty())
	{
		return Forced;
	}
	const UEWTimeWeatherSubsystem* Time = GetWorld()->GetSubsystem<UEWTimeWeatherSubsystem>();
	return Time && Time->IsNight() ? TEXT("nacht") : TEXT("dag");
}

void UEWMusicSubsystem::FadeOutCurrent(float Seconds)
{
	if (Playing && Playing->IsPlaying())
	{
		Playing->FadeOut(Seconds, 0.f);
	}
	Playing = nullptr;
	PlayingState.Reset();
	PlayingPath.Reset();
}

void UEWMusicSubsystem::PlayFor(const FString& State)
{
	const TArray<FString>* List = Tracks.Find(State);
	if (!List || List->Num() == 0)
	{
		WaitLeft = 10.f;                              // niets voor deze stand: later opnieuw kijken
		return;
	}
	// willekeurig, maar niet twee keer hetzelfde stuk achter elkaar
	int32 Index = FMath::RandRange(0, List->Num() - 1);
	if (List->Num() > 1 && (*List)[Index] == LastPath)
	{
		Index = (Index + 1) % List->Num();
	}
	const FString& Path = (*List)[Index];
	USoundBase* Sound = LoadObject<USoundBase>(nullptr, *Path);
	if (!Sound)
	{
		UE_LOG(LogExoworld, Warning, TEXT("[EW] muziek: %s niet gevonden"), *Path);
		WaitLeft = 10.f;
		return;
	}
	const float Vol = CVarEWMusicVolume.GetValueOnGameThread() >= 0.f ? CVarEWMusicVolume.GetValueOnGameThread() : Volume;
	Playing = UGameplayStatics::CreateSound2D(GetWorld(), Sound, Vol, 1.f, 0.f, nullptr, false, false);
	if (Playing)
	{
		Playing->FadeIn(Fade, 1.f);
		PlayingState = State;
		PlayingPath = Path;
		LastPath = Path;
		LastState = State;
		UE_LOG(LogExoworld, Display, TEXT("[EW] muziek: %s speelt %s (%.0f s)"), *State, *Path, Sound->GetDuration());
	}
}

void UEWMusicSubsystem::Tick(float DeltaTime)
{
	if (!bLoaded || !bEnabled)
	{
		return;
	}
	const FString State = CurrentState();
	if (Playing)
	{
		if (!Playing->IsPlaying())                    // stuk is af: stilte
		{
			Playing = nullptr;
			PlayingPath.Reset();
			PlayingState.Reset();
			WaitLeft = FMath::FRandRange(PauseMin, PauseMax);
			UE_LOG(LogExoworld, Display, TEXT("[EW] muziek: stuk af, %.0f s stilte"), WaitLeft);
		}
		else if (State != PlayingState)               // stand gewisseld: wegvloeien en kort rusten
		{
			UE_LOG(LogExoworld, Display, TEXT("[EW] muziek: %s -> %s"), *PlayingState, *State);
			FadeOutCurrent(Fade);
			WaitLeft = Fade + 2.f;
		}
		return;
	}
	if (!LastState.IsEmpty() && State != LastState && WaitLeft > 3.f)   // stand gewisseld tijdens de stilte: sneller
	{
		WaitLeft = 3.f;
		LastState = State;
	}
	WaitLeft -= DeltaTime;
	if (WaitLeft <= 0.f)
	{
		PlayFor(State);
	}
}

void UEWMusicSubsystem::SetEnabled(bool bOn)
{
	bEnabled = bOn;
	if (!bOn)
	{
		FadeOutCurrent(2.f);
	}
	WaitLeft = 1.f;
}

void UEWMusicSubsystem::Next()
{
	FadeOutCurrent(1.5f);
	WaitLeft = 2.f;
}

void UEWMusicSubsystem::ForceState(const FString& State)
{
	Forced = State;
}

FString UEWMusicSubsystem::Describe() const
{
	return FString::Printf(TEXT("aan %d, stand %s%s, speelt %s, wacht %.0f s, standen %d"), bEnabled ? 1 : 0, *CurrentState(),
		Forced.IsEmpty() ? TEXT(" (auto)") : TEXT(" (vast)"), PlayingPath.IsEmpty() ? TEXT("-") : *PlayingPath, WaitLeft,
		Tracks.Num());
}

static FAutoConsoleCommandWithWorldAndArgs GEWMusicCommand(
	TEXT("ew.Muziek"),
	TEXT("ew.Muziek [aan|uit|volgende|dag|nacht|actie|auto|info] - muziek in de wereld (Config/EWMuziek.json)."),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		UEWMusicSubsystem* M = World ? World->GetSubsystem<UEWMusicSubsystem>() : nullptr;
		if (!M)
		{
			return;
		}
		const FString A = Args.Num() ? Args[0].ToLower() : TEXT("info");
		if (A == TEXT("aan")) M->SetEnabled(true);
		else if (A == TEXT("uit")) M->SetEnabled(false);
		else if (A == TEXT("volgende")) M->Next();
		else if (A == TEXT("auto")) M->ForceState(TEXT(""));
		else if (A == TEXT("dag") || A == TEXT("nacht") || A == TEXT("actie")) { M->ForceState(A); }
		UE_LOG(LogExoworld, Display, TEXT("[EW] muziek: %s"), *M->Describe());
	}));
