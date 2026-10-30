#pragma once

#include "CoreMinimal.h"
#include "Components/SceneComponent.h"
#include "EWLockOnTargetComponent.generated.h"

/**
 * Maakt een actor een doelwit voor de lock-on-camera. De positie van deze component is het
 * punt waar de camera op richt (bijv. borsthoogte), dus hang hem aan de mesh of verschuif hem.
 */
UCLASS(ClassGroup = (Exoworld), meta = (BlueprintSpawnableComponent))
class EXOWORLDGAMEPLAY_API UEWLockOnTargetComponent : public USceneComponent
{
	GENERATED_BODY()

public:
	UEWLockOnTargetComponent();

	/** Uit = tijdelijk niet te vergrendelen (bijv. dood of onzichtbaar). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Lock-On")
	bool bCanBeTargeted = true;

	/** Alle actieve doelwitten in deze wereld. */
	static void GetTargetsInWorld(const UWorld* World, TArray<UEWLockOnTargetComponent*>& OutTargets);

protected:
	virtual void OnRegister() override;
	virtual void OnUnregister() override;

private:
	static TArray<TWeakObjectPtr<UEWLockOnTargetComponent>> Registry;
};
