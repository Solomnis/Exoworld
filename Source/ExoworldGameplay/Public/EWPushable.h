#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "EWPushable.generated.h"

class UStaticMeshComponent;

/**
 * Een los, zwaar voorwerp (kist, ton) dat de speler kan wegduwen door ertegenaan te lopen. De CharacterMovement
 * duwt simulerende objecten vanzelf; de lichaamslaag zet de hand ertegen (zelfde als bij een muur).
 * Tijdelijke vorm: een houten kist van blokken.
 */
UCLASS(ClassGroup = (Exoworld))
class EXOWORLDGAMEPLAY_API AEWPushable : public AActor
{
	GENERATED_BODY()

public:
	AEWPushable();

	/** Maten van de kist (cm). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Pushable")
	FVector Size = FVector(70.f, 70.f, 60.f);

	/** Gewicht; zwaarder = trager wegduwen. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Pushable", meta = (ClampMin = 1, Units = "kg"))
	float Mass = 30.f;

	virtual void OnConstruction(const FTransform& Transform) override;

private:
	UPROPERTY(VisibleAnywhere, Category = "Pushable")
	TObjectPtr<UStaticMeshComponent> Mesh;
};
