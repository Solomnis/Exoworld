#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "EWCannon.generated.h"

class UEWInteractableComponent;
class UPointLightComponent;
class USoundBase;
class UMaterialInterface;
class UStaticMeshComponent;

/**
 * Bedienbare bus (licht geschut) op een bolwerk (2026-11-27, feedback 2 "ik kan het cannon niet gebruiken").
 * Onzichtbaar: het geschut zelf zit in de bolwerkmesh; deze actor staat op de voet van de affuit (oorsprong op het dek,
 * +X = schietrichting) en voegt de bediening toe. [E] "Bus afvuren" -> mondingsflits, knal (SW_Kanonschot), kruitrook
 * die uit de monding rolt en opstijgt; daarna [E] "Bus laden" (een paar seconden), dan weer afvuren. Een NPC in de buurt
 * roept iets. Geplaatst door Tools/Unreal/setup_cannons.py.
 */
UCLASS(ClassGroup = (Exoworld))
class EXOWORLDGAMEPLAY_API AEWCannon : public AActor
{
	GENERATED_BODY()

public:
	AEWCannon();

	/** Monding ten opzichte van de actor (cm). */
	UPROPERTY(EditAnywhere, Category = "Kanon")
	FVector MuzzleOffset = FVector(145.f, 0.f, 105.f);

	/** Waar de speler staat om te bedienen (achter de staart van de affuit). */
	UPROPERTY(EditAnywhere, Category = "Kanon")
	FVector UseOffset = FVector(-120.f, 0.f, 90.f);

	UPROPERTY(EditAnywhere, Category = "Kanon", meta = (ClampMin = 0, Units = "s"))
	float LoadTime = 4.f;

	/** Vuur nu (ook voor ew.Kanon). */
	void Fire(AActor* Shooter);

protected:
	virtual void OnConstruction(const FTransform& Transform) override;
	virtual void BeginPlay() override;
	virtual void Tick(float DeltaSeconds) override;

private:
	UFUNCTION()
	void HandleInteracted(UEWInteractableComponent* InInteractable, AActor* InteractingActor);

	void UpdatePrompt();
	void ShoutNearby(AActor* Shooter);

	UPROPERTY(VisibleAnywhere, Category = "Kanon")
	TObjectPtr<UEWInteractableComponent> Interactable;

	UPROPERTY(VisibleAnywhere, Category = "Kanon")
	TObjectPtr<UPointLightComponent> Flash;

	UPROPERTY(Transient)
	TObjectPtr<USoundBase> ShotSound;

	UPROPERTY(Transient)
	TObjectPtr<UMaterialInterface> SmokeMaterial;

	struct FPuff
	{
		TWeakObjectPtr<UStaticMeshComponent> Mesh;
		FVector Velocity;
		float Age = 0.f;
		float Life = 5.f;
		float Size0 = 0.3f;
		float Size1 = 3.f;
		float Opacity0 = 0.6f;
	};
	TArray<FPuff> Puffs;

	bool bLoaded = true;
	float LoadLeft = 0.f;
	float FlashLeft = 0.f;
};
