#include "Components/StaticMeshComponent.h"
#include "EWDoor.h"
#include "Engine/StaticMesh.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "ExoworldCore.h"
#include "HAL/IConsoleManager.h"

/**
 * Test (2026-12-01): de kerk van Hattem alleen tijdens het spelen vervangen, zonder de kaart te veranderen of te kopiëren.
 *   ew.KerkProef nieuw - holle kerk (SM_Kerk_Hattem_Hol) met twee deuren
 *   ew.KerkProef oud   - de gewone kerk op dezelfde tijdelijke manier (eerlijke vergelijking van de fps)
 *   ew.KerkProef weg   - alles terug zoals in de kaart
 * De kerk moet geladen zijn (camera in de buurt). Alles is tijdelijk (RF_Transient): niets komt in de kaart of een save.
 */
static const FName EWChurchTestTag(TEXT("EWKerkProef"));

static void EWSetMapChurchHidden(AStaticMeshActor* Church, bool bHidden)
{
	Church->SetActorHiddenInGame(bHidden);
	Church->SetActorEnableCollision(!bHidden);
	// verborgen telt de oude, dichte kerk anders nog mee voor de navmesh
	Church->GetStaticMeshComponent()->SetCanEverAffectNavigation(!bHidden);
}

static FAutoConsoleCommandWithWorldAndArgs GEWChurchTestCommand(
	TEXT("ew.KerkProef"),
	TEXT("ew.KerkProef <nieuw|oud|weg> - zet tijdelijk de holle kerk (met deuren) of de gewone kerk neer op de plek van de kerk in ")
	TEXT("de kaart; weg = terug zoals het was. Er wordt niets opgeslagen."),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		const FString Mode = Args.Num() ? Args[0] : FString();
		if (!World || !World->IsGameWorld() || (Mode != TEXT("nieuw") && Mode != TEXT("oud") && Mode != TEXT("weg")))
		{
			UE_LOG(LogExoworld, Warning, TEXT("[EW] kerkproef: gebruik ew.KerkProef nieuw, oud of weg (alleen in het spel)"));
			return;
		}
		AStaticMeshActor* MapChurch = nullptr;
		TArray<AActor*> Old;
		for (TActorIterator<AActor> It(World); It; ++It)
		{
			if (It->ActorHasTag(EWChurchTestTag))
			{
				Old.Add(*It);
				continue;
			}
			AStaticMeshActor* Mesh = Cast<AStaticMeshActor>(*It);
			const UStaticMesh* Asset = Mesh ? Mesh->GetStaticMeshComponent()->GetStaticMesh() : nullptr;
			if (Asset && Asset->GetFName() == TEXT("SM_Kerk_Hattem"))
			{
				MapChurch = Mesh;
			}
		}
		// eerst alles laden; pas als dat lukt iets veranderen
		const bool bNew = Mode == TEXT("nieuw");
		UStaticMesh* ChurchMesh = nullptr;
		UStaticMesh* Leaf[2] = { nullptr, nullptr };
		if (Mode != TEXT("weg"))
		{
			if (!MapChurch)
			{
				UE_LOG(LogExoworld, Warning, TEXT("[EW] kerkproef: de kerk in de kaart is niet geladen; niets veranderd"));
				return;
			}
			ChurchMesh = bNew ? LoadObject<UStaticMesh>(nullptr, TEXT("/Game/Exoworld/Shared/Debug/SM_Kerk_Hattem_Hol.SM_Kerk_Hattem_Hol"))
				: MapChurch->GetStaticMeshComponent()->GetStaticMesh().Get();
			if (bNew)
			{
				Leaf[0] = LoadObject<UStaticMesh>(nullptr, TEXT("/Game/Exoworld/Shared/Debug/SM_Kerk_Deur_L.SM_Kerk_Deur_L"));
				Leaf[1] = LoadObject<UStaticMesh>(nullptr, TEXT("/Game/Exoworld/Shared/Debug/SM_Kerk_Deur_R.SM_Kerk_Deur_R"));
			}
			if (!ChurchMesh || (bNew && (!Leaf[0] || !Leaf[1])))
			{
				UE_LOG(LogExoworld, Warning, TEXT("[EW] kerkproef: model ontbreekt; niets veranderd"));
				return;
			}
		}
		for (AActor* Actor : Old)
		{
			Actor->Destroy();
		}
		if (MapChurch)
		{
			EWSetMapChurchHidden(MapChurch, Mode != TEXT("weg"));
		}
		if (Mode == TEXT("weg"))
		{
			UE_LOG(LogExoworld, Display, TEXT("[EW] kerkproef: weg (%d tijdelijke actors), kerk van de kaart %s"), Old.Num(),
				MapChurch ? TEXT("terug") : TEXT("niet geladen"));
			return;
		}

		const FTransform Where = MapChurch->GetActorTransform();
		AStaticMeshActor* Church = World->SpawnActorDeferred<AStaticMeshActor>(AStaticMeshActor::StaticClass(), Where, nullptr, nullptr,
			ESpawnActorCollisionHandlingMethod::AlwaysSpawn);
		Church->SetFlags(RF_Transient);
		Church->Tags.Add(EWChurchTestTag);
		UStaticMeshComponent* Comp = Church->GetStaticMeshComponent();
		Comp->SetMobility(EComponentMobility::Movable);           // alleen zo mag het model tijdens het spelen gezet worden
		Comp->SetStaticMesh(ChurchMesh);
		Comp->SetMobility(MapChurch->GetStaticMeshComponent()->Mobility);
		Church->FinishSpawning(Where);

		// deuren: dezelfde plek en instellingen als setup_church_test_map.py (cm, ten opzichte van de kerk)
		for (int32 i = 0; bNew && i < 2; ++i)
		{
			const float Side = i == 0 ? -1.f : 1.f;
			const FTransform Local(FRotator(0.f, 90.f, 0.f), FVector(-925.f + Side * 52.5f, 701.6f, 13.4f));
			const FTransform DoorWhere = Local * Where;
			AEWDoor* Door = World->SpawnActorDeferred<AEWDoor>(AEWDoor::StaticClass(), DoorWhere, nullptr, nullptr,
				ESpawnActorCollisionHandlingMethod::AlwaysSpawn);
			Door->SetFlags(RF_Transient);
			Door->Tags.Add(EWChurchTestTag);
			Door->PanelMesh = Leaf[i];
			Door->HingeY = -Side * 52.5f;
			Door->bInwardOnly = true;
			Door->bAutoOpenForNPCs = true;
			Door->OpenAngle = 170.f;
			Door->OpenTime = 1.6f;
			Door->TriggerDepth = 420.f;
			Door->TriggerExtraWidth = 150.f;
			Door->bRetryWhenBlocked = true;
			Door->FinishSpawning(DoorWhere);
		}
		const FTransform Entrance = FTransform(FVector(-925.f, 1150.f, 0.f)) * Where;
		UE_LOG(LogExoworld, Display, TEXT("[EW] kerkproef: %s (%s) op %s, yaw %.1f; 3,5 m voor de deur: %s"), *Mode, *ChurchMesh->GetName(),
			*Where.GetLocation().ToCompactString(), Where.Rotator().Yaw, *Entrance.GetLocation().ToCompactString());
	}));
