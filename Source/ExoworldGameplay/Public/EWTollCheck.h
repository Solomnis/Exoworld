#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "EWTollCheck.generated.h"

class UBoxComponent;

/**
 * Tolcontrole in een poortdoorgang (2026-11-27, feedback 2026-11-26 (7) "de poortwachter reageert niet als je de tol
 * niet betaalt"). Onzichtbare zone; +X = naar buiten (veldkant). Loopt de speler erin terwijl het wereldfeit Fact nog 0
 * is en de wacht (SpeakerName = Guard) binnen GuardRange staat, dan roept de wacht hem terug, kijkt hem aan en zet hem
 * PushBack cm naar buiten. Is de wacht weg (eten, slapen), dan glipt de speler erdoor. Geplaatst door
 * Tools/Unreal/setup_hattem_gates.py (Dijkpoort).
 */
UCLASS(ClassGroup = (Exoworld))
class EXOWORLDGAMEPLAY_API AEWTollCheck : public AActor
{
	GENERATED_BODY()

public:
	AEWTollCheck();

	/** Mag de speler door? Elke waarde behalve 0: 1 = betaald, 2 = uitstel van de poortwachter (HQ01). */
	static bool MayPass(int32 FactValue) { return FactValue != 0; }

	UPROPERTY(EditAnywhere, Category = "Tol")
	FName Fact = TEXT("TolBetaald_Dijkpoort");

	UPROPERTY(EditAnywhere, Category = "Tol")
	FText Guard;

	UPROPERTY(EditAnywhere, Category = "Tol", meta = (Units = "cm"))
	float GuardRange = 3000.f;

	UPROPERTY(EditAnywhere, Category = "Tol", meta = (Units = "cm"))
	float PushBack = 450.f;

	UPROPERTY(VisibleAnywhere, Category = "Tol")
	TObjectPtr<UBoxComponent> Zone;

protected:
	virtual void BeginPlay() override;

private:
	UFUNCTION()
	void HandleOverlap(UPrimitiveComponent* OverlappedComp, AActor* Other, UPrimitiveComponent* OtherComp, int32 BodyIndex,
		bool bFromSweep, const FHitResult& Sweep);

	double LastShout = -100.0;
};
