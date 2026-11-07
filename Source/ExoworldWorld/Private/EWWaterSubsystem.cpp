#include "EWWaterSubsystem.h"

#include "Engine/Level.h"
#include "Engine/World.h"
#include "GameFramework/Actor.h"
#include "HAL/IConsoleManager.h"

DEFINE_LOG_CATEGORY_STATIC(LogEWWater, Log, All);

const FName UEWWaterSubsystem::WaterTag(TEXT("EWWater"));

bool UEWWaterSubsystem::ShouldCreateSubsystem(UObject* Outer) const
{
	const UWorld* World = Cast<UWorld>(Outer);
	return World && (World->WorldType == EWorldType::Game || World->WorldType == EWorldType::PIE);
}

void UEWWaterSubsystem::Initialize(FSubsystemCollectionBase& Collection)
{
	Super::Initialize(Collection);
	// World Partition: elke cel is een level dat aan de wereld wordt toegevoegd of eruit gehaald
	LevelAddedHandle = FWorldDelegates::LevelAddedToWorld.AddUObject(this, &UEWWaterSubsystem::HandleLevelAdded);
	LevelRemovedHandle = FWorldDelegates::LevelRemovedFromWorld.AddUObject(this, &UEWWaterSubsystem::HandleLevelRemoved);
}

void UEWWaterSubsystem::Deinitialize()
{
	FWorldDelegates::LevelAddedToWorld.Remove(LevelAddedHandle);
	FWorldDelegates::LevelRemovedFromWorld.Remove(LevelRemovedHandle);
	Surfaces.Reset();
	Super::Deinitialize();
}

void UEWWaterSubsystem::OnWorldBeginPlay(UWorld& InWorld)
{
	Super::OnWorldBeginPlay(InWorld);
	// één keer alles wat al geladen is (persistent level + cellen die vóór BeginPlay geladen zijn)
	for (ULevel* Level : InWorld.GetLevels())
	{
		AddLevel(Level);
	}
	UE_LOG(LogEWWater, Display, TEXT("[EW] water: %d watervlakken bij de start"), Surfaces.Num());
}

void UEWWaterSubsystem::AddLevel(ULevel* Level)
{
	if (!Level)
	{
		return;
	}
	for (AActor* Actor : Level->Actors)
	{
		if (Actor && Actor->ActorHasTag(WaterTag))
		{
			AddActor(Actor);
		}
	}
}

void UEWWaterSubsystem::AddActor(AActor* Actor)
{
	// dubbel aanmelden voorkomen: cellen die vóór BeginPlay geladen zijn, komen ook in de volledige zoektocht
	if (Surfaces.ContainsByPredicate([Actor](const FEWWaterSurface& S) { return S.Actor.Get() == Actor; }))
	{
		return;
	}
	FEWWaterSurface& Surface = Surfaces.AddDefaulted_GetRef();
	Surface.Actor = Actor;
	Surface.Bounds = Actor->GetComponentsBoundingBox(true);   // true: ook zonder botsing (het water heeft er geen)
	Surface.Level = Actor->GetActorLocation().Z;
}

void UEWWaterSubsystem::HandleLevelAdded(ULevel* Level, UWorld* World)
{
	if (World != GetWorld())
	{
		return;
	}
	const int32 Before = Surfaces.Num();
	AddLevel(Level);
	if (Surfaces.Num() != Before)
	{
		UE_LOG(LogEWWater, Display, TEXT("[EW] water: %d watervlakken (cel geladen)"), Surfaces.Num());
	}
}

void UEWWaterSubsystem::HandleLevelRemoved(ULevel* Level, UWorld* World)
{
	if (World != GetWorld())
	{
		return;
	}
	// Level == nullptr: alle levels gaan eruit (kaart sluit)
	const int32 Removed = Surfaces.RemoveAll([Level](const FEWWaterSurface& S)
	{
		const AActor* Actor = S.Actor.Get();
		return !Actor || !Level || Actor->GetLevel() == Level;
	});
	if (Removed > 0)
	{
		UE_LOG(LogEWWater, Display, TEXT("[EW] water: %d watervlakken (cel uitgeladen)"), Surfaces.Num());
	}
}

float UEWWaterSubsystem::GetWaterDepth(const FVector& Feet, float GroundZ, float& OutLevel) const
{
	float Depth = 0.f;
	for (const FEWWaterSurface& S : Surfaces)
	{
		// Z ~0 = beek (hoogte per punt): niet waden
		if (S.Level <= GroundZ || S.Level < 1.f || !S.Bounds.IsValid || !S.Actor.IsValid())
		{
			continue;
		}
		if (S.Bounds.IsInsideXY(Feet) && S.Level - GroundZ > Depth)
		{
			Depth = S.Level - GroundZ;
			OutLevel = S.Level;
		}
	}
	return Depth;
}

static FAutoConsoleCommandWithWorld GEWWaterInfoCommand(
	TEXT("ew.WaterInfo"),
	TEXT("ew.WaterInfo - logt hoeveel watervlakken (tag EWWater) het water-subsystem kent."),
	FConsoleCommandWithWorldDelegate::CreateLambda([](UWorld* World)
	{
		const UEWWaterSubsystem* Water = World ? World->GetSubsystem<UEWWaterSubsystem>() : nullptr;
		if (!Water)
		{
			UE_LOG(LogEWWater, Warning, TEXT("[EW] water: geen spelwereld"));
			return;
		}
		UE_LOG(LogEWWater, Display, TEXT("[EW] water: %d watervlakken"), Water->GetNumSurfaces());
	}));
