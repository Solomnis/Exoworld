#include "EWPushable.h"

#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Materials/MaterialInterface.h"
#include "UObject/ConstructorHelpers.h"

AEWPushable::AEWPushable()
{
	PrimaryActorTick.bCanEverTick = false;

	static ConstructorHelpers::FObjectFinder<UStaticMesh> Cube(TEXT("/Engine/BasicShapes/Cube.Cube"));
	static ConstructorHelpers::FObjectFinder<UMaterialInterface> Wood(TEXT("/Game/Exoworld/Shared/Debug/Materials/M_Debug_Wood.M_Debug_Wood"));

	Mesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Mesh"));
	SetRootComponent(Mesh);
	Mesh->SetStaticMesh(Cube.Object);
	Mesh->SetMaterial(0, Wood.Object);
	Mesh->SetCollisionProfileName(TEXT("PhysicsActor"));
	Mesh->SetSimulatePhysics(true);
	// schuift over de grond en komt snel tot stilstand, kantelt niet makkelijk
	Mesh->SetLinearDamping(1.f);
	Mesh->SetAngularDamping(4.f);
}

void AEWPushable::OnConstruction(const FTransform& Transform)
{
	Super::OnConstruction(Transform);
	// de engine-kubus is 100 cm
	Mesh->SetWorldScale3D(Size / 100.f);
	Mesh->SetMassOverrideInKg(NAME_None, Mass, true);
}
