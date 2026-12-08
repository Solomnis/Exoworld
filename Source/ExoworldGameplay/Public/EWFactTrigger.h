#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "EWFactTrigger.generated.h"

class UBoxComponent;

/**
 * Onzichtbare zone die een wereldfeit zet als de speler erin loopt (order 002, HQ01: `HQ01.PoortDoor` achter de
 * Dijkpoort). Optioneel alleen als `IfFact` == `IfValue` (bijv. alleen tijdens de quest). Eenmalig: staat het feit al op
 * `Value`, dan gebeurt er niets. Geplaatst door scripts (Tools/Unreal/setup_hq01_veer.py).
 */
UCLASS(ClassGroup = (Exoworld))
class EXOWORLDGAMEPLAY_API AEWFactTrigger : public AActor
{
	GENERATED_BODY()

public:
	AEWFactTrigger();

	UPROPERTY(EditAnywhere, Category = "Feit")
	FName Fact;

	UPROPERTY(EditAnywhere, Category = "Feit")
	int32 Value = 1;

	UPROPERTY(EditAnywhere, Category = "Feit")
	FName IfFact;

	UPROPERTY(EditAnywhere, Category = "Feit")
	int32 IfValue = 1;

	UPROPERTY(VisibleAnywhere, Category = "Feit")
	TObjectPtr<UBoxComponent> Zone;

protected:
	virtual void BeginPlay() override;

private:
	UFUNCTION()
	void HandleOverlap(UPrimitiveComponent* OverlappedComp, AActor* Other, UPrimitiveComponent* OtherComp, int32 BodyIndex,
		bool bFromSweep, const FHitResult& Sweep);
};
