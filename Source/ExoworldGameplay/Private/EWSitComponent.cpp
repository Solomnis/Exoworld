#include "EWSitComponent.h"

#include "Animation/AnimInstance.h"
#include "Animation/AnimMontage.h"
#include "Animation/AnimSequenceBase.h"
#include "Components/CapsuleComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "EWMontageUtils.h"
#include "EWSeat.h"
#include "Engine/World.h"
#include "GameFramework/Character.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/Controller.h"
#include "TimerManager.h"
#include "UObject/ConstructorHelpers.h"

UEWSitComponent::UEWSitComponent()
{
	PrimaryComponentTick.bCanEverTick = true;
	PrimaryComponentTick.bStartWithTickEnabled = false;

	// gaan zitten / opstaan uit de hurk-overgangen van het Game Animation Sample (bekken 91 <-> 43 cm),
	// zitten uit de FreeAnimationLibrary (bekken op 55 cm, 17 cm achter de voeten; gemeten met
	// Tools/Unreal/measure_interaction_anims.py)
	static ConstructorHelpers::FObjectFinder<UAnimSequenceBase> Crouch(TEXT("/Game/Characters/UEFN_Mannequin/Animations/Crouch/M_Neutral_Transition_Stand_to_Crouch.M_Neutral_Transition_Stand_to_Crouch"));
	static ConstructorHelpers::FObjectFinder<UAnimSequenceBase> Stand(TEXT("/Game/Characters/UEFN_Mannequin/Animations/Crouch/M_Neutral_Transition_Crouch_to_Stand.M_Neutral_Transition_Crouch_to_Stand"));
	static ConstructorHelpers::FObjectFinder<UAnimSequenceBase> Seated(TEXT("/Game/FreeAnimationLibrary/Animations/Update_2/Chair/AS_Sit_01.AS_Sit_01"));
	SitDownAnimation = Crouch.Object;
	StandUpAnimation = Stand.Object;
	SeatedAnimation = Seated.Object;
}

bool UEWSitComponent::SitOn(const FTransform& SeatPoint, AActor* SeatActor)
{
	ACharacter* Character = Cast<ACharacter>(GetOwner());
	if (Phase != EPhase::Idle || !Character || !SitDownAnimation || !SeatedAnimation)
	{
		return false;
	}

	// een vorige stoel die nog genegeerd werd, weer laten botsen
	if (bWaitingToClearSeat && Seat.IsValid())
	{
		Character->GetCapsuleComponent()->IgnoreActorWhenMoving(Seat.Get(), false);
		OnLeftSeat.Broadcast(Seat.Get());
	}
	bWaitingToClearSeat = false;

	Seat = SeatActor;
	if (SeatActor)
	{
		Character->GetCapsuleComponent()->IgnoreActorWhenMoving(SeatActor, true);
	}
	Character->GetCharacterMovement()->StopMovementImmediately();
	SetMoveInputIgnored(true);

	const FVector Forward = SeatPoint.GetRotation().GetForwardVector().GetSafeNormal2D();
	SeatedRotation = FRotator(0.f, Forward.Rotation().Yaw, 0.f).Quaternion();
	SeatedLocation = SeatPoint.GetLocation() + Forward * PelvisBehindRoot;

	// eerst vóór de stoel gaan staan en omdraaien
	Phase = EPhase::Turning;
	MoveFrom = Character->GetActorLocation();
	MoveTo = SeatPoint.GetLocation() + Forward * ApproachDistance;
	TurnFrom = Character->GetActorQuat();
	MoveDuration = TurnDuration;
	MoveElapsed = 0.f;
	SetComponentTickEnabled(true);
	return true;
}

void UEWSitComponent::BeginSitDown()
{
	const ACharacter* Character = CastChecked<ACharacter>(GetOwner());
	Phase = EPhase::SittingDown;

	// zakken tot zithoogte en dan de zit-loop (lang genoeg herhaald; opstaan onderbreekt hem)
	const FEWMontagePart Parts[] = {
		{ SitDownAnimation, 0.f, SitDownEnd },
		{ SeatedAnimation, 0.f, 0.f, 1000 },
	};
	if (UAnimInstance* Anim = Character->GetMesh() ? Character->GetMesh()->GetAnimInstance() : nullptr)
	{
		Anim->Montage_Play(EWMontage::Build(Parts, BlendTime, BlendTime));
	}

	// tijdens het zakken achteruit naar de zitplek schuiven
	MoveFrom = Character->GetActorLocation();
	MoveTo = SeatedLocation;
	TurnFrom = SeatedRotation;
	MoveDuration = SitDownEnd;
	MoveElapsed = 0.f;
	GetWorld()->GetTimerManager().SetTimer(PhaseTimer, FTimerDelegate::CreateWeakLambda(this, [this]()
	{
		Phase = EPhase::Seated;
		if (CustomSeated)
		{
			ApplySeatedLoop();
		}
	}), FMath::Max(SitDownEnd, KINDA_SMALL_NUMBER), false);
}

void UEWSitComponent::SetSeatedLoop(UAnimSequenceBase* Animation, float ForwardShift, float UpShift)
{
	CustomSeated = Animation;
	CustomShift = Animation ? ForwardShift : 0.f;
	CustomUp = Animation ? UpShift : 0.f;
	if (Phase == EPhase::Seated)
	{
		ApplySeatedLoop();
	}
}

void UEWSitComponent::ApplySeatedLoop()
{
	const ACharacter* Character = Cast<ACharacter>(GetOwner());
	UAnimSequenceBase* Loop = CustomSeated ? CustomSeated.Get() : SeatedAnimation.Get();
	if (!Character || !Loop)
	{
		return;
	}
	const FEWMontagePart Parts[] = { { Loop, 0.f, 0.f, 1000 } };
	if (UAnimInstance* Anim = Character->GetMesh() ? Character->GetMesh()->GetAnimInstance() : nullptr)
	{
		Anim->Montage_Play(EWMontage::Build(Parts, 0.5f, BlendTime));
	}
	// naar voren schuiven terwijl de animaties in elkaar overvloeien: het bekken blijft op de zitplek
	MoveFrom = Character->GetActorLocation();
	MoveTo = SeatedLocation + SeatedRotation.GetForwardVector() * CustomShift;
	TurnFrom = SeatedRotation;
	MoveDuration = 0.5f;
	MoveElapsed = 0.f;
	AppliedShift = CustomShift;
	SetMeshRaise(CustomUp);
	SetComponentTickEnabled(true);
}

void UEWSitComponent::SetMeshRaise(float Up)
{
	const ACharacter* Character = Cast<ACharacter>(GetOwner());
	USkeletalMeshComponent* Mesh = Character ? Character->GetMesh() : nullptr;
	if (!Mesh)
	{
		return;
	}
	if (!bMeshRaised && Up != 0.f)
	{
		MeshBaseLocation = Mesh->GetRelativeLocation();
		bMeshRaised = true;
	}
	if (bMeshRaised)
	{
		Mesh->SetRelativeLocation(MeshBaseLocation + FVector(0.f, 0.f, Up));
		bMeshRaised = Up != 0.f;
	}
}

void UEWSitComponent::StandUp()
{
	const ACharacter* Character = Cast<ACharacter>(GetOwner());
	if (!CanStandUp() || !Character)
	{
		return;
	}
	GetWorld()->GetTimerManager().ClearTimer(PhaseTimer);
	Phase = EPhase::StandingUp;

	const FEWMontagePart Parts[] = { { StandUpAnimation, StandUpStart, StandUpEnd } };
	float Length = 0.f;
	UAnimInstance* Anim = Character->GetMesh() ? Character->GetMesh()->GetAnimInstance() : nullptr;
	if (UAnimMontage* Montage = Anim && StandUpAnimation ? EWMontage::Build(Parts, BlendTime, BlendTime) : nullptr)
	{
		Length = Montage->GetPlayLength();
		Anim->Montage_Play(Montage);
	}
	else if (Anim)
	{
		Anim->Montage_Stop(BlendTime);
	}

	// een kleine stap naar voren terwijl het lichaam omhoog komt (vanaf de gewone zitplek, ook na een eigen zit-loop)
	MoveFrom = Character->GetActorLocation() - SeatedRotation.GetForwardVector() * AppliedShift;
	AppliedShift = 0.f;
	CustomSeated = nullptr;
	CustomShift = 0.f;
	CustomUp = 0.f;
	SetMeshRaise(0.f);
	MoveTo = MoveFrom + SeatedRotation.GetForwardVector() * StandUpStep;
	TurnFrom = SeatedRotation;
	MoveDuration = 0.6f * Length;
	MoveElapsed = 0.f;
	GetWorld()->GetTimerManager().SetTimer(PhaseTimer, FTimerDelegate::CreateUObject(this, &UEWSitComponent::FinishStandUp),
		FMath::Max(Length - BlendTime, KINDA_SMALL_NUMBER), false);
}

void UEWSitComponent::FinishStandUp()
{
	Phase = EPhase::Idle;
	MoveDuration = 0.f;
	SetMoveInputIgnored(false);
	// opstaan uit een bed (2026-11-26): de opstaan-stap vanaf de ligplek eindigde nog in de bedstee (weduwe "staat stil
	// tijdens het lopen" bij het bed) -> naar de aanloopplek aan de open kant
	if (const AEWSeat* Bed = Cast<AEWSeat>(Seat.Get()))
	{
		bool bBed = false;
		for (const FName& T : Bed->Tags)
		{
			bBed |= T.ToString().StartsWith(TEXT("Bed_"));
		}
		if (bBed)
		{
			AActor* Owner = GetOwner();
			const FVector P = Bed->GetApproachPoint(Owner->GetActorLocation());
			Owner->TeleportTo(FVector(P.X, P.Y, Owner->GetActorLocation().Z), Owner->GetActorRotation(), false, true);
		}
	}
	bWaitingToClearSeat = Seat.IsValid();
	if (!bWaitingToClearSeat)
	{
		OnLeftSeat.Broadcast(nullptr);
		SetComponentTickEnabled(false);
	}
}

void UEWSitComponent::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
	Super::TickComponent(DeltaTime, TickType, ThisTickFunction);

	if (MoveDuration > 0.f && MoveElapsed < MoveDuration)
	{
		MoveElapsed += DeltaTime;
		const float Alpha = FMath::SmoothStep(0.f, 1.f, FMath::Clamp(MoveElapsed / MoveDuration, 0.f, 1.f));
		PlaceActor(FMath::Lerp(MoveFrom, MoveTo, Alpha), FQuat::Slerp(TurnFrom, SeatedRotation, Alpha));
		if (Phase == EPhase::Turning && MoveElapsed >= MoveDuration)
		{
			BeginSitDown();
		}
	}

	// na het opstaan: de stoel weer laten botsen zodra de capsule er niet meer in staat
	if (bWaitingToClearSeat && Phase == EPhase::Idle)
	{
		const ACharacter* Character = CastChecked<ACharacter>(GetOwner());
		AActor* SeatActor = Seat.Get();
		const float Radius = Character->GetCapsuleComponent()->GetScaledCapsuleRadius();
		const FBox Box = SeatActor ? SeatActor->GetComponentsBoundingBox().ExpandBy(FVector(Radius, Radius, 0.f)) : FBox(ForceInit);
		if (!SeatActor || !Box.IsInsideXY(Character->GetActorLocation()))
		{
			if (SeatActor)
			{
				Character->GetCapsuleComponent()->IgnoreActorWhenMoving(Seat.Get(), false);
			}
			Seat.Reset();
			bWaitingToClearSeat = false;
			// pas nu is de stoel echt vrij (ook voor de voet-IK, anders staat een voet nog op de rand)
			OnLeftSeat.Broadcast(SeatActor);
			SetComponentTickEnabled(false);
		}
	}
}

void UEWSitComponent::SetMoveInputIgnored(bool bIgnored) const
{
	if (const APawn* Pawn = Cast<APawn>(GetOwner()))
	{
		if (AController* Controller = Pawn->GetController())
		{
			Controller->SetIgnoreMoveInput(bIgnored);
		}
	}
}

void UEWSitComponent::PlaceActor(const FVector& Location, const FQuat& Rotation) const
{
	AActor* Owner = GetOwner();
	Owner->SetActorLocationAndRotation(FVector(Location.X, Location.Y, Owner->GetActorLocation().Z), Rotation);
}
