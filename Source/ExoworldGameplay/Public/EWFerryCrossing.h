#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "EWFerryCrossing.generated.h"

class UEWInteractableComponent;
class UStaticMeshComponent;
class UMaterialInterface;
class UStaticMesh;

/**
 * HQ01 S4 + S5 (order 002, 2026-12-08): de oversteek met Berend als korte scène.
 * - "Instappen" op de schuit kan zodra `HQ01.Touw` = 1 en `HQ01.Overgestoken` = 0.
 * - Berend roeit (QUESTS: "je kunt Berend laten roeien"; een roeiproef komt later). De schuit vaart OutDistance de
 *   rivier op (+X van deze actor), dan komt de golf: `HQ01.Overgestoken` = 1 en "Vasthouden Touw" staat GripWindow s open.
 *   Gemist = opnieuw vanaf het vastgrijpen (geen verlies van voortgang). Gelukt = `HQ01.TouwVastgehouden` = 1, terug.
 * - Speler en Berend (eerste actor met tag `Berend`) varen mee; de speler kan niet lopen tijdens de vaart.
 * - Roeiproef (v0.9, 2026-12-09, QUESTS "roei een rustig stukje", rustige stand): bij de schuit kies je "Zelf roeien"
 *   (achterin) of "Laten roeien" (bij Berend). Zelf: elke "Roeien" is een slag van StrokeDistance; niet falen; na 12 s
 *   zonder slag biedt Berend aan over te nemen, na 25 s doet hij het. Feit `HQ01.ZelfGeroeid` = 1 als je zelf roeide.
 * - Gesprek (v0.9, QUESTS "eerlijk praten of wegkijken als Berend over het veer begint", SCRIPT S-HQ01-3): halverwege
 *   begint Berend; TalkWindow s lang "Eerlijk praten" (bij Berend) of "Wegkijken" (bij het water). Niets kiezen =
 *   wegkijken. Feit `HQ01.Eerlijk` = 1 (eerlijk) of 2 (weggekeken). De vaart gaat gewoon door.
 * Beeld (v1.0, 2026-12-09, OORDEEL_v09 punt 1): de schuit is simpele vormen maar herkenbaar: houten romp, boorden, boeg en
 *   spiegel, een bank, twee riemen die meeslaan als er geroeid wordt, een rol touw met een lijn naar de boegpaal; bij de golf
 *   rijst een golf naast de schuit op en rolt eronderdoor (opnieuw bij elke nieuwe kans om vast te grijpen).
 * Console: ew.Ferry start [zelf|berend] | row | grip | eerlijk | wegkijken (headless tests; start zonder keuze = Berend roeit).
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

	/** Instappen en Berend laten roeien (bij zijn plek voorin). */
	UPROPERTY(VisibleAnywhere, Category = "Veer")
	TObjectPtr<UEWInteractableComponent> BoardBerend;

	/** Een roeislag (alleen open tijdens de roeiproef). */
	UPROPERTY(VisibleAnywhere, Category = "Veer")
	TObjectPtr<UEWInteractableComponent> Row;

	UPROPERTY(EditAnywhere, Category = "Veer", meta = (Units = "cm"))
	float StrokeDistance = 600.f;

	UPROPERTY(VisibleAnywhere, Category = "Veer")
	TObjectPtr<UEWInteractableComponent> Honest;

	UPROPERTY(VisibleAnywhere, Category = "Veer")
	TObjectPtr<UEWInteractableComponent> LookAway;

	UPROPERTY(EditAnywhere, Category = "Veer", meta = (Units = "s"))
	float TalkWindow = 8.f;

	UPROPERTY(EditAnywhere, Category = "Veer", meta = (Units = "cm"))
	float OutDistance = 6000.f;

	UPROPERTY(EditAnywhere, Category = "Veer", meta = (Units = "cm/s"))
	float Speed = 450.f;

	UPROPERTY(EditAnywhere, Category = "Veer", meta = (Units = "s"))
	float GripWindow = 5.f;

	/** Vaste onderdelen van de schuit (boorden, bank, touw ...), elk met een eigen kleur. */
	UPROPERTY(VisibleAnywhere, Category = "Veer|Beeld")
	TArray<TObjectPtr<UStaticMeshComponent>> Parts;

	UPROPERTY(VisibleAnywhere, Category = "Veer|Beeld")
	TObjectPtr<USceneComponent> OarPivotL;

	UPROPERTY(VisibleAnywhere, Category = "Veer|Beeld")
	TObjectPtr<USceneComponent> OarPivotR;

	/** De golf: los van de schuit in de wereld, alleen zichtbaar tijdens de golf. */
	UPROPERTY(VisibleAnywhere, Category = "Veer|Beeld")
	TObjectPtr<UStaticMeshComponent> WaveMesh;

	UPROPERTY()
	TObjectPtr<UMaterialInterface> ShapeMaterial;

	void StartCrossing(AActor* Player, bool bPlayerRows = false);
	void RowStroke();
	/** Keuze in het gesprek op de schuit (alleen tijdens het gesprek). */
	void ChooseTalk(bool bHonest);
	/** Tijdens het zelf roeien: Berend neemt het over. */
	void HandOver() { if (Phase == EPhase::Out && bPlayerRowing) { TakeOverRowing(); } }
	void TryGrip();
	bool IsBusy() const { return Phase != EPhase::Idle; }

	virtual void Tick(float DeltaSeconds) override;

protected:
	virtual void BeginPlay() override;

private:
	enum class EPhase : uint8 { Idle, Out, Wave, Back };
	UFUNCTION()
	void HandleBoardBerend(UEWInteractableComponent* Interactable, AActor* ByActor);
	UFUNCTION()
	void HandleRow(UEWInteractableComponent* Interactable, AActor* ByActor);
	void TakeOverRowing();
	UFUNCTION()
	void HandleHonest(UEWInteractableComponent* Interactable, AActor* ByActor);
	UFUNCTION()
	void HandleLookAway(UEWInteractableComponent* Interactable, AActor* ByActor);
	void SetTalkOpen(bool bOpen);
	UStaticMeshComponent* AddPart(const TCHAR* Name, UStaticMesh* Mesh, USceneComponent* Parent, const FVector& OffsetCm,
	                              const FVector& SizeM, const FRotator& Rot, const FLinearColor& Color);
	void AnimateVisuals(float DeltaSeconds);
	TArray<FLinearColor> PartColors;
	float OarTime = 0.f;
	float Heave = 0.f;   // golf tilt de schuit op (cm)
	enum class ETalk : uint8 { NotYet, Open, Done };
	ETalk TalkState = ETalk::NotYet;
	float TalkTime = 0.f;
	bool bPlayerRowing = false;
	bool bOffered = false;
	float RowTarget = 0.f;      // tot hier glijdt de schuit na de laatste slag
	float SinceStroke = 0.f;
	int32 Strokes = 0;

	UFUNCTION()
	void HandleBoard(UEWInteractableComponent* Interactable, AActor* ByActor);
	UFUNCTION()
	void HandleGrip(UEWInteractableComponent* Interactable, AActor* ByActor);

	void Say(const TCHAR* Speaker, const TCHAR* Line, float Duration = 4.f, bool bInterrupt = true);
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
