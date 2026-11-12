#include "EWWaterNavComponent.h"

#include "AI/Navigation/NavigationRelevantData.h"
#include "AI/NavigationModifier.h"
#include "NavAreas/NavArea_Null.h"

UEWWaterNavComponent::UEWWaterNavComponent(const FObjectInitializer& ObjectInitializer)
	: Super(ObjectInitializer)
{
	PrimaryComponentTick.bCanEverTick = false;
	// eigen plek in de navigatie-octree: de water-actor zelf (zonder botsing) telt niet mee voor de navmesh
	bAttachToOwnersRoot = false;
}

void UEWWaterNavComponent::SetBoxes(TArray<FBox>&& InBoxes)
{
	Boxes = MoveTemp(InBoxes);
	bBoundsInitialized = false;
	RefreshNavigationModifiers();
}

void UEWWaterNavComponent::GetNavigationData(FNavigationRelevantData& Data) const
{
	for (const FBox& Box : Boxes)
	{
		Data.Modifiers.Add(FAreaNavModifier(Box, FTransform::Identity, UNavArea_Null::StaticClass()));
	}
}

void UEWWaterNavComponent::CalcAndCacheBounds() const
{
	FBox All(ForceInit);
	for (const FBox& Box : Boxes)
	{
		All += Box;
	}
	Bounds = All.IsValid ? All : FBox::BuildAABB(GetOwner() ? GetOwner()->GetActorLocation() : FVector::ZeroVector, FVector(100.0));
}
