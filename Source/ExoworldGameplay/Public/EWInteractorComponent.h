#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "EWInteractorComponent.generated.h"

class UEWInteractableComponent;
class UEWInteractionPromptWidget;

DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(FEWFocusChangedSignature, UEWInteractableComponent*, NewFocus);

/**
 * Zit op het personage van de speler. Kiest een paar keer per seconde het interactieve punt waar
 * de speler het best naar kijkt (binnen bereik, met zicht), toont een prompt en voert de
 * interactie uit bij Interact().
 */
UCLASS(ClassGroup = (Exoworld), meta = (BlueprintSpawnableComponent))
class EXOWORLDGAMEPLAY_API UEWInteractorComponent : public UActorComponent
{
	GENERATED_BODY()

public:
	UEWInteractorComponent();

	/** Alleen punten binnen deze hoek van het kijkcentrum (graden). */
	UPROPERTY(EditAnywhere, Category = "Interaction", meta = (ClampMin = 0, ClampMax = 180))
	float MaxViewAngle = 40.f;

	/** Toetsnaam in de prompt. */
	UPROPERTY(EditAnywhere, Category = "Interaction")
	FText KeyLabel = NSLOCTEXT("Exoworld", "InteractKey", "E");

	UPROPERTY(BlueprintAssignable, Category = "Interaction")
	FEWFocusChangedSignature OnFocusChanged;

	UFUNCTION(BlueprintCallable, Category = "Interaction")
	void Interact();

	UFUNCTION(BlueprintPure, Category = "Interaction")
	UEWInteractableComponent* GetFocus() const { return Focus.Get(); }

protected:
	virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;
	virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;

private:
	UEWInteractableComponent* FindBestInteractable() const;
	void SetFocus(UEWInteractableComponent* NewFocus);
	void UpdatePrompt();

	TWeakObjectPtr<UEWInteractableComponent> Focus;

	UPROPERTY(Transient)
	TObjectPtr<UEWInteractionPromptWidget> Prompt;
};
