#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "EWFerryCrossing.generated.h"

class UEWInteractableComponent;
class UStaticMeshComponent;

/**
 * HQ01 S4 + S5 (order 002, 2026-12-08): de oversteek met Berend als korte scène.
 * - "Instappen" op de schuit kan zodra `HQ01.Touw` = 1 en `HQ01.Overgestoken` = 0.
 * - Berend roeit (QUESTS: "je kunt Berend laten roeien"; een roeiproef komt later). De schuit vaart OutDistance de
 *   rivier op (+X van deze actor), dan komt de golf: `HQ01.Overgestoken` = 1 en "Vasthouden Touw" staat GripWindow s open.
 *   Gemist = opnieuw vanaf het vastgrijpen (geen verlies van voortgang). Gelukt = `HQ01.TouwVastgehouden` = 1, terug.
 * - Speler en Berend (eerste actor met tag `Berend`) varen mee; de speler kan niet lopen tijdens de vaart.
 * Console: ew.Ferry start | grip (headless tests).
 */
UCLASS(ClassGroup = (Exoworld))
class EXOWORLDGAMEPLAY_API AEWFerryCrossing : public AActor
{
	GENERATED_BODY()

public:
	AEWFerryCrossing();

	UPROPERTY(VisibleAnywhere, Category = "Veer")
	TObjectPtr<UStaticMeshComponent> Boat;

	UPROPERTY(VisibleAnywhere, Category = "Veer")
	TObjectPtr<UEWInteractableComponent> Board;

	UPROPERTY(VisibleAnywhere, Category = "Veer")
	TObjectPtr<UEWInteractableComponent> Grip;

	UPROPERTY(EditAnywhere, Category = "Veer", meta = (Units = "cm"))
	float OutDistance = 6000.f;

	UPROPERTY(EditAnywhere, Category = "Veer", meta = (Units = "cm/s"))
	float Speed = 450.f;

	UPROPERTY(EditAnywhere, Category = "Veer", meta = (Units = "s"))
	float GripWindow = 5.f;

	void StartCrossing(AActor* Player);
	void TryGrip();
	bool IsBusy() const { return Phase != EPhase::Idle; }

	virtual void Tick(float DeltaSeconds) override;

protected:
	virtual void BeginPlay() override;

private:
	enum class EPhase : uint8 { Idle, Out, Wave, Back };

	UFUNCTION()
	void HandleBoard(UEWInteractableComponent* Interactable, AActor* ByActor);
	UFUNCTION()
	void HandleGrip(UEWInteractableComponent* Interactable, AActor* ByActor);

	void Say(const TCHAR* Speaker, const TCHAR* Line, float Duration = 4.f);
	void SetPhase(EPhase NewPhase);
	void Finish();
	void UpdateBoardPrompt() const;

	EPhase Phase = EPhase::Idle;
	float PhaseTime = 0.f;
	float Travelled = 0.f;
	int32 Misses = 0;
	FVector Home;
	TWeakObjectPtr<AActor> Rider;
	TWeakObjectPtr<AActor> Berend;
};
