#pragma once

#include "CoreMinimal.h"
#include "EWSaveable.h"
#include "GameFramework/Actor.h"
#include "EWDoor.generated.h"

class UBoxComponent;
class UEWInteractableComponent;
class UStaticMesh;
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

	/**
	 * Bouwset-deur (2026-11-27, gebruiker: "alle deuren normaal dicht tenzij iemand naar binnen wil"): een echt
	 * deurblad (SM_Kit_Deur_*_Blad) i.p.v. de kubus. De actor-oorsprong is dan het midden onderaan de opening (zoals het
	 * bouwsetonderdeel), +X = naar buiten; het scharnier zit op Y = HingeY (cm, met teken), het blad loopt naar -HingeY.
	 */
	UPROPERTY(EditAnywhere, Category = "Door")
	TObjectPtr<UStaticMesh> PanelMesh;

	UPROPERTY(EditAnywhere, Category = "Door")
	FVector PanelScale = FVector::OneVector;

	UPROPERTY(EditAnywhere, Category = "Door", meta = (Units = "cm"))
	float HingeY = 0.f;

	/** Alleen naar binnen (-X) opendraaien (huisdeuren: het kozijn heeft een aanslag aan de buitenkant). */
	UPROPERTY(EditAnywhere, Category = "Door")
	bool bInwardOnly = false;

	/** NPC's die bij de deur komen doen hem open; dicht als er niemand meer staat. De speler opent met de interactie. */
	UPROPERTY(EditAnywhere, Category = "Door")
	bool bAutoOpenForNPCs = false;

	/**
	 * Hoe ver voor en achter de deur NPC's hem openen (cm, alleen PanelMesh-deuren). Een grote deur die naar binnen draait
	 * moet al open zijn voordat iemand in zijn draairuimte loopt (kerkdeur, 2026-12-01). 170 = zoals altijd.
	 */
	UPROPERTY(EditAnywhere, Category = "Door", meta = (Units = "cm"))
	float TriggerDepth = 170.f;

	/** Extra breedte van dat gebied aan elke kant van de deur (cm). 40 = zoals altijd. */
	UPROPERTY(EditAnywhere, Category = "Door", meta = (Units = "cm"))
	float TriggerExtraWidth = 40.f;

	/** Staat er iemand in de weg: wachten en daarna verder draaien. Uit = blijven staan waar hij is (zoals altijd). */
	UPROPERTY(EditAnywhere, Category = "Door")
	bool bRetryWhenBlocked = false;

	/** Tekst voor ew.DeurInfo: stand, of NPC's hem openen, hoeveel er bij staan en of een NPC hem open deed. */
	FString GetDebugText() const;

	/** Zet de deur open of dicht (van Who af; Who == nullptr: naar binnen). */
	void SetOpen(bool bOpen, const AActor* Who = nullptr);

	/** Alleen voor ew.DeurKlem: zet het blad half open (90 graden), zet Pawn op At en draai het blad verder open. */
	void TestTrap(APawn* Pawn, const FVector& At);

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

	UPROPERTY(VisibleAnywhere, Category = "Door")
	TObjectPtr<UBoxComponent> AutoTrigger;

	UFUNCTION()
	void HandleTriggerBegin(UPrimitiveComponent* Comp, AActor* Other, UPrimitiveComponent* OtherComp, int32 BodyIndex, bool bFromSweep, const FHitResult& Sweep);

	UFUNCTION()
	void HandleTriggerEnd(UPrimitiveComponent* Comp, AActor* Other, UPrimitiveComponent* OtherComp, int32 BodyIndex);

	/** Aantal NPC's in de trigger; >0 houdt de deur open. */
	int32 NPCsNear = 0;
	/** Een NPC deed hem open, dus hij sluit vanzelf. Wordt opgeslagen: anders bleef zo'n deur na laden open (2026-12-01). */
	UPROPERTY(SaveGame)
	bool bOpenedByNPC = false;
	float CloseDelay = 0.f;

	/** Hoe lang het blad al op een lichaam wacht (alleen met bRetryWhenBlocked). */
	float BlockedTime = 0.f;

	/** NPC's die klem stonden: zij en het blad gaan door elkaar tot ze het deurgebied uit zijn (nooit de speler). */
	TArray<TWeakObjectPtr<APawn>> PassThrough;

	/** Doelstand van het scharnier; 0 = dicht. Wordt opgeslagen. */
	UPROPERTY(SaveGame)
	float TargetYaw = 0.f;
};
