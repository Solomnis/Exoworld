#pragma once

#include "CoreMinimal.h"
#include "Components/SceneComponent.h"
#include "GameplayTagContainer.h"
#include "EWInteractableComponent.generated.h"

class UAnimSequenceBase;

/** Eén interactie-animatie met het moment waarop de hand het object raakt. */
USTRUCT(BlueprintType)
struct FEWInteractionAnimation
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Interaction")
	TObjectPtr<UAnimSequenceBase> Animation = nullptr;

	/** Moment (seconden, bij afspeelsnelheid 1) waarop de hand het object raakt. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Interaction", meta = (ClampMin = 0, Units = "s"))
	float ContactTime = 0.4f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Interaction", meta = (ClampMin = 0.1))
	float PlayRate = 1.f;

	/** Deel van de animatie dat speelt (seconden); EndTime 0 = tot het eind. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Interaction", meta = (ClampMin = 0, Units = "s"))
	float StartTime = 0.f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Interaction", meta = (ClampMin = 0, Units = "s"))
	float EndTime = 0.f;

	/** Optioneel daarna nog een animatie in dezelfde montage, bijv. opstaan na het bukken. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Interaction")
	TObjectPtr<UAnimSequenceBase> FollowUp = nullptr;

	/** Tot waar de vervolganimatie speelt (seconden); 0 = tot het eind. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Interaction", meta = (ClampMin = 0, Units = "s"))
	float FollowUpEndTime = 0.f;

	/** True als alleen een deel speelt of er een vervolg is (dan bouwt de speler zelf een montage). */
	bool NeedsCustomMontage() const { return StartTime > 0.f || EndTime > 0.f || FollowUp != nullptr; }
};

DECLARE_DYNAMIC_MULTICAST_DELEGATE_TwoParams(FEWInteractedSignature, UEWInteractableComponent*, Interactable, AActor*, Instigator);

/**
 * Maakt een actor iets waar de speler mee kan interacteren (deur, voorwerp, stoel, ladder).
 * Data-gedreven: het soort interactie is een gameplay-tag, de tekst staat in de component.
 * De positie van de component is het punt waar de speler naar moet kijken / bij moet staan.
 *
 * Gedrag koppelen: in C++ via OnInteracted, in Blueprint via het event "On Interacted".
 *
 * Contextuele animatie (optioneel): de speler kiest de linker- of rechterhand (kant van het doel), stapt naar
 * StandDistance van het handdoel, speelt de animatie af; hand-IK trekt de hand rond het contactmoment precies
 * naar het handdoel en op het contactmoment gebeurt het effect (OnInteracted).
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

	/** Animatie met de linkerhand (AnimSequence of montage, ook uit een compatibel skelet). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Interaction|Animation")
	FEWInteractionAnimation LeftHand;

	/** Animatie met de rechterhand. Zijn beide gezet, dan kiest de speler de hand aan de kant van het doel. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Interaction|Animation")
	FEWInteractionAnimation RightHand;

	/** Afstand tot het handdoel waar de speler gaat staan; 0 = blijven staan waar je bent. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Interaction|Animation", meta = (ClampMin = 0, Units = "cm"))
	float StandDistance = 0.f;

	/** Zijwaartse verschuiving van het lichaam t.o.v. het handdoel, zodat de gekozen hand er natuurlijk bij kan. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Interaction|Animation", meta = (ClampMin = 0, Units = "cm"))
	float StandSideOffset = 20.f;

	/** True = van beide kanten bruikbaar (deur); false = alleen van de voorkant (+X van het handdoel). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Interaction|Animation")
	bool bTwoSided = false;

	/** True = van elke kant bruikbaar (voorwerp op de grond); de speler kijkt dan recht naar het handdoel. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Interaction|Animation")
	bool bApproachFromAnySide = false;

	/**
	 * True = de hand gaat helemaal naar het doel en de rug buigt voorover als de arm te kort is
	 * (iets van de grond pakken). False = ver van de animatie-hand alleen een beetje bijtrekken.
	 */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Interaction|Animation")
	bool bReachWithBody = false;

	/** Waar de hand naartoe gaat (bijv. de klink of de knop). Leeg = deze component zelf. Het handdoel kijkt langs +X. */
	UPROPERTY(Transient, BlueprintReadWrite, Category = "Interaction|Animation")
	TObjectPtr<USceneComponent> HandTarget;

	/** Afstand van de hand vóór het oppervlak van het handdoel (helft van de dikte van knop/deur). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Interaction|Animation", meta = (Units = "cm"))
	float HandSurfaceOffset = 3.f;

	bool HasAnimation() const { return LeftHand.Animation || RightHand.Animation; }
	const USceneComponent* GetHandTarget() const { return HandTarget ? HandTarget.Get() : this; }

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
