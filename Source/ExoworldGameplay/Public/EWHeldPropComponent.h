#pragma once

#include "CoreMinimal.h"
#include "Components/StaticMeshComponent.h"
#include "EWHeldPropComponent.generated.h"

class USkeletalMeshComponent;

/**
 * Rekwisiet in de hand van een personage (bezem, hamer, kroes) tijdens een activiteit.
 *
 * Volgt de hand van het zichtbare lichaam: het MetaHuman-lichaam ("Body") van het uiterlijk als dat er is, anders
 * de mesh van het personage. De greep (midden van de vuist, richting van de steel) wordt elke frame na de animatie
 * uit de botten van de hand berekend (pols, knokkels, duim), dus zonder de assen van het skelet te kennen.
 *  - één hand: de steel (+Z van het model) ligt in de vuist met de kop aan de duimkant (hamer, kroes);
 *  - twee handen (AimSocket): de steel loopt van de ene vuist naar de andere (bezem, hooivork).
 * Modellen: steel langs +Z, oorsprong op de plek van de (onderste) hand.
 */
UCLASS(ClassGroup = Exoworld)
class EXOWORLDGAMEPLAY_API UEWHeldPropComponent : public UStaticMeshComponent
{
	GENERATED_BODY()

public:
	UEWHeldPropComponent();

	/** Rekwisiet tonen. Offset: alleen de plek telt, een verschuiving in de assen van het model (bijstellen van de greep). */
	void Hold(UStaticMesh* Mesh, FName Socket, FName AimSocket, const FTransform& Offset);
	/** Rekwisiet weg. */
	void Release();
	bool IsHolding() const { return bHolding; }

	virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;

private:
	/** Het zichtbare lichaam met dit bot: "Body" van een aangehangen uiterlijk, anders de mesh van het personage. */
	USkeletalMeshComponent* FindBody(FName Socket) const;

	TWeakObjectPtr<USkeletalMeshComponent> Body;
	FName HoldSocket;
	FName AimAt;
	FVector GripOffset = FVector::ZeroVector;
	bool bHolding = false;
	/** Steel in twee handen: de andere hand is nu de onderste (blad/kop blijft beneden, 2026-11-23). */
	bool bSwapHands = false;
};
