#include "EWLadderComponent.h"

#include "Animation/AnimInstance.h"
#include "Animation/AnimMontage.h"
#include "Animation/AnimSequenceBase.h"
#include "Components/CapsuleComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "EWClimbComponent.h"
#include "EWLadder.h"
#include "EWMontageUtils.h"
#include "ExoworldCore.h"
#include "HAL/IConsoleManager.h"
#include "Engine/World.h"
#include "GameFramework/Character.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "UObject/ConstructorHelpers.h"

UEWLadderComponent::UEWLadderComponent()
{
	PrimaryComponentTick.bCanEverTick = true;
	PrimaryComponentTick.bStartWithTickEnabled = false;

	static ConstructorHelpers::FObjectFinder<UAnimSequenceBase> Up(TEXT("/Game/FreeAnimationLibrary/Animations/Ladder/anim_Ladder_Up.anim_Ladder_Up"));
	ClimbAnimation = Up.Object;
}

void UEWLadderComponent::BeginPlay()
{
	Super::BeginPlay();
	// vóór de mesh rekenen: positie in de animatie, actor- en mesh-hoogte moeten in hetzelfde frame kloppen.
	// Anders toont de mesh bij het begin van een nieuwe klimcyclus één frame de oude houding op de nieuwe hoogte
	// (83 cm te hoog of te laag).
	if (const ACharacter* Character = Cast<ACharacter>(GetOwner()); Character && Character->GetMesh())
	{
		Character->GetMesh()->PrimaryComponentTick.AddPrerequisite(this, PrimaryComponentTick);
	}
}

bool UEWLadderComponent::Mount(AEWLadder* Ladder)
{
	ACharacter* Character = Cast<ACharacter>(GetOwner());
	UAnimInstance* Anim = Character && Character->GetMesh() ? Character->GetMesh()->GetAnimInstance() : nullptr;
	if (State != EState::None || !Ladder || !Anim || !ClimbAnimation)
	{
		return false;
	}
	if (const UEWClimbComponent* Climb = Character->FindComponentByClass<UEWClimbComponent>(); Climb && Climb->IsClimbing())
	{
		return false;
	}

	ActiveLadder = Ladder;
	Ladder->SetInUse(true);
	UCharacterMovementComponent* Movement = Character->GetCharacterMovement();
	Movement->StopMovementImmediately();
	Movement->SetMovementMode(MOVE_Flying);

	// voor de ladder, gezicht naar de sporten, voeten op de hoogte van de voet van de ladder
	const FVector Forward = Ladder->GetActorForwardVector().GetSafeNormal2D();
	BaseActorZ = Ladder->GetActorLocation().Z + Character->GetCapsuleComponent()->GetScaledCapsuleHalfHeight();
	DefaultMeshZ = Character->GetMesh()->GetRelativeLocation().Z;
	MoveFrom = Character->GetActorLocation();
	const FVector Spot = Ladder->GetActorLocation() + Forward * DistanceToLadder;
	MoveTo = FVector(Spot.X, Spot.Y, BaseActorZ);
	TurnFrom = Character->GetActorQuat();
	TurnTo = FRotator(0.f, (-Forward).Rotation().Yaw, 0.f).Quaternion();
	MoveElapsed = 0.f;
	MoveDuration = MountDuration;
	Progress = 0.f;
	LastDirection = 0.f;
	bHandedOff = false;
	State = EState::Mounting;

	// de positie in de animatie zet de component zelf; de montage staat dus stil
	const FEWMontagePart Parts[] = { { ClimbAnimation, 0.f, CycleLength } };
	Montage = EWMontage::Build(Parts, BlendTime, BlendTime);
	Anim->Montage_Play(Montage);
	Anim->Montage_Pause(Montage);
	Anim->Montage_SetPosition(Montage, 0.f);

	SetComponentTickEnabled(true);
	return true;
}

void UEWLadderComponent::HandleMoveInput(float Right, float Forward, bool bFast)
{
	InputForward = Forward;
	bInputFast = bFast;
	LastInputTime = GetWorld()->GetTimeSeconds();
}

void UEWLadderComponent::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
	Super::TickComponent(DeltaTime, TickType, ThisTickFunction);

	ACharacter* Character = Cast<ACharacter>(GetOwner());
	const AEWLadder* Ladder = ActiveLadder.Get();
	if (!Character || (!Ladder && State != EState::Leaving))
	{
		FinishLeaving();
		return;
	}

	if (State == EState::Mounting || State == EState::Leaving)
	{
		MoveElapsed += DeltaTime;
		const float Alpha = MoveDuration > 0.f ? FMath::SmoothStep(0.f, 1.f, FMath::Clamp(MoveElapsed / MoveDuration, 0.f, 1.f)) : 1.f;
		if (!bHandedOff)
		{
			Character->SetActorLocationAndRotation(FMath::Lerp(MoveFrom, MoveTo, Alpha), FQuat::Slerp(TurnFrom, TurnTo, Alpha));
		}
		if (State == EState::Leaving)
		{
			// de mesh zakte binnen de klimcyclus terug; zacht weer op zijn normale plek
			FVector Mesh = Character->GetMesh()->GetRelativeLocation();
			Mesh.Z = FMath::Lerp(MeshZFrom, DefaultMeshZ, Alpha);
			Character->GetMesh()->SetRelativeLocation(Mesh);
		}
		if (Alpha >= 1.f)
		{
			if (State == EState::Mounting)
			{
				State = EState::Climbing;
			}
			else
			{
				FinishLeaving();
			}
		}
		return;
	}

	// debug: sprong van het bekken tussen twee getoonde frames (deze component rekent vóór de mesh, dus de botten
	// zijn nog die van het vorige frame). Een glitch van één frame geeft een sprong van tientallen cm.
	static const IConsoleVariable* Debug = IConsoleManager::Get().FindConsoleVariable(TEXT("ew.InteractDebug"));
	if (Debug && Debug->GetInt() > 0)
	{
		const float Pelvis = Character->GetMesh()->GetSocketLocation(TEXT("pelvis")).Z;
		if (LastPelvisZ != 0.f)
		{
			const float Jump = FMath::Abs(Pelvis - LastPelvisZ);
			MaxPelvisJump = FMath::Max(MaxPelvisJump, Jump);
			if (Jump > 15.f)
			{
				UE_LOG(LogExoworld, Warning, TEXT("Ladder: bekken sprong %.0f cm in één frame (voortgang %.2f s)"), Jump, Progress);
			}
		}
		LastPelvisZ = Pelvis;
	}

	// invoer: alleen als hij deze frame (of net) nog gegeven werd
	// venster van 0,1 s, maar minstens twee beelden (2026-11-28: bij < 10 fps viel de invoer tussen twee beelden weg en
	// bleef de klimmer halverwege een hoge muurladder hangen)
	const float InputWindow = FMath::Max(0.1f, 2.f * DeltaTime);
	const float Input = GetWorld()->GetTimeSeconds() - LastInputTime < InputWindow ? InputForward : 0.f;
	const float Direction = Input > 0.3f ? 1.f : (Input < -0.3f ? -1.f : 0.f);
	const bool bInputActive = GetWorld()->GetTimeSeconds() - LastInputTime < InputWindow;
	const float Step = DeltaTime * (bInputActive && bInputFast ? FastClimbSpeed : ClimbSpeed);

	if (Direction < 0.f && Progress <= KINDA_SMALL_NUMBER)
	{
		// onderaan en verder omlaag: eraf
		Dismount();
		return;
	}

	if (Direction != 0.f)
	{
		Progress = FMath::Max(Progress + Direction * Step, 0.f);
		LastDirection = Direction;
	}
	else if (LastDirection != 0.f)
	{
		// losgelaten: doorklimmen tot handen en voeten weer op een sport staan
		const float Target = LastDirection > 0.f
			? FMath::CeilToFloat(Progress / RestInterval - KINDA_SMALL_NUMBER) * RestInterval
			: FMath::FloorToFloat(Progress / RestInterval + KINDA_SMALL_NUMBER) * RestInterval;
		Progress = FMath::Abs(Target - Progress) <= Step ? Target : Progress + LastDirection * Step;
		if (Progress == Target)
		{
			LastDirection = 0.f;
		}
	}

	// bovenaan: de rand van de muur grijpen en optrekken; lukt dat niet (losse ladder), dan niet verder
	const float FeetRise = Progress * RisePerSecond();
	if (LastDirection > 0.f && FeetRise >= Ladder->Height - TopGrabHeight)
	{
		HandOffToLedge();
		if (bHandedOff)
		{
			return;
		}
		Progress = FMath::Min(Progress, (Ladder->Height - TopGrabHeight) / RisePerSecond());
	}

	ApplyProgress();
}

void UEWLadderComponent::ApplyProgress()
{
	ACharacter* Character = CastChecked<ACharacter>(GetOwner());
	const float Phase = FMath::Fmod(Progress, CycleLength);
	if (UAnimInstance* Anim = Character->GetMesh()->GetAnimInstance())
	{
		Anim->Montage_SetPosition(Montage, Phase);
	}

	// de capsule stijgt gelijkmatig; de mesh zakt binnen de cyclus evenveel terug, zodat de voeten van de
	// animatie (die zelf omhoog klimt) op hun sport blijven
	const FVector Location = Character->GetActorLocation();
	Character->SetActorLocation(FVector(Location.X, Location.Y, BaseActorZ + Progress * RisePerSecond()));
	FVector Mesh = Character->GetMesh()->GetRelativeLocation();
	Mesh.Z = DefaultMeshZ - Phase * RisePerSecond();
	Character->GetMesh()->SetRelativeLocation(Mesh);
}

void UEWLadderComponent::HandOffToLedge()
{
	ACharacter* Character = CastChecked<ACharacter>(GetOwner());
	UEWClimbComponent* Climb = Character->FindComponentByClass<UEWClimbComponent>();
	if (!Climb)
	{
		return;
	}

	// de mesh-verschuiving eerst terugzetten in de klimcomponent zijn grijp-beweging (zelfde duur)
	const float MeshZ = Character->GetMesh()->GetRelativeLocation().Z;
	if (!Climb->GrabLedgeAndClimbUp())
	{
		return;
	}
	bHandedOff = true;
	State = EState::Leaving;
	MeshZFrom = MeshZ;
	MoveElapsed = 0.f;
	MoveDuration = 0.25f;
}

void UEWLadderComponent::Dismount()
{
	ACharacter* Character = Cast<ACharacter>(GetOwner());
	if (!Character || State == EState::None || State == EState::Leaving)
	{
		return;
	}

	if (UAnimInstance* Anim = Character->GetMesh()->GetAnimInstance())
	{
		Anim->Montage_Stop(Progress <= KINDA_SMALL_NUMBER ? StepOffDuration : BlendTime, Montage);
	}
	// onderaan staan, hoger loslaten = vallen
	const bool bAtBottom = Progress <= KINDA_SMALL_NUMBER;
	Character->GetCharacterMovement()->SetMovementMode(bAtBottom ? MOVE_Walking : MOVE_Falling);

	State = EState::Leaving;
	MeshZFrom = Character->GetMesh()->GetRelativeLocation().Z;
	MoveFrom = Character->GetActorLocation();
	// een stap van de ladder af; rustig, zodat de armen van de sporten naar beneden kunnen komen
	MoveTo = bAtBottom ? MoveFrom - Character->GetActorForwardVector() * StepOffDistance : MoveFrom;
	TurnFrom = Character->GetActorQuat();
	TurnTo = TurnFrom;
	MoveElapsed = 0.f;
	MoveDuration = bAtBottom ? StepOffDuration : BlendTime;
}

void UEWLadderComponent::FinishLeaving()
{
	if (LastPelvisZ != 0.f)
	{
		UE_LOG(LogExoworld, Display, TEXT("Ladder: grootste sprong van het bekken per frame %.1f cm"), MaxPelvisJump);
	}
	LastPelvisZ = 0.f;
	MaxPelvisJump = 0.f;
	if (ACharacter* Character = Cast<ACharacter>(GetOwner()))
	{
		FVector Mesh = Character->GetMesh()->GetRelativeLocation();
		Mesh.Z = DefaultMeshZ;
		Character->GetMesh()->SetRelativeLocation(Mesh);
		// ladder weg tijdens het klimmen (vernietigd of door World Partition ontladen): niet blijven zweven
		if (!bHandedOff && Character->GetCharacterMovement()->MovementMode == MOVE_Flying)
		{
			Character->GetCharacterMovement()->SetMovementMode(MOVE_Falling);
			if (UAnimInstance* Anim = Character->GetMesh()->GetAnimInstance(); Anim && Montage)
			{
				Anim->Montage_Stop(BlendTime, Montage);
			}
		}
	}
	if (AEWLadder* Ladder = ActiveLadder.Get())
	{
		Ladder->SetInUse(false);
	}
	ActiveLadder.Reset();
	State = EState::None;
	SetComponentTickEnabled(false);
}
