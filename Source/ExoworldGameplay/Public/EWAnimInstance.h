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

	/** Rug voorover buigen tot de hand bij het doel kan (iets van de grond pakken). */
	bool bReachWithBody = false;
	float MaxReachLean = 0.f;

	/** Handpalm plat tegen een oppervlak met deze normaal (componentruimte); nul = hand volgt de onderarm. */
	FVector PalmSurfaceNormal = FVector::ZeroVector;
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
	void AlignPalmToSurface(const FBoneContainer& Bones, FCSPose<FCompactPose>& CSPose, FCompactPoseBoneIndex HandIndex,
		const FTransform& HandAnim, const FQuat& ActorToComponent, const FVector& SurfaceNormal, FTransform& InOutHand) const;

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

	/** Hoe ver de rug maximaal voorover buigt om iets te pakken (graden, totaal over de rug). */
	UPROPERTY(EditAnywhere, Category = "Body Layer|Hand IK", meta = (ClampMin = 0, ClampMax = 90))
	float MaxReachLean = 55.f;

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
	float BreathPhase = 0.f;

	FVector HandIKWorldTarget = FVector::ZeroVector;
	bool bHandIKRight = false;
	bool bHandIKReachWithBody = false;
	float HandIKAlpha = 0.f;

	/** Zoekt een muur vóór het personage en werkt de muur-hand bij. */
	void UpdateWallTouch(const APawn* Pawn, float DeltaSeconds);

	FVector WallTouchTarget = FVector::ZeroVector;
	FVector WallTouchNormal = FVector::ZeroVector;
	bool bWallTouchRight = false;
	float WallTouchAlpha = 0.f;
};
