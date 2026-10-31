#pragma once

#include "CoreMinimal.h"
#include "EWInteractableComponent.h"
#include "EWSaveable.h"
#include "GameFramework/Actor.h"
#include "EWPickup.generated.h"

class UEWItemDefinition;
class UStaticMeshComponent;

/**
 * Voorwerp in de wereld dat de speler kan oppakken. Gaat de inventaris van de speler in als er
 * plek is; wat niet past blijft liggen.
 *
 * Animatie op hoogte: ligt het voorwerp laag (onder GroundHeight boven de vloer), dan bukt de speler
 * (GroundAnimation); anders reikt hij ernaar (ReachLeft/ReachRight). De hand gaat naar de bovenkant
 * van het voorwerp, dat daarna even in de hand blijft en dan in de inventaris verdwijnt.
 */
UCLASS(ClassGroup = (Exoworld))
class EXOWORLDGAMEPLAY_API AEWPickup : public AActor, public IEWSaveable
{
	GENERATED_BODY()

public:
	AEWPickup();

	/** Wordt opgeslagen (nodig om een neergelegd voorwerp na laden terug te zetten). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, SaveGame, Category = "Pickup")
	TObjectPtr<UEWItemDefinition> Item;

	/** Vorm (mesh + schaal) uit de itemdefinitie halen, zoals bij neergelegde voorwerpen. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, SaveGame, Category = "Pickup")
	bool bShapeFromItem = false;

	/** Wordt opgeslagen: deels opgepakt blijft deels liggen. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, SaveGame, Category = "Pickup", meta = (ClampMin = 1))
	int32 Count = 1;

	/** Bukken en weer opstaan (voorwerp op of vlak boven de grond). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Pickup|Animation")
	FEWInteractionAnimation GroundAnimation;

	/** Reiken met links / rechts (voorwerp op tafelhoogte of hoger). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Pickup|Animation")
	FEWInteractionAnimation ReachLeft;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Pickup|Animation")
	FEWInteractionAnimation ReachRight;

	/** Lager dan dit boven de vloer = bukken. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Pickup|Animation", meta = (ClampMin = 0, Units = "cm"))
	float GroundHeight = 60.f;

	/**
	 * Legt Count stuks van Item neer met de onderkant op FloorPoint (vorm uit de itemdefinitie).
	 * Het voorwerp wordt opgeslagen als gespawnde actor (UEWSaveSubsystem::RegisterDynamic).
	 */
	static AEWPickup* SpawnDropped(UWorld* World, UEWItemDefinition* InItem, int32 InCount, const FVector& FloorPoint, float Yaw);

	/** Zo lang blijft het voorwerp in de hand voordat het in de inventaris verdwijnt. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Pickup|Animation", meta = (ClampMin = 0, Units = "s"))
	float HoldInHandTime = 0.6f;

	// IEWSaveable
	virtual void OnStateLoaded() override;

protected:
	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;

private:
	/** Mesh en schaal uit Item (alleen als bShapeFromItem). */
	void ApplyItemShape();

	UFUNCTION()
	void HandleInteracted(UEWInteractableComponent* InInteractable, AActor* InteractingActor);

	/** Handdoel bovenop het voorwerp en de animatie die past bij de hoogte boven de vloer. */
	void SetupInteractionAnimation();

	/** Hangt het voorwerp aan de hand die het dichtst bij is en verwijdert het na HoldInHandTime. */
	void TakeIntoHand(AActor* InteractingActor);

	UPROPERTY(VisibleAnywhere, Category = "Pickup")
	TObjectPtr<UStaticMeshComponent> Mesh;

	UPROPERTY(VisibleAnywhere, Category = "Pickup")
	TObjectPtr<UEWInteractableComponent> Interactable;
};
