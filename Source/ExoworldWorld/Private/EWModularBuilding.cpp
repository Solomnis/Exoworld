#include "EWModularBuilding.h"

#include "Components/InstancedStaticMeshComponent.h"
#include "Engine/StaticMesh.h"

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

void AEWModularBuilding::BeginPlay()
{
	Super::BeginPlay();
	if (Built.Num() == 0)
	{
		Rebuild();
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
		Comp->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		Comp->SetCanEverAffectNavigation(false);
		// eerst vullen, dan registreren (zoals AEWScatterCell)
		Comp->AddInstances(Batch.Transforms, /*bShouldReturnIndices=*/false, /*bWorldSpace=*/false, /*bUpdateNavigation=*/false);
		Comp->RegisterComponent();
		Built.Add(Comp);
	}
}
