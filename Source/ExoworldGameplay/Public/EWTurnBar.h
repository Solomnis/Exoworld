#pragma once

#include "CoreMinimal.h"
#include "Engine/TimerHandle.h"
#include "EWSaveable.h"
#include "GameFramework/Actor.h"
#include "EWTurnBar.generated.h"

class UEWInteractableComponent;
class UStaticMesh;
class UStaticMeshComponent;

/**
 * Slagboom (draaiboom) bij een stadspoort (2026-12-01, feedback 2026-11-26 "de slagboom staat verkeerd georienteerd").
 * Oorsprong = voet van de draaipaal (zelfde plek en stand als SM_Poort_Slagboom, dat alleen nog de palen heeft). Open
 * ligt de boom langs +X (berm, van de stad af); dicht zwaait hij naar -Y over de weg, in de gaffel van de rustpaal.
 *
 * Begint open. De speler opent/sluit met de interactie; die keuze wordt opgeslagen. Is de boom dicht en loopt er een
 * NPC aan, dan gaat hij even open (een stilstaande wachter telt niet). Alleen dan zoekt de actor naar NPC's.
 * Console: ew.Slagboom [open|dicht] (alle slagboomen, voor tests).
 */
UCLASS(ClassGroup = (Exoworld))
class EXOWORLDGAMEPLAY_API AEWTurnBar : public AActor, public IEWSaveable
{
	GENERATED_BODY()

public:
	AEWTurnBar();

	/** Draaiend deel; oorsprong op de as van de draaipaal, op maaiveld. */
	UPROPERTY(EditAnywhere, Category = "TurnBar")
	TObjectPtr<UStaticMesh> BarMesh;

	/** Stand t.o.v. open als de boom dicht is (graden). */
	UPROPERTY(EditAnywhere, Category = "TurnBar")
	float ClosedYaw = -90.f;

	/** Seconden voor helemaal open of dicht. */
	UPROPERTY(EditAnywhere, Category = "TurnBar", meta = (ClampMin = 0.1, Units = "s"))
	float TurnTime = 2.2f;

	/**
	 * Gebied (lokaal) waarin een lopende NPC een dichte boom laat opengaan: ruimer aan de +X-kant, want daar zwaait hij, en
	 * voorbij de rustpaal (y -520), want NPC's lopen daar ook omheen. 2026-12-01: met y tot -590 en x vanaf -500 zwaaide de
	 * balk bij de Dorppoort door een boer heen. Openen duurt TurnTime (2,2 s); een NPC loopt ~1,5 m/s.
	 */
	UPROPERTY(EditAnywhere, Category = "TurnBar")
	FVector SenseCenter = FVector(100.f, -450.f, 120.f);

	UPROPERTY(EditAnywhere, Category = "TurnBar")
	FVector SenseExtent = FVector(1000.f, 700.f, 250.f);

	bool IsClosed() const { return bClosed; }
	/** Echte stand van de boom nu (graden; 0 = open, ClosedYaw = dicht). */
	float GetBarYaw() const;
	void SetClosed(bool bInClosed);

protected:
	virtual void OnConstruction(const FTransform& Transform) override;
	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;
	virtual void Tick(float DeltaSeconds) override;
	virtual void OnStateLoaded() override;

private:
	UFUNCTION()
	void HandleInteracted(UEWInteractableComponent* InInteractable, AActor* InteractingActor);

	/** Loopt er een NPC in het gebied? Elke 0,25 s, alleen als de speler de boom dicht heeft gezet. */
	void SenseNPCs();
	void ApplyState();

	UPROPERTY(VisibleAnywhere, Category = "TurnBar")
	TObjectPtr<USceneComponent> Pivot;

	UPROPERTY(VisibleAnywhere, Category = "TurnBar")
	TObjectPtr<UStaticMeshComponent> Bar;

	UPROPERTY(VisibleAnywhere, Category = "TurnBar")
	TObjectPtr<UEWInteractableComponent> Interactable;

	/** Keuze van de speler; begint open. */
	UPROPERTY(SaveGame)
	bool bClosed = false;

	/** Er loopt (of liep net) een NPC langs: de boom is dan open, ook al wil de speler hem dicht. */
	bool bLetThrough = false;
	double LastNPCTime = -100.0;
	FTimerHandle SenseTimer;
};
