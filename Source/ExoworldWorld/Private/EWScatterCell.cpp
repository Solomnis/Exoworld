#include "EWScatterCell.h"

#include "Animation/TransformProviderData.h"
#include "Components/InstancedSkinnedMeshComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/StaticMesh.h"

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
		Rebuild();
	}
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

void AEWScatterCell::Rebuild()
{
	for (UPrimitiveComponent* Comp : Built)
	{
		if (Comp)
		{
			Comp->DestroyComponent();
		}
	}
	Built.Reset();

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
			Comp->RegisterComponent();
			Comp->AddInstances(Batch.Transforms, /*bShouldReturnIndices=*/false, /*bWorldSpace=*/false, /*bUpdateNavigation=*/false);
			Built.Add(Comp);
		}
	}
}
