#pragma once

#include "CoreMinimal.h"
#include "Animation/AnimInstance.h"
#include "Animation/AnimInstanceProxy.h"
#include "BonePose.h"
#include "EWAnimInstance.generated.h"

/** Wat de animatiethread nodig heeft; elke update door de gamethread gevuld. */
USTRUCT()
struct FEWBodyLayerState
{
	GENERATED_BODY()

	/** Kijkrichting t.o.v. het lichaam (graden, al begrensd en afgevlakt). */
	float LookYaw = 0.f;
	float LookPitch = 0.f;

	/** Ademhaling: hoek (graden) van de borst op dit moment. */
	float BreathPitch = 0.f;

	/** Vooroverbuigen door vermoeidheid (graden, totaal over de rug). */
	float FatigueLean = 0.f;

	FQuat ActorRotation = FQuat::Identity;
	FQuat ComponentRotation = FQuat::Identity;

	/** Hand-IK: doel in componentruimte, welke hand en hoe sterk (0..1). */
	FVector HandTargetComponent = FVector::ZeroVector;
	bool bHandIKRight = false;
	float HandIKAlpha = 0.f;
	/** Bij contact met een muur volledig IK, ook als de animatie-hand ver weg hangt. */
	bool bHandIKFullReach = false;

	/** Schouder-botsing: romp kort wegdraaien (graden, + = naar rechts) en achterover (graden). */
	float BumpYaw = 0.f;
	float BumpLean = 0.f;

	/** Rug voorover buigen tot de hand bij het doel kan (iets van de grond pakken). */
	bool bReachWithBody = false;
	float MaxReachLean = 0.f;

	/** Tweede hand (duwen met twee handen): doel in componentruimte en sterkte. */
	FVector SecondHandTargetComponent = FVector::ZeroVector;
	float SecondHandAlpha = 0.f;

	/** Handpalm plat tegen een oppervlak met deze normaal (componentruimte); nul = hand volgt de onderarm. */
	FVector PalmSurfaceNormal = FVector::ZeroVector;

	/** Zwemmen: de benen komen uit deze animatie (op SwimTime), na de hele graph; anders trekt de GASP-graph ze
	 *  stijf naar beneden (voet-IK/warping na de slot). Null = niet zwemmen. */
	const class UAnimSequenceBase* SwimLegAnimation = nullptr;
	float SwimTime = 0.f;
	float SwimLegAlpha = 0.f;

	/** Iets rechtop vasthouden (fakkel): de pols draait zo dat pink -> wijsvinger omhoog wijst (duim boven). */
	bool bHandHoldUpright = false;

	/** Vingers om iets heen (0 = zoals de animatie, 1 = volle greep); [0] = links, [1] = rechts. */
	float GripCurl[2] = { 0.f, 0.f };
};

/**
 * Proxy die na de gewone AnimGraph een lichaamslaag toepast: kijk-IK over rug, nek en hoofd,
 * ademhaling en vooroverhangen door vermoeidheid.
 */
USTRUCT()
struct EXOWORLDGAMEPLAY_API FEWAnimInstanceProxy : public FAnimInstanceProxy
{
	GENERATED_BODY()

	FEWAnimInstanceProxy() = default;
	explicit FEWAnimInstanceProxy(UAnimInstance* InAnimInstance) : FAnimInstanceProxy(InAnimInstance) {}

	virtual void PreUpdate(UAnimInstance* InAnimInstance, float DeltaSeconds) override;
	virtual bool Evaluate_WithRoot(FPoseContext& Output, FAnimNode_Base* InRootNode) override;

private:
	void ApplyBodyLayer(FPoseContext& Output) const;
	/** Hoeveel graden de rug voorover moet zodat de schouder binnen armlengte van het handdoel komt. */
	float ComputeReachLean(const FBoneContainer& Bones, FCSPose<FCompactPose>& CSPose, const FQuat& ActorToComponent) const;
	void ApplyHandIK(FPoseContext& Output) const;
	void ApplySwimLegs(FPoseContext& Output) const;
	/** Vingers krommen naar de handpalm (grip om een steel/kroes), per kootje rond de as loodrecht op kootje en palm. */
	void ApplyGrip(FPoseContext& Output, bool bRight, float Curl) const;
public:
	/** Richting van de handpalm uit de vingerrichting (pols -> middelvinger) en pink -> wijsvinger; anatomisch vast. */
	static FVector PalmDirection(const FVector& Finger, const FVector& Across, bool bRight);
private:
	void ApplyHandIKFor(FPoseContext& Output, bool bRight, const FVector& TargetComponent, float IKAlpha, const FVector& PalmNormal) const;
	void AlignPalmToSurface(const FBoneContainer& Bones, FCSPose<FCompactPose>& CSPose, FCompactPoseBoneIndex HandIndex,
		const FTransform& HandAnim, const FQuat& ActorToComponent, const FVector& SurfaceNormal, bool bRight, FTransform& InOutHand) const;

	FEWBodyLayerState State;
};

/**
 * Ouderklasse voor de AnimBP van de speler (SandboxCharacter_CMC_ABP wordt hierop herouderd).
 * De graph blijft ongewijzigd; deze klasse voegt de lichaamslaag in C++ toe.
 */
UCLASS(Transient, Blueprintable)
class EXOWORLDGAMEPLAY_API UEWAnimInstance : public UAnimInstance
{
	GENERATED_BODY()

public:
	// --- Kijk-IK ---

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Body Layer|Look")
	bool bEnableLook = true;

	/** Verder dan dit (links/rechts) draait alleen het hoofd niet mee. */
	UPROPERTY(EditAnywhere, Category = "Body Layer|Look", meta = (ClampMin = 0, ClampMax = 90))
	float LookYawLimit = 70.f;

	UPROPERTY(EditAnywhere, Category = "Body Layer|Look", meta = (ClampMin = 0, ClampMax = 80))
	float LookPitchLimit = 35.f;

	/** Kijkt de camera verder dan dit achter het personage, dan kijkt het weer recht vooruit. */
	UPROPERTY(EditAnywhere, Category = "Body Layer|Look", meta = (ClampMin = 0, ClampMax = 180))
	float LookAwayAngle = 120.f;

	UPROPERTY(EditAnywhere, Category = "Body Layer|Look", meta = (ClampMin = 0))
	float LookInterpSpeed = 5.f;

	// --- Ademhaling en vermoeidheid ---

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Body Layer|Breathing")
	bool bEnableBreathing = true;

	/** Ademhalingen per minuut in rust en bij uitputting. */
	UPROPERTY(EditAnywhere, Category = "Body Layer|Breathing", meta = (ClampMin = 1))
	float RestBreathsPerMinute = 14.f;

	UPROPERTY(EditAnywhere, Category = "Body Layer|Breathing", meta = (ClampMin = 1))
	float ExhaustedBreathsPerMinute = 45.f;

	/** Uitslag van de borst (graden) in rust en bij uitputting. */
	UPROPERTY(EditAnywhere, Category = "Body Layer|Breathing", meta = (ClampMin = 0))
	float RestBreathAngle = 0.8f;

	UPROPERTY(EditAnywhere, Category = "Body Layer|Breathing", meta = (ClampMin = 0))
	float ExhaustedBreathAngle = 3.f;

	/** Totale voorover-buiging van de rug bij volledige uitputting (graden). */
	UPROPERTY(EditAnywhere, Category = "Body Layer|Breathing", meta = (ClampMin = 0))
	float ExhaustedLean = 10.f;

	/** Hoe snel vermoeidheid in de houding komt en weer verdwijnt (per seconde). */
	UPROPERTY(EditAnywhere, Category = "Body Layer|Breathing", meta = (ClampMin = 0))
	float FatigueInterpSpeed = 1.f;

	// --- Hand-IK (interacties) ---

	/**
	 * Trekt een hand naar een punt in de wereld; Alpha 0 = animatie, 1 = hand op het doel. Elke frame zetten.
	 * bReachWithBody: de hand gaat helemaal naar het doel en de rug buigt mee als de arm te kort is.
	 */
	UFUNCTION(BlueprintCallable, Category = "Body Layer|Hand IK")
	void SetHandIK(bool bRightHand, FVector WorldTarget, float Alpha, bool bReachWithBody = false);

	/**
	 * Iets vasthouden (fakkel, 2026-11-25): zoals SetHandIK, maar de hand gaat helemaal naar het doel (geen afzwakking
	 * als het doel ver van de animatiehand ligt; die is voor knoppen en klinken) en de rug buigt niet mee.
	 */
	/** Greep van een hand (0 = open zoals de animatie, 1 = vuist); wordt zacht ingeblend. Fakkel, kroes, hamer, ... */
	void SetHandGrip(bool bRightHand, float Curl) { HandGripTarget[bRightHand ? 1 : 0] = FMath::Clamp(Curl, 0.f, 1.f); }

	void SetHandHoldIK(bool bRightHand, FVector WorldTarget, float Alpha) { SetHandIK(bRightHand, WorldTarget, Alpha, false); bHandIKHold = Alpha > 0.f; }

	/** Hoe ver de rug maximaal voorover buigt om iets te pakken (graden, totaal over de rug). */
	UPROPERTY(EditAnywhere, Category = "Body Layer|Hand IK", meta = (ClampMin = 0, ClampMax = 90))
	float MaxReachLean = 70.f;

	UFUNCTION(BlueprintCallable, Category = "Body Layer|Hand IK")
	void ClearHandIK() { HandIKAlpha = 0.f; }

	// --- Contact met de omgeving ---

	/** Hand tegen een muur/deurpost zetten als je er langzaam op afloopt. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Body Layer|Wall Touch")
	bool bEnableWallTouch = true;

	/** Hoe ver vóór het lichaam (vanaf de rand van de capsule) een muur wordt opgemerkt. */
	UPROPERTY(EditAnywhere, Category = "Body Layer|Wall Touch", meta = (ClampMin = 0, Units = "cm"))
	float WallTouchReach = 45.f;

	/** Boven deze snelheid geen hand tegen de muur (rennend zet je je niet af met je hand). */
	UPROPERTY(EditAnywhere, Category = "Body Layer|Wall Touch", meta = (ClampMin = 0, Units = "cm/s"))
	float WallTouchMaxSpeed = 380.f;

	UPROPERTY(EditAnywhere, Category = "Body Layer|Wall Touch", meta = (ClampMin = 0))
	float WallTouchInterpSpeed = 6.f;

	// --- Duwen ---

	/** Twee handen tegen een los, verschuifbaar voorwerp (kist, ton) als je ertegenaan loopt. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Body Layer|Push")
	bool bEnablePushing = true;

	/** Hoe ver voor de capsule een duwbaar voorwerp wordt opgemerkt. */
	UPROPERTY(EditAnywhere, Category = "Body Layer|Push", meta = (ClampMin = 0, Units = "cm"))
	float PushReach = 25.f;

	/** Halve afstand tussen de handen. */
	UPROPERTY(EditAnywhere, Category = "Body Layer|Push", meta = (ClampMin = 0, Units = "cm"))
	float PushHandSpacing = 20.f;

	UPROPERTY(EditAnywhere, Category = "Body Layer|Push", meta = (ClampMin = 0))
	float PushInterpSpeed = 6.f;

	// --- Schouder-botsing ---

	/** Romp kort wegdraaien als een schouder al lopend tegen een muur, deurpost of persoon stoot. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Body Layer|Shoulder Bump")
	bool bEnableShoulderBump = true;

	/** Pas boven deze snelheid (lopend schuif je er gewoon langs). */
	UPROPERTY(EditAnywhere, Category = "Body Layer|Shoulder Bump", meta = (ClampMin = 0, Units = "cm/s"))
	float BumpMinSpeed = 150.f;

	/** Hoe ver buiten de capsule een schouder iets raakt. */
	UPROPERTY(EditAnywhere, Category = "Body Layer|Shoulder Bump", meta = (ClampMin = 0, Units = "cm"))
	float BumpReach = 12.f;

	/** Wegdraaien en achterover bij volle snelheid (sprint). */
	UPROPERTY(EditAnywhere, Category = "Body Layer|Shoulder Bump", meta = (ClampMin = 0))
	float BumpMaxYaw = 22.f;

	UPROPERTY(EditAnywhere, Category = "Body Layer|Shoulder Bump", meta = (ClampMin = 0))
	float BumpMaxLean = 6.f;

	/** Hoe snel de botsing wegebt (per seconde). */
	UPROPERTY(EditAnywhere, Category = "Body Layer|Shoulder Bump", meta = (ClampMin = 0))
	float BumpRecovery = 4.f;

	/** 0 = uitgerust, 1 = uitgeput (afgeleid van het uithoudingsvermogen). */
	UPROPERTY(VisibleInstanceOnly, BlueprintReadOnly, Category = "Body Layer")
	float Fatigue = 0.f;

protected:
	virtual FAnimInstanceProxy* CreateAnimInstanceProxy() override;
	virtual void DestroyAnimInstanceProxy(FAnimInstanceProxy* InProxy) override;
	virtual void NativeUpdateAnimation(float DeltaSeconds) override;

private:
	friend struct FEWAnimInstanceProxy;

	FEWBodyLayerState BodyLayer;

	/** Zwemmen: klok, inblend en de laatst gebruikte zwemanimatie (voor het uitvloeien). */
	float SwimClock = 0.f;
	float SwimLegAlpha = 0.f;
	UPROPERTY(Transient)
	TObjectPtr<const UAnimSequenceBase> LastSwimAnim;
	float BreathPhase = 0.f;

	FVector HandIKWorldTarget = FVector::ZeroVector;
	bool bHandIKRight = false;
	bool bHandIKReachWithBody = false;
	bool bHandIKHold = false;
	float HandGripTarget[2] = { 0.f, 0.f };
	float HandGrip[2] = { 0.f, 0.f };
	float HandIKAlpha = 0.f;

	/** Zoekt een duwbaar voorwerp voor het personage (twee handen erop). */
	void UpdatePushing(const APawn* Pawn, float DeltaSeconds);
	float PushAlpha = 0.f;
	FVector PushPoint = FVector::ZeroVector;
	FVector PushNormal = FVector::ForwardVector;
	float LastPalmLogTime = 0.f;

	/** Zoekt naast de schouders naar iets waar je tegenaan stoot en laat de romp wegdraaien. */
	void UpdateShoulderBump(const APawn* Pawn, float DeltaSeconds);

	/** Botsing per kant (0 = links, 1 = rechts): nu contact, en de impuls die wegebt. */
	bool bShoulderContact[2] = { false, false };
	float BumpYawTarget = 0.f;
	float BumpLeanTarget = 0.f;

	/** Zoekt een muur vóór het personage en werkt de muur-hand bij. */
	void UpdateWallTouch(const APawn* Pawn, float DeltaSeconds);

	FVector WallTouchTarget = FVector::ZeroVector;
	FVector WallTouchNormal = FVector::ZeroVector;
	bool bWallTouchRight = false;
	float WallTouchAlpha = 0.f;
};
