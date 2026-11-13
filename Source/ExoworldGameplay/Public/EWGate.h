#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "EWGate.generated.h"

class UStaticMeshComponent;

/**
 * Stadspoort met beweegbare deuren en valhek (roadmap "Poortwachters", 2026-11-13).
 *
 * Oorsprong op de vloer van de doorgang, lokaal +X = naar buiten (veldzijde). De delen zijn gewone mesh-componenten
 * (DoorL, DoorR, Portcullis) die setup_hattem_gates.py neerzet en vult; hun plek in de editor is de DICHTE stand.
 * Open: deuren DoorOpenAngle gedraaid om hun scharnier (L met +, R met -), valhek PortcullisLift omhoog.
 *
 * 's Avonds (CloseHour) gaan de deuren dicht en zakt daarna het valhek; 's ochtends (OpenHour) andersom. Met bNeedsGuard
 * gebeurt dat pas als er een wachter bij de poort staat (een NPC met dagritme-activiteit GuardActivity binnen
 * GuardRadius); zonder wachter blijft de poort zoals hij is. Bij het laden staat de poort meteen in de stand die bij
 * het uur hoort. NPC's met een dagritme lopen door een dichte poort heen (de wacht laat dorpelingen door); de speler niet.
 * Console: ew.Gates (stand van alle poorten), cvar ew.GateForce (-1 = volgens de klok, 0 = open, 1 = dicht).
 */
UCLASS(ClassGroup = (Exoworld))
class EXOWORLDGAMEPLAY_API AEWGate : public AActor
{
	GENERATED_BODY()

public:
	AEWGate();

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Gate")
	TObjectPtr<UStaticMeshComponent> DoorL;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Gate")
	TObjectPtr<UStaticMeshComponent> DoorR;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Gate")
	TObjectPtr<UStaticMeshComponent> Portcullis;

	/** Hoek van een open deur t.o.v. de dichte stand (graden; teken: naar welke kant de deuren opendraaien). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Gate")
	float DoorOpenAngle = -92.f;

	/** Zo ver hangt het valhek omhoog als de poort open is. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Gate", meta = (Units = "cm"))
	float PortcullisLift = 440.f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Gate", meta = (ClampMin = 0, ClampMax = 24))
	float CloseHour = 21.5f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Gate", meta = (ClampMin = 0, ClampMax = 24))
	float OpenHour = 6.f;

	/** Alleen sluiten/openen als er een wachter is. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Gate")
	bool bNeedsGuard = false;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Gate")
	FName GuardActivity = TEXT("Wacht");

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Gate", meta = (Units = "cm"))
	float GuardRadius = 2500.f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Gate", meta = (Units = "s"))
	float DoorTime = 6.f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Gate", meta = (Units = "s"))
	float PortcullisTime = 8.f;

	UFUNCTION(BlueprintPure, Category = "Gate")
	bool IsClosed() const { return bWantClosed; }

	/** Hoe dicht: 0 = open, 1 = deuren en valhek dicht. */
	UFUNCTION(BlueprintPure, Category = "Gate")
	float GetClosedAmount() const { return 0.5f * (DoorAlpha + PortcullisAlpha); }

	FString Describe() const;

protected:
	virtual void BeginPlay() override;
	virtual void Tick(float DeltaSeconds) override;

private:
	bool InNightWindow(float Hour) const;
	bool GuardPresent() const;
	void LetVillagersThrough();
	void Apply();

	FTransform DoorLClosed, DoorRClosed, PortcullisClosed;
	float DoorAlpha = 0.f;            // 0 open, 1 dicht
	float PortcullisAlpha = 0.f;
	bool bWantClosed = false;
	bool bInitialized = false;
	float GuardCheckTimer = 0.f;
	bool bGuardCached = false;
	int32 GuardSeen = 0;
	float VillagerTimer = 0.f;
};
