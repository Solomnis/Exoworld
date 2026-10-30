#pragma once

#include "CoreMinimal.h"
#include "EWSaveable.h"
#include "GameFramework/Actor.h"
#include "EWPickup.generated.h"

class UEWInteractableComponent;
class UEWItemDefinition;
class UStaticMeshComponent;

/**
 * Voorwerp in de wereld dat de speler kan oppakken. Gaat de inventaris van de speler in als er
 * plek is; wat niet past blijft liggen.
 */
UCLASS(ClassGroup = (Exoworld))
class EXOWORLDGAMEPLAY_API AEWPickup : public AActor, public IEWSaveable
{
	GENERATED_BODY()

public:
	AEWPickup();

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Pickup")
	TObjectPtr<UEWItemDefinition> Item;

	/** Wordt opgeslagen: deels opgepakt blijft deels liggen. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, SaveGame, Category = "Pickup", meta = (ClampMin = 1))
	int32 Count = 1;

protected:
	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;

private:
	UFUNCTION()
	void HandleInteracted(UEWInteractableComponent* InInteractable, AActor* InteractingActor);

	UPROPERTY(VisibleAnywhere, Category = "Pickup")
	TObjectPtr<UStaticMeshComponent> Mesh;

	UPROPERTY(VisibleAnywhere, Category = "Pickup")
	TObjectPtr<UEWInteractableComponent> Interactable;
};
