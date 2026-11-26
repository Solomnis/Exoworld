#include "EWModularBuilding.h"

#include "Components/InstancedStaticMeshComponent.h"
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
static TAutoConsoleVariable<int32> CVarEWKitDoorCollision(TEXT("ew.KitDoorCollision"), 0,
	TEXT("1 = deurbladen van de huizen-bouwset botsen, 0 = niet (standaard; NPC's lopen anders vast). Zet voor het laden."));

void AEWModularBuilding::BeginPlay()
{
	Super::BeginPlay();
	if (Built.Num() == 0)
	{
		Rebuild();
	}
	if (CVarEWKitDoorCollision.GetValueOnGameThread() != 0)
	{
		for (UInstancedStaticMeshComponent* Comp : Built)
		{
			if (Comp && Comp->GetStaticMesh() && Comp->GetStaticMesh()->GetName().Contains(TEXT("Deur_")))
			{
				Comp->SetCollisionProfileName(TEXT("BlockAll"));
			}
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
		// eerst vullen, dan registreren (zoals AEWScatterCell)
		Comp->AddInstances(Batch.Transforms, /*bShouldReturnIndices=*/false, /*bWorldSpace=*/false, /*bUpdateNavigation=*/false);
		Comp->RegisterComponent();
		Built.Add(Comp);
	}
}
