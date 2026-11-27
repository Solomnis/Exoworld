#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "EWShopComponent.generated.h"

class UEWInteractableComponent;

/**
 * Kopen bij een kramer (2026-11-27, feedback "ik kan nog niets kopen op de markt"). Wordt door UEWFeelingsComponent aan
 * een NPC gehangen als Config/EWWinkels.json een regel voor zijn SpeakerName heeft. Alleen tijdens "Verkopen" verschijnt
 * "[E] Kopen: <waar> (<prijs> stuiver)"; de speler betaalt met DA_Item_Stuiver uit zijn inventaris en krijgt het
 * voorwerp. De kramer zegt iets (ondertitel) en kijkt de koper aan.
 */
UCLASS(ClassGroup = (Exoworld))
class EXOWORLDGAMEPLAY_API UEWShopComponent : public UActorComponent
{
	GENERATED_BODY()

public:
	UEWShopComponent();

	/** Hangt een winkel aan Owner als er een regel voor Speaker is; anders niets. */
	static void AttachIfVendor(AActor* Owner, const FText& Speaker);

	FString Good;
	FString ItemAsset;
	FString EconomyGood;
	int32 Price = 1;
	FText Speaker;

	/** De koop zelf (betalen, voorwerp, ondertitel); ook gebruikt door ew.Koop. */
	void BuyFor(AActor* Buyer);

protected:
	virtual void BeginPlay() override;
	virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;

private:
	UFUNCTION()
	void HandleInteracted(UEWInteractableComponent* InInteractable, AActor* InteractingActor);

	UPROPERTY(Transient)
	TObjectPtr<UEWInteractableComponent> Interactable;
};
