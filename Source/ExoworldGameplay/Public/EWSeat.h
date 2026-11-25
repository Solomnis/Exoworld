#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "EWSeat.generated.h"

class UEWInteractableComponent;
class UEWSitComponent;
class UStaticMesh;
class UStaticMeshComponent;

/**
 * Een bank om op te zitten (tijdelijke vorm van blokken; later een echte mesh uit de bouwkit).
 * De oorsprong staat op de grond onder het midden van de bank; je zit met je benen naar +X.
 * De speler gaat zitten op de plek langs de bank die het dichtst bij hem is.
 *
 * 2026-11-12: BenchMesh vervangt de blokken door een echt model (SM_Prop_Bank, oorsprong op de grond onder het midden,
 * lengte langs Y). Een bank heeft meerdere zitplekken (één per 60 cm); NPC's gebruiken TrySit (dagritme, bUseSeat).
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

	/** Waar een NPC gaat staan voor hij gaat zitten, in de ruimte van de zitplek (+X = voor). Bank: 70 cm ervoor. Ligplek in
	 *  een bedstee (2026-11-25): opzij, aan de open kant van de bedstee (setup_hattem_deco.py). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Seat")
	FVector2D ApproachOffset = FVector2D(70.f, 0.f);

	/** Lengte langs Y; een stoel is gewoon een korte bank. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Seat", meta = (ClampMin = 30, Units = "cm"))
	float Length = 160.f;

	/** Echt model in plaats van de blokken (leeg = blokken). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Seat")
	TObjectPtr<UStaticMesh> BenchMesh;

	virtual void OnConstruction(const FTransform& Transform) override;

	/** Aantal zitplekken langs de bank. */
	int32 GetNumSlots() const;
	bool HasFreeSlot() const;
	/** Gaat op de vrije plek zitten die het dichtst bij Who is. False als de bank vol is of Who niet kan zitten. */
	bool TrySit(AActor* Who);
	/** Plek vóór de bank (wereld) bij de vrije zitplek die het dichtst bij From is: daar loopt een NPC heen. */
	FVector GetApproachPoint(const FVector& From) const;

protected:
	virtual void BeginPlay() override;

private:
	UFUNCTION()
	void HandleInteracted(UEWInteractableComponent* InInteractable, AActor* InteractingActor);

	void HandleLeftSeat(AActor* LeftSeat, int32 Slot);
	void ApplyShape();
	/** Y (lokaal) van zitplek Slot. */
	float SlotY(int32 Slot) const;
	/** Vrije zitplek het dichtst bij een wereldpunt, of INDEX_NONE. */
	int32 NearestFreeSlot(const FVector& From) const;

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

	/** Wie er nu zit, per zitplek. */
	TArray<TWeakObjectPtr<UEWSitComponent>> Sitters;
};
