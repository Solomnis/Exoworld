#include "EWFaceAnimInstance.h"

#include "Animation/AnimNodeBase.h"
#include "HAL/IConsoleManager.h"

static TAutoConsoleVariable<bool> CVarEWBlink(TEXT("ew.Knipperen"), true,
	TEXT("Knipperen van RigLogic-gezichten (bv. Talora); 0 = uit."));

namespace EWBlink
{
	static const FName CtrlL(TEXT("CTRL_expressions_eyeBlinkL"));
	static const FName CtrlR(TEXT("CTRL_expressions_eyeBlinkR"));
	// een knipper: snel dicht, heel even dicht, iets langzamer open (s)
	constexpr float Close = 0.08f, Shut = 0.04f, Open = 0.16f;
	// pauze tussen knippers (s), en soms een dubbele knipper
	constexpr float PauseMin = 2.5f, PauseMax = 6.f, DoubleChance = 0.12f, DoublePause = 0.2f;
}

FEWFaceAnimInstanceProxy::FEWFaceAnimInstanceProxy(UAnimInstance* InAnimInstance)
	: FAnimInstanceProxy(InAnimInstance)
{
	CopyPose.bUseAttachedParent = true;
	CopyPose.bCopyCurves = true;
}

void FEWFaceAnimInstanceProxy::Initialize(UAnimInstance* InAnimInstance)
{
	FAnimInstanceProxy::Initialize(InAnimInstance);
	FAnimationInitializeContext Context(this);
	CopyPose.Initialize_AnyThread(Context);
}

void FEWFaceAnimInstanceProxy::PreUpdate(UAnimInstance* InAnimInstance, float DeltaSeconds)
{
	FAnimInstanceProxy::PreUpdate(InAnimInstance, DeltaSeconds);
	// game thread: pose van het lichaam en de stuurwaarden ophalen (een losse node krijgt dit niet vanzelf)
	CopyPose.PreUpdate(InAnimInstance);
	Controls = CastChecked<UEWFaceAnimInstance>(InAnimInstance)->Controls;
}

void FEWFaceAnimInstanceProxy::UpdateAnimationNode(const FAnimationUpdateContext& InContext)
{
	CopyPose.Update_AnyThread(InContext);
}

bool FEWFaceAnimInstanceProxy::Evaluate(FPoseContext& Output)
{
	CopyPose.Evaluate_AnyThread(Output);
	for (const TPair<FName, float>& Control : Controls)
	{
		Output.Curve.Set(Control.Key, Control.Value);
	}
	return true;
}

void UEWFaceAnimInstance::SetControl(FName Name, float Value)
{
	check(IsInGameThread());
	if (Value <= UE_KINDA_SMALL_NUMBER)
	{
		Controls.Remove(Name);
	}
	else
	{
		Controls.Add(Name, FMath::Min(Value, 1.f));
	}
}

void UEWFaceAnimInstance::NativeInitializeAnimation()
{
	Super::NativeInitializeAnimation();
	// willekeurig begin: niet iedereen knippert tegelijk
	BlinkTimer = FMath::FRandRange(0.5f, EWBlink::PauseMax);
	bDoubleBlink = false;
}

void UEWFaceAnimInstance::NativeUpdateAnimation(float DeltaSeconds)
{
	Super::NativeUpdateAnimation(DeltaSeconds);
	float Lid = 0.f;
	if (CVarEWBlink.GetValueOnGameThread())
	{
		BlinkTimer -= DeltaSeconds;
		if (BlinkTimer < 0.f)
		{
			const float T = -BlinkTimer;
			if (T < EWBlink::Close)
			{
				Lid = FMath::SmoothStep(0.f, EWBlink::Close, T);
			}
			else if (T < EWBlink::Close + EWBlink::Shut)
			{
				Lid = 1.f;
			}
			else if (T < EWBlink::Close + EWBlink::Shut + EWBlink::Open)
			{
				Lid = 1.f - FMath::SmoothStep(0.f, EWBlink::Open, T - EWBlink::Close - EWBlink::Shut);
			}
			else
			{
				bDoubleBlink = !bDoubleBlink && FMath::FRand() < EWBlink::DoubleChance;
				BlinkTimer = bDoubleBlink ? EWBlink::DoublePause : FMath::FRandRange(EWBlink::PauseMin, EWBlink::PauseMax);
			}
		}
	}
	SetControl(EWBlink::CtrlL, Lid);
	SetControl(EWBlink::CtrlR, Lid);
}

FAnimInstanceProxy* UEWFaceAnimInstance::CreateAnimInstanceProxy()
{
	return new FEWFaceAnimInstanceProxy(this);
}

void UEWFaceAnimInstance::DestroyAnimInstanceProxy(FAnimInstanceProxy* InProxy)
{
	delete static_cast<FEWFaceAnimInstanceProxy*>(InProxy);
}
