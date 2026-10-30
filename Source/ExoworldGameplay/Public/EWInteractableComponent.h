#pragma once

#include "CoreMinimal.h"
#include "Components/SceneComponent.h"
#include "GameplayTagContainer.h"
#include "EWInteractableComponent.generated.h"

class UAnimSequenceBase;

DECLARE_DYNAMIC_MULTICAST_DELEGATE_TwoParams(FEWInteractedSignature, UEWInteractableComponent*, Interactable, AActor*, Instigator);

/**
 * Maakt een actor iets waar de speler mee kan interacteren (deur, voorwerp, stoel, ladder).
 * Data-gedreven: het soort interactie is een gameplay-tag, de tekst staat in de component.
 * De positie van de component is het punt waar de speler naar moet kijken / bij moet staan.
 *
 * Gedrag koppelen: in C++ via OnInteracted, in Blueprint via het event "On Interacted".
 *
 * Contextuele animatie (optioneel): de speler stapt naar StandDistance van dit punt (aan zijn eigen kant),
 * draait ernaartoe, speelt InteractionAnimation af en op ContactTime gebeurt het effect (OnInteracted).
 */
UCLASS(ClassGroup = (Exoworld), meta = (BlueprintSpawnableComponent))
class EXOWORLDGAMEPLAY_API UEWInteractableComponent : public USceneComponent
{
	GENERATED_BODY()

public:
	UEWInteractableComponent();

	/** Soort interactie, bijv. Interaction.Door. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Interaction", meta = (Categories = "Interaction"))
	FGameplayTag InteractionType;

	/** Wat de prompt toont, bijv. "Openen". */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Interaction")
	FText ActionText;

	/** Naam van het voorwerp in de prompt, bijv. "Deur". */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Interaction")
	FText ObjectName;

	/** Maximale afstand tussen speler en dit punt. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Interaction", meta = (ClampMin = 0, Units = "cm"))
	float InteractionRange = 220.f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Interaction")
	bool bEnabled = true;

	/** Animatie van de speler (AnimSequence of montage, ook uit een compatibel skelet). Leeg = direct effect. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Interaction|Animation")
	TObjectPtr<UAnimSequenceBase> InteractionAnimation;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Interaction|Animation", meta = (ClampMin = 0.1))
	float AnimationPlayRate = 1.f;

	/** Moment in de animatie (seconden, bij afspeelsnelheid 1) waarop de hand het object raakt. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Interaction|Animation", meta = (ClampMin = 0, Units = "s"))
	float ContactTime = 0.4f;

	/** Afstand van het interactiepunt waar de speler gaat staan; 0 = blijven staan waar je bent. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Interaction|Animation", meta = (ClampMin = 0, Units = "cm"))
	float StandDistance = 0.f;

	UPROPERTY(BlueprintAssignable, Category = "Interaction")
	FEWInteractedSignature OnInteracted;

	/** Voert de interactie uit (meldt het aan alle luisteraars). */
	UFUNCTION(BlueprintCallable, Category = "Interaction")
	void Interact(AActor* Instigator);

	/** "Openen Deur" of alleen "Openen" als er geen naam is. */
	FText GetPromptText() const;

	/** Alle interactieve componenten in deze wereld (klein aantal per gebied; later per cel). */
	static void GetInteractablesInWorld(const UWorld* World, TArray<UEWInteractableComponent*>& Out);

protected:
	virtual void OnRegister() override;
	virtual void OnUnregister() override;

private:
	static TArray<TWeakObjectPtr<UEWInteractableComponent>> Registry;
};
