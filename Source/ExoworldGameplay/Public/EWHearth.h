#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "EWHearth.generated.h"

class UEWInteractableComponent;

/**
 * De haard van een bewoond huis gebruiken (2026-11-27, feedback 2026-11-26 (25) "ik kan de haard niet gebruiken" en (27)
 * eten uit de pot). Onzichtbare actor op de schouw (setup_hattem_deco.py, +X = de kamer in, oorsprong op de vloer):
 *  - [E] "Warmen": koud-gebaar bij het vuur, Cold van de speler omlaag;
 *  - [E] "Eten uit de pot": eetbeweging, Hunger omlaag, één portie minder. De pot heeft Portions porties en wordt elke
 *    ochtend (na 6 uur) weer gevuld; NPC's die thuis gaan eten (Eten binnen 8 m) nemen ook een portie (TakePortion).
 * Tag EW_Warmte: NPC's in de buurt warmen op (UEWFeelingsComponent).
 */
UCLASS(ClassGroup = (Exoworld))
class EXOWORLDGAMEPLAY_API AEWHearth : public AActor
{
	GENERATED_BODY()

public:
	AEWHearth();

	UPROPERTY(EditAnywhere, Category = "Haard", meta = (ClampMin = 0))
	int32 Portions = 4;

	/** Neemt een portie (NPC of speler). False als de pot leeg is. */
	bool TakePortion(const AActor* Who);
	int32 GetPortionsLeft() const { return Left; }

	/** Zelfde als [E] op het warm- of potpunt (ook voor ew.Haard). */
	void Use(bool bEat, AActor* Who) { if (bEat) { HandleEat(PotPoint, Who); } else { HandleWarm(WarmPoint, Who); } }

	/** Dichtstbijzijnde haard binnen MaxDist (cm) van een punt, of nullptr. */
	static AEWHearth* FindNear(const UWorld* World, const FVector& At, float MaxDist);

protected:
	virtual void BeginPlay() override;
	virtual void Tick(float DeltaSeconds) override;

private:
	UFUNCTION()
	void HandleWarm(UEWInteractableComponent* InInteractable, AActor* InteractingActor);

	UFUNCTION()
	void HandleEat(UEWInteractableComponent* InInteractable, AActor* InteractingActor);

	void Say(const FText& Line) const;
	void UpdatePrompts();

	UPROPERTY(VisibleAnywhere, Category = "Haard")
	TObjectPtr<UEWInteractableComponent> WarmPoint;

	UPROPERTY(VisibleAnywhere, Category = "Haard")
	TObjectPtr<UEWInteractableComponent> PotPoint;

	/** De stoofpot in de ketel: een platte schijf die per portie zakt (leeg = weg). */
	UPROPERTY(VisibleAnywhere, Category = "Haard")
	TObjectPtr<class UStaticMeshComponent> Stew;

	int32 Left = 4;
	int32 FilledDay = -1;
};
