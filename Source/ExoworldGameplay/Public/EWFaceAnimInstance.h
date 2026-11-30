#pragma once

#include "CoreMinimal.h"
#include "Animation/AnimInstance.h"
#include "Animation/AnimInstanceProxy.h"
#include "AnimNodes/AnimNode_CopyPoseFromMesh.h"
#include "EWFaceAnimInstance.generated.h"

/** Proxy: pose van het lichaam kopiëren (zoals ABP_Face) en daarna de stuurwaarden voor RigLogic toevoegen. */
USTRUCT()
struct EXOWORLDGAMEPLAY_API FEWFaceAnimInstanceProxy : public FAnimInstanceProxy
{
	GENERATED_BODY()

	FEWFaceAnimInstanceProxy() = default;
	explicit FEWFaceAnimInstanceProxy(UAnimInstance* InAnimInstance);

	virtual void Initialize(UAnimInstance* InAnimInstance) override;
	virtual void PreUpdate(UAnimInstance* InAnimInstance, float DeltaSeconds) override;
	virtual void UpdateAnimationNode(const FAnimationUpdateContext& InContext) override;
	virtual bool Evaluate(FPoseContext& Output) override;

private:
	FAnimNode_CopyPoseFromMesh CopyPose;
	/** Kopie van UEWFaceAnimInstance::Controls voor de animatiethread. */
	TMap<FName, float> Controls;
};

/**
 * Gezicht van een geoptimaliseerde MetaHuman-build (2026-11-30, mond van Talora). Zulke builds hebben geen morphs van
 * head_lod0; het gezicht beweegt daar via RigLogic, dat in de nabewerking (ABP_Face_PostProcess) staat en
 * animatiecurves zoals CTRL_expressions_jawOpen leest. ABP_Face doet alleen "Copy Pose From Mesh"; deze klasse doet
 * hetzelfde en zet daarna de curves. Alleen gebruiken op een gezicht dat onder het lichaam hangt.
 */
UCLASS(Transient, NotBlueprintable)
class EXOWORLDGAMEPLAY_API UEWFaceAnimInstance : public UAnimInstance
{
	GENERATED_BODY()

public:
	/** Stuurwaarde (0..1) voor RigLogic, bv. CTRL_expressions_jawOpen; 0 haalt hem weg. Alleen op de game thread. */
	void SetControl(FName Name, float Value);

protected:
	virtual FAnimInstanceProxy* CreateAnimInstanceProxy() override;
	virtual void DestroyAnimInstanceProxy(FAnimInstanceProxy* InProxy) override;

private:
	friend struct FEWFaceAnimInstanceProxy;
	TMap<FName, float> Controls;
};
