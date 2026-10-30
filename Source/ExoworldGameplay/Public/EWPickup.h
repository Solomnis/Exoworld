#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "EWPickup.generated.h"

class UEWInteractableComponent;
class UStaticMeshComponent;

/**
 * Voorwerp dat de speler kan oppakken. Voorlopig verdwijnt het en wordt het gelogd;
 * zodra de inventaris er is, gaat ItemId daarheen.
 */
UCLASS(ClassGroup = (Exoworld))
class EXOWORLDGAMEPLAY_API AEWPickup : public AActor
{
	GENERATED_BODY()

public:
	AEWPickup();

	/** Sleutel voor de (toekomstige) inventaris. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Pickup")
	FName ItemId = TEXT("Debug.Box");

protected:
	virtual void BeginPlay() override;

private:
	UFUNCTION()
	void HandleInteracted(UEWInteractableComponent* InInteractable, AActor* InteractingActor);

	UPROPERTY(VisibleAnywhere, Category = "Pickup")
	TObjectPtr<UStaticMeshComponent> Mesh;

	UPROPERTY(VisibleAnywhere, Category = "Pickup")
	TObjectPtr<UEWInteractableComponent> Interactable;
};
