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

	/**
	 * Dikte van de wenkbrauwhaartjes in cm; 0 = niets veranderen (2026-11-30). Zwarte wenkbrauwen van ~0,011 leken lichtbruin
	 * omdat er te veel huid tussen te zien was. Alleen voor losse haartjes (strands), niet voor kaarten (cards).
	 */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Appearance", meta = (ClampMin = "0.0", ClampMax = "0.1"))
	float EyebrowWidth = 0.f;

	/**
	 * Dikte van het hoofdhaar in cm; 0 = niets veranderen (2026-12-01). Bij Jeremy scheen in de zon van achteren de hoofdhuid
	 * door het haar; 0,03 dekt. Alleen voor losse haartjes (strands), niet voor kaarten (cards).
	 */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Appearance", meta = (ClampMin = "0.0", ClampMax = "0.1"))
	float HairWidth = 0.f;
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

	/** NPC meteen (synchroon) aankleden, zoals de speler. Voor NPC's die bij de start in beeld staan (Berend, HQ01:
	 *  speeltest 2026-12-08: asynchroon stond hij de eerste ~25 s als oranje oefenpop op de stoep). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Appearance")
	bool bLoadImmediately = false;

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
	/** Ver weg (order 002 T10, 2026-12-09): uiterlijk verbergen en geen pose meer rekenen; terug = zoals het was. */
	void SetFarCulled(bool bCulled);
	bool IsFarCulled() const { return bFarCulled; }
	/** Detail opnieuw toepassen (na het wisselen van ew.NPCBodyLOD / ew.NPCAnimInterp). */
	void ReapplyAnimDetail() { ApplyAnimDetail(); }
	int32 GetAnimDetail() const { return AnimDetail; }

	/** Elke frame aanroepen (NPC's): bij detail 1-2 kiest dit per frame animatie-update of interpolatie (ew.NPCAnimInterp). */
	void TickAnimRate(float DeltaSeconds);

	/** Praten (2026-11-27, feedback 2026-11-26 (34) "de mond beweegt niet bij praten"): Seconds lang de kaak in een
	 *  lettergreepritme open/dicht via de morphtarget jaw_open van het MetaHuman-gezicht, of via RigLogic als het gezicht
	 *  die morph niet heeft (geoptimaliseerde builds zoals Talora, 2026-11-30; UEWSubtitleSubsystem roept dit
	 *  aan voor de spreker van een ondertitel). */
	void Talk(float Seconds);

	/** Glimlach 0..1 (0 = neutraal), vloeiend en ook tijdens het praten; de linkermondhoek gaat iets eerder omhoog, wangen
	 *  en ogen doen mee. Alleen bij RigLogic-gezichten (UEWFaceAnimInstance, bv. Talora); anders false. */
	UFUNCTION(BlueprintCallable, Category = "Appearance")
	bool SetSmile(float Amount);

	virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;

	/** Het gespawnde uiterlijk (MetaHuman-actor) en het lichaam daarin; nullptr bij de mannequin. */
	AActor* GetSpawnedActor() const { return SpawnedActor; }
	USkeletalMeshComponent* GetBodyComponent() const { return BodyComponent; }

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

	/**
	 * Andere meshes en haar van het uiterlijk (2026-11-23, roadmap "NPC's goedkoper op de game thread"): gezicht en kleding
	 * tikten elke frame, ook ver weg of uit beeld. Per animatiedetail (ApplyBodyDetail): gezicht in het ritme van het
	 * lichaam zonder gezichtsnabewerking, kleding die via een nabewerking de pose kopieert volgt het lichaam als leader,
	 * haarsimulatie uit vanaf detail 1, haar onzichtbaar en stil bij detail 3 (niet in beeld).
	 */
	struct FEWExtraMesh
	{
		TWeakObjectPtr<USkeletalMeshComponent> Mesh;
		bool bOrigPostProcessOff = false;
		bool bOwnAnim = false;          // eigen AnimInstance (gezicht): extern ritme; anders (kleding) leader = lichaam
		float OrigInterval = 0.f;
		bool bChanged = false;
	};
	TArray<FEWExtraMesh> ExtraMeshes;
	TArray<TWeakObjectPtr<class UGroomComponent>> Grooms;
	bool bGroomsReduced = false;
	bool bGroomsHidden = false;
	// vanaf detail 2 (> ew.NPCLODFar): kleding/gezicht/haar werpen geen schaduw, kleine grooms (wenkbrauwen, wimpers,
	// dons) weg (2026-12-09, T10: NPC's waren ~40% van de draw calls in de stad, alles met schaduw)
	bool bFarSimple = false;
	TArray<TPair<TWeakObjectPtr<class UPrimitiveComponent>, bool>> FarShadowOrig;
	TArray<TWeakObjectPtr<class UPrimitiveComponent>> FarHidden;
	void CollectExtras();
	void ApplyBodyDetail(bool bInterp, float Wanted);

	int32 Current = -1;
	int32 AnimDetail = 0;
	bool bFarCulled = false;
	/** Externe animatie-aansturing: één update per InterpFrames frames (1 = uit), fase en opgetelde tijd. */
	int32 InterpFrames = 1;
	int32 InterpPhase = 0;
	float InterpDelta = 0.f;

	/** Instellingen van de mannequin vóór het eerste uiterlijk (review I6: terugzetten bij -1). */
	bool bCapturedOriginals = false;
	EVisibilityBasedAnimTickOption OriginalTickOption = EVisibilityBasedAnimTickOption::AlwaysTickPose;
	float OriginalTickInterval = 0.f;

	float TalkLeft = 0.f;
	float TalkTime = 0.f;
	TWeakObjectPtr<USkeletalMeshComponent> FaceMesh;

	/** Hoe de mond van FaceMesh beweegt: morphs (Epic-MetaHumans met head_lod0) of RigLogic (geoptimaliseerde builds). */
	enum class EFaceMode : uint8 { None, Morphs, RigLogic };
	EFaceMode FaceMode = EFaceMode::None;
	/** Glimlach: doel, linkerkant (loopt voorop) en rechterkant (volgt de linkerkant). */
	float SmileTarget = 0.f;
	float SmileLeft = 0.f;
	float SmileRight = 0.f;
	/** Zoekt het gezicht van het uiterlijk (en kiest FaceMode); false als het gezicht niet kan bewegen. */
	bool EnsureFace();
	void ApplySmile();
	/** Kiest FaceMode voor een nieuw gezicht; waarschuwt als de mond niet kan bewegen. */
	void SetupFace();
	/** Mondopening 0..1 (0 = dicht) via FaceMode. */
	void ApplyMouth(float Open);
};
