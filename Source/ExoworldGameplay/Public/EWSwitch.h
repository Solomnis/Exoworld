#pragma once

#include "CoreMinimal.h"
#include "EWSaveable.h"
#include "GameFramework/Actor.h"
#include "EWSwitch.generated.h"

class UEWInteractableComponent;
class UPointLightComponent;
class UStaticMeshComponent;

/**
 * Schakelaar met een lamp: indrukken zet de lamp aan of uit. Voorbeeld voor "iets bedienen"
 * (Interaction.Use); later ook voor luiken, hendels, kaarsen. De stand wordt opgeslagen.
 */
UCLASS(ClassGroup = (Exoworld))
class EXOWORLDGAMEPLAY_API AEWSwitch : public AActor, public IEWSaveable
{
	GENERATED_BODY()

public:
	AEWSwitch();

	UFUNCTION(BlueprintPure, Category = "Switch")
	bool IsOn() const { return bOn; }

	/** Lichtsterkte van de lamp als hij aan is (candela). */
	UPROPERTY(EditAnywhere, Category = "Switch", meta = (ClampMin = 0))
	float LightIntensity = 800.f;

protected:
	virtual void OnConstruction(const FTransform& Transform) override;
	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;
	virtual void OnStateLoaded() override;

private:
	UFUNCTION()
	void HandleInteracted(UEWInteractableComponent* InInteractable, AActor* InteractingActor);

	void ApplyState();

	UPROPERTY(EditAnywhere, SaveGame, Category = "Switch")
	bool bOn = false;

	UPROPERTY(VisibleAnywhere, Category = "Switch")
	TObjectPtr<UStaticMeshComponent> Post;

	UPROPERTY(VisibleAnywhere, Category = "Switch")
	TObjectPtr<UStaticMeshComponent> Button;

	UPROPERTY(VisibleAnywhere, Category = "Switch")
	TObjectPtr<UStaticMeshComponent> Bulb;

	UPROPERTY(VisibleAnywhere, Category = "Switch")
	TObjectPtr<UPointLightComponent> Light;

	UPROPERTY(VisibleAnywhere, Category = "Switch")
	TObjectPtr<UEWInteractableComponent> Interactable;
};
