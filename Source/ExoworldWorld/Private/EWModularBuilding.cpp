#include "EWModularBuilding.h"

#include "Components/InstancedStaticMeshComponent.h"
#include "Engine/AssetManager.h"
#include "Engine/StaticMesh.h"
#include "HAL/IConsoleManager.h"

AEWModularBuilding::AEWModularBuilding()
{
	PrimaryActorTick.bCanEverTick = false;
	RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
	RootComponent->SetMobility(EComponentMobility::Static);
}

void AEWModularBuilding::OnConstruction(const FTransform& Transform)
{
	Super::OnConstruction(Transform);
	Rebuild();
}

// Standaard uit (2026-11-27): alle bereikbare voordeuren staan open (elk huis heeft een binnenkant) en het blad zit niet in
// de navmesh -> met botsing liepen NPC's 5-11x vast tegen 1x zonder (avondtest 17-19.30 uur). Aan als deuren open/dicht
// kunnen (roadmap); dan alleen dichte deuren laten botsen.
// 2026-12-09: de verpakte build van vandaag hangt op frame 0; om te halveren is het asynchroon laden uit te zetten
// (-dpcvars=ew.KitAsyncLoad=0 = oude manier: LoadSynchronous in Rebuild). Geldt ook voor AEWScatterCell.
TAutoConsoleVariable<int32> CVarEWKitAsyncLoad(TEXT("ew.KitAsyncLoad"), 1,
	TEXT("1 = huizen en begroeiing laden hun meshes asynchroon (order 002), 0 = synchroon zoals voor 2026-12-09."));

static TAutoConsoleVariable<int32> CVarEWKitDoorCollision(TEXT("ew.KitDoorCollision"), 0,
	TEXT("1 = deurbladen van de huizen-bouwset botsen, 0 = niet (standaard; NPC's lopen anders vast). Zet voor het laden."));

void AEWModularBuilding::BeginPlay()
{
	Super::BeginPlay();
	if (Built.Num() == 0)
	{
		RequestBuild();
	}
	else
	{
		ApplyDoorCollision();
	}
}

// Order 002 (2026-12-09): in het spel laadde elk huis zijn onderdelen met LoadSynchronous. Bij het binnenstreamen van de
// stad (~3000 pakketten) gaf dat duizenden FlushAsyncLoading-wachten (log: "FlushAsyncLoading(5044)") en stond de stad
// pas 30-60 s na aankomst in beeld. Nu: ontbrekende meshes asynchroon aanvragen en bouwen zodra ze er zijn.
void AEWModularBuilding::RequestBuild()
{
	TArray<FSoftObjectPath> Missing;
	for (const FEWKitBatch& Batch : Batches)
	{
		if (!Batch.Mesh.IsNull() && !Batch.Mesh.Get())
		{
			Missing.AddUnique(Batch.Mesh.ToSoftObjectPath());
		}
	}
	if (Missing.Num() == 0 || CVarEWKitAsyncLoad.GetValueOnGameThread() == 0)
	{
		Rebuild();
		ApplyDoorCollision();
		return;
	}
	LoadHandle = UAssetManager::GetStreamableManager().RequestAsyncLoad(Missing, FStreamableDelegate::CreateWeakLambda(this, [this]()
	{
		Rebuild();
		ApplyDoorCollision();
	}));
}

void AEWModularBuilding::ApplyDoorCollision()
{
	if (CVarEWKitDoorCollision.GetValueOnGameThread() == 0)
	{
		return;
	}
	for (UInstancedStaticMeshComponent* Comp : Built)
	{
		if (Comp && Comp->GetStaticMesh() && Comp->GetStaticMesh()->GetName().Contains(TEXT("Deur_")))
		{
			Comp->SetCollisionProfileName(TEXT("BlockAll"));
		}
	}
}

int32 AEWModularBuilding::GetInstanceCount() const
{
	int32 Count = 0;
	for (const FEWKitBatch& Batch : Batches)
	{
		Count += Batch.Transforms.Num();
	}
	return Count;
}

void AEWModularBuilding::ClearBuilt()
{
	for (UInstancedStaticMeshComponent* Comp : Built)
	{
		if (Comp)
		{
			Comp->DestroyComponent();
		}
	}
	Built.Reset();
}

void AEWModularBuilding::Rebuild()
{
	ClearBuilt();
	for (const FEWKitBatch& Batch : Batches)
	{
		UStaticMesh* Mesh = Batch.Mesh.LoadSynchronous();
		if (!Mesh || Batch.Transforms.Num() == 0)
		{
			continue;
		}
		UInstancedStaticMeshComponent* Comp = NewObject<UInstancedStaticMeshComponent>(this, NAME_None, RF_Transient);
		Comp->SetupAttachment(RootComponent);
		Comp->SetMobility(EComponentMobility::Static);
		Comp->SetStaticMesh(Mesh);
		// gevelonderdelen botsen niet (20.000 stuks, zitten tegen de muur); deurbladen alleen met ew.KitDoorCollision 1
		Comp->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		Comp->SetCanEverAffectNavigation(false);
		// vlekken/roet/reparaties op de gevel (mesh-decals): plat tegen de muur, schaduw zinloos maar kostte per stuk een
		// draw call in elke schaduwpass (2026-12-09, T10: ~190 van de niet-Nanite secties in de stad)
		if (Mesh->GetName().StartsWith(TEXT("SM_Kit_Decal_")))
		{
			Comp->SetCastShadow(false);
		}
		// eerst vullen, dan registreren (zoals AEWScatterCell)
		Comp->AddInstances(Batch.Transforms, /*bShouldReturnIndices=*/false, /*bWorldSpace=*/false, /*bUpdateNavigation=*/false);
		Comp->RegisterComponent();
		Built.Add(Comp);
	}
}
