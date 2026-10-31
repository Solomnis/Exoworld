#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "EWInteractableComponent.h"
#include "EWInteractorComponent.generated.h"

class UEWInteractionPromptWidget;
class UEWItemDefinition;
class UAnimMontage;

/** De gekozen interactie-animatie (welke hand) voor de lopende interactie. */
struct FEWInteractionAnimationChoice
{
	FEWInteractionAnimation Settings;
	bool bRightHand = false;
};

DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(FEWFocusChangedSignature, UEWInteractableComponent*, NewFocus);

/**
 * Zit op het personage van de speler. Kiest een paar keer per seconde het interactieve punt waar
 * de speler het best naar kijkt (binnen bereik, met zicht), toont een prompt en voert de
 * interactie uit bij Interact(). Heeft het doel een animatie, dan loopt een korte reeks:
 * uitlijnen (naar de stand-plek, gezicht naar het object) -> animatie -> effect op het contactmoment.
 * Tijdens die reeks negeert het personage beweeg-invoer.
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

	/** Tijd om naar de stand-plek te stappen en te draaien. */
	UPROPERTY(EditAnywhere, Category = "Interaction|Animation", meta = (ClampMin = 0, Units = "s"))
	float AlignDuration = 0.25f;

	UPROPERTY(EditAnywhere, Category = "Interaction|Animation", meta = (ClampMin = 0, Units = "s"))
	float AnimationBlendIn = 0.2f;

	UPROPERTY(EditAnywhere, Category = "Interaction|Animation", meta = (ClampMin = 0, Units = "s"))
	float AnimationBlendOut = 0.3f;

	/** Hand-IK rond het contactmoment: aanloop ervoor, vasthouden erna, loslaten (seconden). */
	UPROPERTY(EditAnywhere, Category = "Interaction|Hand IK", meta = (ClampMin = 0, Units = "s"))
	float HandReachTime = 0.35f;

	UPROPERTY(EditAnywhere, Category = "Interaction|Hand IK", meta = (ClampMin = 0, Units = "s"))
	float HandHoldTime = 0.3f;

	UPROPERTY(EditAnywhere, Category = "Interaction|Hand IK", meta = (ClampMin = 0, Units = "s"))
	float HandReleaseTime = 0.35f;

	/** True tijdens een interactie-animatie (dan geen nieuwe interactie). */
	UFUNCTION(BlueprintPure, Category = "Interaction")
	bool IsBusy() const { return Phase != EPhase::Idle; }

	UFUNCTION(BlueprintCallable, Category = "Interaction")
	void Interact();

	/**
	 * Legt een stuk van Item uit de inventaris voor de voeten neer, met de oppak-animatie (hurken, hand naar de grond,
	 * opstaan). Zonder Item: de laatst toegevoegde stapel (tot er een inventarisscherm is). False als het niet kan.
	 */
	UFUNCTION(BlueprintCallable, Category = "Interaction")
	bool PutDown(UEWItemDefinition* Item = nullptr);

	/** Afstand voor de voeten waar het voorwerp neerkomt. */
	UPROPERTY(EditAnywhere, Category = "Interaction|Put Down", meta = (ClampMin = 0, Units = "cm"))
	float PutDownDistance = 42.f;

	/** Interactie met een bepaald punt, ook zonder dat de speler ernaar kijkt (scripts, AI, tests). */
	UFUNCTION(BlueprintCallable, Category = "Interaction")
	void InteractWith(UEWInteractableComponent* Target);

	UFUNCTION(BlueprintPure, Category = "Interaction")
	UEWInteractableComponent* GetFocus() const { return Focus.Get(); }

protected:
	virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;
	virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;

private:
	enum class EPhase : uint8 { Idle, Aligning, Playing };

	UEWInteractableComponent* FindBestInteractable() const;
	void BeginAnimatedInteraction(UEWInteractableComponent* Target);
	void StartAnimation();
	void TriggerContact();
	void FinishAnimatedInteraction();
	void UpdateHandIK();
	UAnimMontage* MakeInteractionMontage(const FEWInteractionAnimation& Settings) const;
	FVector GetHandTargetLocation() const;
	void SetFocus(UEWInteractableComponent* NewFocus);
	void UpdatePrompt();

	TWeakObjectPtr<UEWInteractableComponent> Focus;

	EPhase Phase = EPhase::Idle;
	TWeakObjectPtr<UEWInteractableComponent> ActiveTarget;
	FVector AlignStartLocation = FVector::ZeroVector;
	FVector AlignEndLocation = FVector::ZeroVector;
	FQuat AlignStartRotation = FQuat::Identity;
	FQuat AlignEndRotation = FQuat::Identity;
	float AlignElapsed = 0.f;
	FEWInteractionAnimationChoice Choice;
	float PlayElapsed = 0.f;
	/** Horizontale richting van het handdoel naar de kant waar de speler staat. */
	FVector ApproachNormal = FVector::ForwardVector;
	/** Neerleggen: welk voorwerp en waar (vloerpunt). */
	UPROPERTY(Transient)
	TObjectPtr<UEWItemDefinition> PutDownItem;
	FVector PutDownPoint = FVector::ZeroVector;
	bool bPuttingDown = false;
	void SpawnPutDownItem();

	FTimerHandle ContactTimer;
	FTimerHandle FinishTimer;

	UPROPERTY(Transient)
	TObjectPtr<UEWInteractionPromptWidget> Prompt;
};
