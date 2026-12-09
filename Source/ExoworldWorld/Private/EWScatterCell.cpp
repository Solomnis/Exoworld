#include "EWScatterCell.h"
#include "Engine/CollisionProfile.h"

#include "Animation/TransformProviderData.h"
#include "Components/InstancedSkinnedMeshComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Engine/AssetManager.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "HAL/IConsoleManager.h"
#include "RenderingThread.h"
#include "SceneInterface.h"

namespace
{
	// standaard windprovider: kopie in ons project (setup_hattem_scatter.py), anders het PVE-voorbeeld
	const TCHAR* DefaultWindProviders[] = {
		TEXT("/Game/Exoworld/Shared/Vegetation/DA_EW_Wind_Bomen.DA_EW_Wind_Bomen"),
		TEXT("/ProceduralVegetationEditor/SampleAssets/Materials/GlobalFoliageActor/Wind_TransformProvider.Wind_TransformProvider"),
	};
}

AEWScatterCell::AEWScatterCell()
{
	PrimaryActorTick.bCanEverTick = false;
	RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
	RootComponent->SetMobility(EComponentMobility::Static);
}

void AEWScatterCell::OnConstruction(const FTransform& Transform)
{
	Super::OnConstruction(Transform);
	Rebuild();
}

void AEWScatterCell::BeginPlay()
{
	Super::BeginPlay();
	if (Built.Num() == 0)
	{
		RequestBuild();
	}
}

// Order 002 (2026-12-09): zelfde reden als AEWModularBuilding::RequestBuild: geen LoadSynchronous tijdens het streamen.
void AEWScatterCell::RequestBuild()
{
	TArray<FSoftObjectPath> Missing;
	for (const FEWScatterBatch& Batch : Batches)
	{
		if (!Batch.Mesh.IsNull() && !Batch.Mesh.Get())
		{
			Missing.AddUnique(Batch.Mesh.ToSoftObjectPath());
		}
	}
	if (!WindProvider.IsNull() && !WindProvider.Get())
	{
		Missing.AddUnique(WindProvider.ToSoftObjectPath());
	}
	else if (WindProvider.IsNull() && !FindObject<UTransformProviderData>(nullptr, DefaultWindProviders[0]))
	{
		Missing.AddUnique(FSoftObjectPath(DefaultWindProviders[0]));
	}
	extern TAutoConsoleVariable<int32> CVarEWKitAsyncLoad;
	if (Missing.Num() == 0 || CVarEWKitAsyncLoad.GetValueOnGameThread() == 0)
	{
		Rebuild();
		return;
	}
	LoadHandle = UAssetManager::GetStreamableManager().RequestAsyncLoad(Missing, FStreamableDelegate::CreateWeakLambda(this, [this]()
	{
		Rebuild();
	}));
}

int32 AEWScatterCell::GetInstanceCount() const
{
	int32 Count = 0;
	for (const FEWScatterBatch& Batch : Batches)
	{
		Count += Batch.Transforms.Num();
	}
	return Count;
}

void AEWScatterCell::EndPlay(const EEndPlayReason::Type Reason)
{
	// Bij het afsluiten crashte de renderer (sinds de cellen met DynamicWind bestaan). Oorzaak: UDynamicWindSubsystem
	// ruimt in PreDeinitialize de windprovider op, maar de render-proxies van de bomen (FDynamicWindDataProxy) houden
	// er een losse pointer naar. Het weghalen van primitives verwerkt de scene pas bij de volgende frame-update; die
	// komt er bij afsluiten niet, dus de proxies meldden zich pas af na het opruimen van de provider (vrijgegeven
	// geheugen). Daarom: componenten weg en de scene nu meteen laten bijwerken, voor CleanupWorld de provider opruimt.
	ClearBuilt();
	// Bij afsluiten, kaartwissel (laden) en PIE-stop, per cel (elke cel na zijn eigen ClearBuilt). FSyncScope: zonder die scope
	// draaide het commando bij een kaartwissel binnen een render command pipe en faalde de check
	// !RenderCommandPipe::IsReplaying in FScene::Update (gezien 2026-11-04 bij ew.Load).
	UWorld* World = GetWorld();
	// Let op: bij afsluiten ontlaadt World Partition de cellen eerst (reden RemovedFromWorld, bIsTearingDown = true).
	const bool bTeardown = (World && World->bIsTearingDown) || Reason == EEndPlayReason::Quit || Reason == EEndPlayReason::LevelTransition || Reason == EEndPlayReason::EndPlayInEditor;
	if (World && World->Scene && bTeardown)
	{
		FSceneInterface* Scene = World->Scene;
		auto Enqueue = [Scene]()
		{
			ENQUEUE_RENDER_COMMAND(EWScatterCellFlushRemovals)(
				[Scene](FRHICommandListImmediate& RHICmdList)
				{
					Scene->UpdateAllPrimitiveSceneInfos(RHICmdList);
				});
		};
		// Alleen bij een kaartwissel/PIE-stop de pipes stilzetten, niet als het spel afsluit. Bij afsluiten (Quit) gaf een FSyncScope zelf een crash
		// (2026-11-04: 3 van 3 met scope, 0 van 7 zonder); bij een kaartwissel faalde het zonder scope op de check.
		if (!IsEngineExitRequested())
		{
			UE::RenderCommandPipe::FSyncScope SyncScope;
			Enqueue();
		}
		else
		{
			Enqueue();
		}
	}
	Super::EndPlay(Reason);
}

void AEWScatterCell::ClearBuilt()
{
	for (UPrimitiveComponent* Comp : Built)
	{
		if (UInstancedSkinnedMeshComponent* Skinned = Cast<UInstancedSkinnedMeshComponent>(Comp))
		{
			Skinned->SetTransformProvider(nullptr);
		}
		if (Comp)
		{
			Comp->DestroyComponent();
		}
	}
	Built.Reset();
}

void AEWScatterCell::Rebuild()
{
	ClearBuilt();

	UTransformProviderData* Wind = WindProvider.LoadSynchronous();
	for (int32 i = 0; !Wind && i < UE_ARRAY_COUNT(DefaultWindProviders); ++i)
	{
		Wind = LoadObject<UTransformProviderData>(nullptr, DefaultWindProviders[i], nullptr, LOAD_NoWarn | LOAD_Quiet);
	}

	for (const FEWScatterBatch& Batch : Batches)
	{
		UObject* Asset = Batch.Mesh.LoadSynchronous();
		if (!Asset || Batch.Transforms.Num() == 0)
		{
			continue;
		}
		const ECollisionEnabled::Type Collision = Batch.bCollision ? ECollisionEnabled::QueryAndPhysics : ECollisionEnabled::NoCollision;

		if (USkeletalMesh* SkelMesh = Cast<USkeletalMesh>(Asset))
		{
			UInstancedSkinnedMeshComponent* Comp = NewObject<UInstancedSkinnedMeshComponent>(this, NAME_None, RF_Transient);
			Comp->SetupAttachment(RootComponent);
			Comp->SetSkinnedAssetAndUpdate(SkelMesh);
			if (Batch.bWind && Wind)
			{
				Comp->SetTransformProvider(Wind);
			}
			Comp->SetCollisionEnabled(Collision);
			Comp->RegisterComponent();
			TArray<int32> AnimIndices;
			AnimIndices.SetNumZeroed(Batch.Transforms.Num());   // moet even lang zijn als Transforms
			Comp->AddInstances(Batch.Transforms, AnimIndices, /*bShouldReturnIds=*/false, /*bWorldSpace=*/false);
			Built.Add(Comp);
		}
		else if (UStaticMesh* StaticMesh = Cast<UStaticMesh>(Asset))
		{
			UInstancedStaticMeshComponent* Comp = NewObject<UInstancedStaticMeshComponent>(this, NAME_None, RF_Transient);
			Comp->SetupAttachment(RootComponent);
			Comp->SetMobility(EComponentMobility::Static);
			Comp->SetStaticMesh(StaticMesh);
			Comp->SetCollisionEnabled(Collision);
			// eerst vullen, dan registreren: een ISM die leeg registreert, komt nooit in de navmesh (review 2026-11-06)
			Comp->AddInstances(Batch.Transforms, /*bShouldReturnIndices=*/false, /*bWorldSpace=*/false, /*bUpdateNavigation=*/false);
			Comp->RegisterComponent();
			Built.Add(Comp);
		}

		// Stambotsing: onzichtbare cilinders (Engine BasicShapes: 100 x 100 x 100 cm, draaipunt in het midden).
		static UStaticMesh* Cylinder = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cylinder.Cylinder"));
		if (Batch.TrunkRadius > 0.f && Cylinder)
		{
			TArray<FTransform> Trunks;
			Trunks.Reserve(Batch.Transforms.Num());
			for (const FTransform& T : Batch.Transforms)
			{
				const float Radius = Batch.TrunkRadius * T.GetScale3D().X;
				const FVector Up = T.GetRotation().GetUpVector();
				Trunks.Emplace(FQuat::Identity, T.GetLocation() + Up * (Batch.TrunkHeight * 0.5f),
					FVector(Radius / 50.f, Radius / 50.f, Batch.TrunkHeight / 100.f));
			}
			UInstancedStaticMeshComponent* Comp = NewObject<UInstancedStaticMeshComponent>(this, NAME_None, RF_Transient);
			Comp->SetupAttachment(RootComponent);
			Comp->SetMobility(EComponentMobility::Static);
			Comp->SetStaticMesh(Cylinder);
			Comp->SetVisibility(false);
			Comp->SetHiddenInGame(true);
			Comp->SetCastShadow(false);
			Comp->SetCollisionProfileName(UCollisionProfile::BlockAll_ProfileName);
			Comp->AddInstances(Trunks, /*bShouldReturnIndices=*/false, /*bWorldSpace=*/false, /*bUpdateNavigation=*/false);
			Comp->RegisterComponent();   // na het vullen: zo komen de stammen in de navmesh
			Built.Add(Comp);
		}
	}
}
