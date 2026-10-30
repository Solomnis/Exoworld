#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "EWLockOnDummy.generated.h"

class UStaticMeshComponent;
class UEWLockOnTargetComponent;

/** Oefenpop voor de testkaart: een cilinder van mensformaat met een lock-on-punt op borsthoogte. */
UCLASS(ClassGroup = (Exoworld))
class EXOWORLDGAMEPLAY_API AEWLockOnDummy : public AActor
{
	GENERATED_BODY()

public:
	AEWLockOnDummy();

private:
	UPROPERTY(VisibleAnywhere, Category = "Dummy")
	TObjectPtr<UStaticMeshComponent> Body;

	UPROPERTY(VisibleAnywhere, Category = "Dummy")
	TObjectPtr<UEWLockOnTargetComponent> LockOnTarget;
};
