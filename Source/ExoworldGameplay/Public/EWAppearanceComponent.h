#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "Components/SkinnedMeshComponent.h"
#include "EWAppearanceComponent.generated.h"

class UAnimInstance;
class USkeletalMeshComponent;
struct FStreamableHandle;

/** Een uiterlijk voor een personage: een MetaHuman-blueprint plus de AnimBP die zijn lichaam aan het spelskelet koppelt. */
USTRUCT(BlueprintType)
struct FEWAppearance
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Appearance")
	FName Name;

	/** Blueprint van het uiterlijk (bv. een geassembleerde MetaHuman, BP_<naam>). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Appearance")
	TSoftClassPtr<AActor> ActorClass;

	/** AnimBP op het lichaam: "Retarget Pose From Mesh" vanaf de (onzichtbare) mesh van het personage. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Appearance")
	TSoftClassPtr<UAnimInstance> BodyAnimClass;

	/** Naam van het lichaamscomponent in ActorClass (MetaHumans: Body). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Appearance")
	FName BodyComponentName = TEXT("Body");
};

/**
 * Wisselt het zichtbare uiterlijk van een personage zonder het spelskelet te veranderen.
 * De mesh van het personage (de mannequin met de gameplay-AnimBP) blijft de bron van alle animaties en sockets,
 * maar wordt onzichtbaar; het lichaam van het gekozen uiterlijk hangt eronder en volgt via retargeting.
 * Bruikbaar voor de speler en NPC's. Console: ew.Appearance [index|naam] (zonder argument: volgende).
 *
 * Foutpaden (review 2026-11-06, AP-1): eerst laden en spawnen, pas daarna het oude uiterlijk weghalen; mislukt iets,
 * dan blijft het oude uiterlijk staan of valt het personage terug op de zichtbare mannequin (nooit onzichtbaar).
 * NPC's laden hun standaard-uiterlijk asynchroon (AP-2); tot dan is de mannequin te zien.
 */
UCLASS(ClassGroup = Exoworld, meta = (BlueprintSpawnableComponent))
class EXOWORLDGAMEPLAY_API UEWAppearanceComponent : public UActorComponent
{
	GENERATED_BODY()

public:
	UEWAppearanceComponent();

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Appearance")
	TArray<FEWAppearance> Appearances;

	/** Uiterlijk bij BeginPlay; -1 = de mesh van het personage zelf (mannequin). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Appearance")
	int32 DefaultAppearance = -1;

	/** Zet het uiterlijk (synchroon laden); -1 = mannequin. Geeft false als het uiterlijk niet gezet kon worden. */
	UFUNCTION(BlueprintCallable, Category = "Appearance")
	bool SetAppearance(int32 Index);

	/** Zet het uiterlijk zodra de assets asynchroon geladen zijn (geen hapering); tot dan blijft het huidige staan. */
	UFUNCTION(BlueprintCallable, Category = "Appearance")
	void SetAppearanceAsync(int32 Index);

	UFUNCTION(BlueprintPure, Category = "Appearance")
	int32 GetCurrentAppearance() const { return Current; }

	UFUNCTION(BlueprintPure, Category = "Appearance")
	int32 FindAppearance(FName Name) const;

	/**
	 * Animatiedetail (NPC-LOD, zie AEWCharacter::UpdateNPCDetail): 0 = alles, 1 = 30 Hz, 2 = 15 Hz,
	 * 3 = niet in beeld (4 Hz). De botten blijven bijgewerkt (lagere frequentie), zodat een NPC die in beeld komt geen
	 * verouderde pose toont.
	 */
	void SetAnimDetail(int32 Level);
	int32 GetAnimDetail() const { return AnimDetail; }

	/** Elke frame aanroepen (NPC's): bij detail 1-2 kiest dit per frame animatie-update of interpolatie (ew.NPCAnimInterp). */
	void TickAnimRate(float DeltaSeconds);

	/** Is het zichtbare lichaam (of, zonder uiterlijk, de mannequin) kort geleden gerenderd? */
	bool WasRecentlyRendered(float Tolerance) const;

protected:
	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;

private:
	USkeletalMeshComponent* GetOwnerMesh() const;
	/** Mannequin weer zichtbaar en zoals hij was (tick-optie), het gespawnde uiterlijk weg, Current = -1. */
	void RevertToMannequin();
	void DestroySpawned();
	void CaptureOriginals(USkeletalMeshComponent* Mesh);
	void ApplyAnimDetail();
	void CancelPendingLoad();

	UPROPERTY(Transient)
	TObjectPtr<AActor> SpawnedActor;

	/** Lichaam in SpawnedActor dat de mannequin volgt. */
	UPROPERTY(Transient)
	TObjectPtr<USkeletalMeshComponent> BodyComponent;

	TSharedPtr<FStreamableHandle> PendingLoad;

	int32 Current = -1;
	int32 AnimDetail = 0;
	/** Externe animatie-aansturing: één update per InterpFrames frames (1 = uit), fase en opgetelde tijd. */
	int32 InterpFrames = 1;
	int32 InterpPhase = 0;
	float InterpDelta = 0.f;

	/** Instellingen van de mannequin vóór het eerste uiterlijk (review I6: terugzetten bij -1). */
	bool bCapturedOriginals = false;
	EVisibilityBasedAnimTickOption OriginalTickOption = EVisibilityBasedAnimTickOption::AlwaysTickPose;
	float OriginalTickInterval = 0.f;
};
