#include "EWChurchBellSubsystem.h"

#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "EWTimeWeatherSubsystem.h"
#include "ExoworldCore.h"
#include "HAL/IConsoleManager.h"
#include "Kismet/GameplayStatics.h"
#include "Sound/SoundAttenuation.h"
#include "Sound/SoundBase.h"

namespace EWBell
{
	static const TCHAR* SoundPath = TEXT("/Game/Exoworld/Shared/Audio/SW_Kerkklok.SW_Kerkklok");
	static const TCHAR* ChurchMesh = TEXT("SM_Kerk_Hattem_Hol");
	// toren in kerk-coordinaten (u, v in m; TOWER in hattem_church.py: u -28,1..-22,5, v -1..4,5), klokkenzolder ~20 m
	static constexpr float TowerU = -25.3f, TowerV = 1.75f, BellUp = 2000.f;

	struct FPlan { int32 Weekday; float Hour; int32 Strokes; float Gap; int32 Group; float GroupPause; float Volume; const TCHAR* Name; };
	// Weekday -1 = elke dag; 0 = zondag
	static const FPlan Plans[] = {
		{ 0, 9.0f, 40, 1.35f, 0, 0.f, 1.f, TEXT("luiden voor de mis") },
		{ 0, 10.0f, 3, 2.2f, 0, 0.f, 0.9f, TEXT("elevatie") },
		{ -1, 6.0f, 9, 1.8f, 3, 4.f, 0.8f, TEXT("angelus") },
		{ -1, 12.0f, 9, 1.8f, 3, 4.f, 0.8f, TEXT("angelus") },
		{ -1, 18.0f, 9, 1.8f, 3, 4.f, 0.8f, TEXT("angelus") },
	};
}

static TAutoConsoleVariable<bool> CVarEWBell(TEXT("ew.Bell"), true, TEXT("Kerkklok aan/uit (2026-12-01)."));

bool UEWChurchBellSubsystem::DoesSupportWorldType(const EWorldType::Type WorldType) const
{
	return WorldType == EWorldType::Game || WorldType == EWorldType::PIE;
}

TStatId UEWChurchBellSubsystem::GetStatId() const
{
	RETURN_QUICK_DECLARE_CYCLE_STAT(UEWChurchBellSubsystem, STATGROUP_Tickables);
}

bool UEWChurchBellSubsystem::FindTower()
{
	if (bTowerSearched)
	{
		return bHaveTower;
	}
	bTowerSearched = true;
	for (TActorIterator<AStaticMeshActor> It(GetWorld()); It; ++It)
	{
		const UStaticMeshComponent* C = It->GetStaticMeshComponent();
		if (C && C->GetStaticMesh() && C->GetStaticMesh()->GetName() == EWBell::ChurchMesh)
		{
			Bell = It->GetActorTransform().TransformPosition(FVector(EWBell::TowerU * 100.f, -EWBell::TowerV * 100.f, EWBell::BellUp));
			bHaveTower = true;
			break;
		}
	}
	if (bHaveTower)
	{
		Sound = LoadObject<USoundBase>(nullptr, EWBell::SoundPath, nullptr, LOAD_Quiet | LOAD_NoWarn);
		Attenuation = NewObject<USoundAttenuation>(this);
		FSoundAttenuationSettings& S = Attenuation->Attenuation;
		S.bAttenuate = true;
		S.bSpatialize = true;
		S.AttenuationShape = EAttenuationShape::Sphere;
		S.AttenuationShapeExtents = FVector(3000.f);   // tot 30 m vol
		S.FalloffDistance = 150000.f;                  // ~1,5 km: over het hele stadje en de velden
		S.DistanceAlgorithm = EAttenuationDistanceModel::NaturalSound;
		S.bAttenuateWithLPF = true;
		S.LPFRadiusMin = 5000.f;
		S.LPFRadiusMax = 120000.f;
	}
	UE_LOG(LogExoworld, Display, TEXT("[EW] klok: toren %s (%s), geluid %s"), bHaveTower ? TEXT("gevonden") : TEXT("niet gevonden"),
		*Bell.ToString(), Sound ? TEXT("ja") : TEXT("nee"));
	return bHaveTower;
}

void UEWChurchBellSubsystem::Ring(int32 Strokes, float Gap, int32 Group, float GroupPause, float Volume)
{
	if (!FindTower() || !Sound)
	{
		return;
	}
	Left = Strokes;
	Done = 0;
	StrokeGap = Gap;
	GroupSize = Group;
	GroupGap = GroupPause;
	StrokeVolume = Volume;
	NextIn = 0.f;
}

void UEWChurchBellSubsystem::Stroke()
{
	// zwaaiende klok: afwisselend iets harder en zachter, kleine toonverschillen
	const float Vol = StrokeVolume * ((Done % 2) ? 0.85f : 1.f) * FMath::FRandRange(0.93f, 1.f);
	UGameplayStatics::PlaySoundAtLocation(this, Sound, Bell, Vol, FMath::FRandRange(0.995f, 1.005f), 0.f, Attenuation);
}

void UEWChurchBellSubsystem::Tick(float DeltaTime)
{
	UWorld* World = GetWorld();
	if (!World || !CVarEWBell.GetValueOnGameThread())
	{
		Left = 0;
		return;
	}
	if (Left > 0)
	{
		NextIn -= DeltaTime;
		if (NextIn <= 0.f)
		{
			Stroke();
			--Left;
			++Done;
			NextIn = StrokeGap * FMath::FRandRange(0.96f, 1.04f);
			if (GroupSize > 0 && Done % GroupSize == 0)
			{
				NextIn += GroupGap;
			}
		}
	}

	const UEWTimeWeatherSubsystem* TW = World->GetSubsystem<UEWTimeWeatherSubsystem>();
	if (!TW)
	{
		return;
	}
	const float Hour = TW->GetTimeOfDay();
	const int32 Day = TW->GetDayOfYear();
	const float Prev = LastHour;
	const bool bSameDay = Day == LastDay;
	LastHour = Hour;
	LastDay = Day;
	// eerste beeld, nieuwe dag of een sprong (ew.Time, slapen): niet inhalen
	if (Prev < 0.f || !bSameDay || Hour < Prev || Hour - Prev > 0.2f)
	{
		return;
	}
	const int32 Weekday = TW->GetWeekday();
	for (const EWBell::FPlan& P : EWBell::Plans)
	{
		if ((P.Weekday < 0 || P.Weekday == Weekday) && Prev < P.Hour && Hour >= P.Hour)
		{
			UE_LOG(LogExoworld, Display, TEXT("[EW] klok: %s (%d slagen) om %.2f"), P.Name, P.Strokes, Hour);
			Ring(P.Strokes, P.Gap, P.Group, P.GroupPause, P.Volume);
		}
	}
}

static FAutoConsoleCommandWithWorldAndArgs GEWBellCommand(
	TEXT("ew.Klok"),
	TEXT("ew.Klok [luiden|elevatie|angelus] - laat de kerkklok nu luiden (test)."),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		UEWChurchBellSubsystem* B = World ? World->GetSubsystem<UEWChurchBellSubsystem>() : nullptr;
		if (!B)
		{
			return;
		}
		const FString What = Args.Num() > 0 ? Args[0] : TEXT("elevatie");
		if (What == TEXT("luiden"))
		{
			B->Ring(40, 1.35f);
		}
		else if (What == TEXT("angelus"))
		{
			B->Ring(9, 1.8f, 3, 4.f, 0.8f);
		}
		else
		{
			B->Ring(3, 2.2f, 0, 0.f, 0.9f);
		}
		UE_LOG(LogExoworld, Display, TEXT("[EW] klok: test %s (toren %s)"), *What, B->FindTower() ? TEXT("ja") : TEXT("nee"));
	}));
