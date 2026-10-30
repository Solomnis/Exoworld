#pragma once

#include "CoreMinimal.h"
#include "EWSaveable.h"
#include "GameFramework/Actor.h"
#include "EWDoor.generated.h"

class UEWInteractableComponent;
class UStaticMeshComponent;

/**
 * Draaideur: gaat open van de speler af en sluit weer. De actor-oorsprong is de onderkant van het
 * scharnier; het deurblad ligt langs +Y. Standaardmaat 85 x 185 cm (de deuropening van de schaalmuur).
 * Het blad is voorlopig een geschaalde kubus; later een echte mesh via de Blender-pipeline.
 */
UCLASS(ClassGroup = (Exoworld))
class EXOWORLDGAMEPLAY_API AEWDoor : public AActor, public IEWSaveable
{
	GENERATED_BODY()

public:
	AEWDoor();

	UPROPERTY(EditAnywhere, Category = "Door", meta = (ClampMin = 0, ClampMax = 180))
	float OpenAngle = 95.f;

	/** Seconden voor helemaal open of dicht. */
	UPROPERTY(EditAnywhere, Category = "Door", meta = (ClampMin = 0.05, Units = "s"))
	float OpenTime = 0.9f;

	UPROPERTY(EditAnywhere, Category = "Door")
	FVector DoorSize = FVector(4.f, 85.f, 185.f);

	UFUNCTION(BlueprintPure, Category = "Door")
	bool IsOpen() const { return TargetYaw != 0.f; }

protected:
	virtual void OnConstruction(const FTransform& Transform) override;
	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;
	virtual void Tick(float DeltaSeconds) override;
	virtual void OnStateLoaded() override;

private:
	UFUNCTION()
	void HandleInteracted(UEWInteractableComponent* InInteractable, AActor* InteractingActor);

	void UpdatePrompt();

	/** Duwkant van de klink: dicht = van beide kanten; open = alleen de kant waarvan de deur weg beweegt. */
	void UpdateApproach();

	UPROPERTY(VisibleAnywhere, Category = "Door")
	TObjectPtr<USceneComponent> Hinge;

	UPROPERTY(VisibleAnywhere, Category = "Door")
	TObjectPtr<UStaticMeshComponent> Panel;

	/** Waar de hand de deur pakt/duwt: vrije rand op handhoogte, draait mee met het scharnier. */
	UPROPERTY(VisibleAnywhere, Category = "Door")
	TObjectPtr<USceneComponent> Handle;

	UPROPERTY(VisibleAnywhere, Category = "Door")
	TObjectPtr<UEWInteractableComponent> Interactable;

	/** Doelstand van het scharnier; 0 = dicht. Wordt opgeslagen. */
	UPROPERTY(SaveGame)
	float TargetYaw = 0.f;
};
