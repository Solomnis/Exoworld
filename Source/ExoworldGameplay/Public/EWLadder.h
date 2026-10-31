#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "EWLadder.generated.h"

class UEWInteractableComponent;
class UInstancedStaticMeshComponent;
class UStaticMeshComponent;

/**
 * Een ladder (tijdelijke vorm van blokken). De oorsprong staat op de grond onder het midden van de onderste sport;
 * je klimt vanaf de +X-kant (met je gezicht naar -X). De sporten liggen op de afstand van de klimanimatie
 * (41,5 cm, eerste op 42 cm), zodat handen en voeten op een sport komen.
 * Zet hem tegen een muur die even hoog is: bovenaan grijpt de speler de rand van de muur en trekt zich op.
 * De ladder botst nergens mee (je kunt erdoor lopen), zodat hij de voet-IK, de camera en het grijpen niet stoort.
 */
UCLASS(ClassGroup = (Exoworld))
class EXOWORLDGAMEPLAY_API AEWLadder : public AActor
{
	GENERATED_BODY()

public:
	AEWLadder();

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Ladder", meta = (ClampMin = 100, Units = "cm"))
	float Height = 300.f;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Ladder", meta = (ClampMin = 10, Units = "cm"))
	float RungSpacing = 41.5f;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Ladder", meta = (ClampMin = 5, Units = "cm"))
	float FirstRungHeight = 42.f;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Ladder", meta = (ClampMin = 20, Units = "cm"))
	float Width = 50.f;

	/** Bezet: geen prompt zolang iemand op de ladder staat. */
	void SetInUse(bool bInUse);

	virtual void OnConstruction(const FTransform& Transform) override;

protected:
	virtual void BeginPlay() override;

private:
	UFUNCTION()
	void HandleInteracted(UEWInteractableComponent* InInteractable, AActor* InteractingActor);

	UPROPERTY(VisibleAnywhere, Category = "Ladder")
	TObjectPtr<UStaticMeshComponent> RailLeft;

	UPROPERTY(VisibleAnywhere, Category = "Ladder")
	TObjectPtr<UStaticMeshComponent> RailRight;

	UPROPERTY(VisibleAnywhere, Category = "Ladder")
	TObjectPtr<UInstancedStaticMeshComponent> Rungs;

	UPROPERTY(VisibleAnywhere, Category = "Ladder")
	TObjectPtr<UEWInteractableComponent> Interactable;
};
