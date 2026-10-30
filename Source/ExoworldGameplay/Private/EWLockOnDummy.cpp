#include "EWLockOnDummy.h"

#include "Components/StaticMeshComponent.h"
#include "EWLockOnTargetComponent.h"
#include "Engine/StaticMesh.h"
#include "UObject/ConstructorHelpers.h"

AEWLockOnDummy::AEWLockOnDummy()
{
	PrimaryActorTick.bCanEverTick = false;

	// Engine-cilinder is 100 cm hoog en 100 cm breed -> 45 x 45 x 175 cm, staand op de grond
	Body = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Body"));
	SetRootComponent(Body);
	static ConstructorHelpers::FObjectFinder<UStaticMesh> Cylinder(TEXT("/Engine/BasicShapes/Cylinder.Cylinder"));
	if (Cylinder.Succeeded())
	{
		Body->SetStaticMesh(Cylinder.Object);
	}
	Body->SetRelativeScale3D(FVector(0.45f, 0.45f, 1.75f));
	Body->SetCollisionProfileName(TEXT("BlockAll"));

	// borsthoogte: ~135 cm boven de voeten (cilinder-oorsprong ligt in het midden, 87,5 cm hoog)
	LockOnTarget = CreateDefaultSubobject<UEWLockOnTargetComponent>(TEXT("LockOnTarget"));
	LockOnTarget->SetupAttachment(Body);
	LockOnTarget->SetUsingAbsoluteScale(true);
	LockOnTarget->SetRelativeLocation(FVector(0.f, 0.f, 47.5f / 1.75f));
}
