#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "EWSeat.generated.h"

class UEWInteractableComponent;
class UEWSitComponent;
class UStaticMeshComponent;

/**
 * Een bank om op te zitten (tijdelijke vorm van blokken; later een echte mesh uit de bouwkit).
 * De oorsprong staat op de grond onder het midden van de bank; je zit met je benen naar +X.
 * De speler gaat zitten op de plek langs de bank die het dichtst bij hem is.
 */
UCLASS(ClassGroup = (Exoworld))
class EXOWORLDGAMEPLAY_API AEWSeat : public AActor
{
	GENERATED_BODY()

public:
	AEWSeat();

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Seat", meta = (ClampMin = 20, Units = "cm"))
	float SeatHeight = 45.f;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Seat", meta = (ClampMin = 20, Units = "cm"))
	float SeatDepth = 40.f;

	/** Lengte langs Y; een stoel is gewoon een korte bank. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Seat", meta = (ClampMin = 30, Units = "cm"))
	float Length = 160.f;

	virtual void OnConstruction(const FTransform& Transform) override;

protected:
	virtual void BeginPlay() override;

private:
	UFUNCTION()
	void HandleInteracted(UEWInteractableComponent* InInteractable, AActor* InteractingActor);

	void HandleLeftSeat(AActor* LeftSeat);

	/** Laat de bank wel/niet meetellen als grond voor de voet-IK (Visibility-kanaal). */
	void SetFootTracesBlocked(bool bBlocked);

	UPROPERTY(VisibleAnywhere, Category = "Seat")
	TObjectPtr<UStaticMeshComponent> Plank;

	UPROPERTY(VisibleAnywhere, Category = "Seat")
	TObjectPtr<UStaticMeshComponent> LegLeft;

	UPROPERTY(VisibleAnywhere, Category = "Seat")
	TObjectPtr<UStaticMeshComponent> LegRight;

	UPROPERTY(VisibleAnywhere, Category = "Seat")
	TObjectPtr<UEWInteractableComponent> Interactable;

	/** Wie er nu zit. */
	TWeakObjectPtr<UEWSitComponent> Sitter;
};
