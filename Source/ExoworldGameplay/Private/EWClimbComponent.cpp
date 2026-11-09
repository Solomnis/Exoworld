#include "EWClimbComponent.h"

#include "ExoworldCore.h"
#include "Engine/OverlapResult.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "TimerManager.h"

#include "Animation/AnimInstance.h"
#include "Animation/AnimMontage.h"
#include "Animation/AnimSequenceBase.h"
#include "Components/CapsuleComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/World.h"
#include "GameFramework/Character.h"
#include "GameFramework/CharacterMovementComponent.h"

namespace
{
	const FName ClimbSlot(TEXT("DefaultSlot"));
	constexpr float ShimmyProbe = 80.f;
}

UEWClimbComponent::UEWClimbComponent()
{
	PrimaryComponentTick.bCanEverTick = true;
}

void UEWClimbComponent::BeginPlay()
{
	Super::BeginPlay();
	if (const ACharacter* Character = GetCharacter())
	{
		SavedRadius = Character->GetCapsuleComponent()->GetUnscaledCapsuleRadius();
		DefaultMeshX = Character->GetMesh()->GetRelativeLocation().X;
	}
}

ACharacter* UEWClimbComponent::GetCharacter() const
{
	return Cast<ACharacter>(GetOwner());
}

bool UEWClimbComponent::FindLedge(const FVector& Center, float FeetZ, const FVector& Forward, float MinHeight, float MaxHeight, FLedge& Out) const
{
	const UWorld* World = GetWorld();
	const ACharacter* Character = GetCharacter();
	FCollisionQueryParams Params(SCENE_QUERY_STAT(EWClimb), false, Character);

	// 1) muur: horizontale traces van laag naar hoog over de hoogte waarop de richel mag zitten
	// (een sweep zou eerst de bovenrand raken, met een schuine normaal)
	FHitResult WallHit;
	bool bWall = false;
	for (float Height = MinHeight - 20.f; Height <= MaxHeight && !bWall; Height += 15.f)
	{
		const FVector Start(Center.X, Center.Y, FeetZ + Height);
		bWall = World->LineTraceSingleByChannel(WallHit, Start, Start + Forward * 70.f, ECC_Visibility, Params)
			&& FMath::Abs(WallHit.ImpactNormal.Z) < 0.3f;
	}
	if (!bWall)
	{
		return false;
	}
	const FVector Normal = WallHit.ImpactNormal.GetSafeNormal2D();
	if (FVector::DotProduct(Normal, -Forward) < 0.5f)
	{
		return false;
	}

	// 2) bovenkant net achter de muurkant
	const FVector Inside = WallHit.ImpactPoint - Normal * 4.f;
	FHitResult TopHit;
	if (!World->LineTraceSingleByChannel(TopHit, FVector(Inside.X, Inside.Y, FeetZ + MaxHeight + 25.f), FVector(Inside.X, Inside.Y, FeetZ + MinHeight - 5.f), ECC_Visibility, Params)
		|| TopHit.bStartPenetrating || TopHit.ImpactNormal.Z < 0.7f)
	{
		return false;
	}
	const float Height = TopHit.ImpactPoint.Z - FeetZ;
	if (Height < MinHeight || Height > MaxHeight)
	{
		return false;
	}

	Out.Top = FVector(WallHit.ImpactPoint.X, WallHit.ImpactPoint.Y, TopHit.ImpactPoint.Z);
	Out.Normal = Normal;
	Out.Component = WallHit.GetComponent();
	return true;
}

void UEWClimbComponent::HangTransform(const FLedge& InLedge, FVector& OutLocation, FRotator& OutRotation) const
{
	const ACharacter* Character = GetCharacter();
	const float HalfHeight = Character->GetCapsuleComponent()->GetScaledCapsuleHalfHeight();
	// voeten zo laag dat de handen net onder de bovenkant grijpen; capsule een centimeter van de muur
	const float FeetZ = InLedge.Top.Z - GripBelowTop - HandHeight;
	const FVector XY = InLedge.Top + InLedge.Normal * (HangCapsuleRadius + 1.f);
	OutLocation = FVector(XY.X, XY.Y, FeetZ + HalfHeight);
	OutRotation = FRotator(0.f, (-InLedge.Normal).Rotation().Yaw, 0.f);
}

bool UEWClimbComponent::GrabLedgeAndClimbUp()
{
	if (!TryGrabLedge(false))
	{
		return false;
	}
	bClimbUpWhenHanging = true;
	return true;
}

bool UEWClimbComponent::TryGrabLedge(bool bFromJump)
{
	ACharacter* Character = GetCharacter();
	if (!Character || IsClimbing() || !HangIdle || GetWorld()->GetTimeSeconds() < GrabCooldownUntil)
	{
		return false;
	}

	const UCapsuleComponent* Capsule = Character->GetCapsuleComponent();
	const FVector Center = Character->GetActorLocation();
	const float FeetZ = Center.Z - Capsule->GetScaledCapsuleHalfHeight();
	FLedge Found;
	const bool bFound = bFromJump
		? FindLedge(Center, FeetZ, Character->GetActorForwardVector(), MinJumpGrabHeight, MaxJumpGrabHeight, Found)
		: FindLedge(Center, FeetZ, Character->GetActorForwardVector(), MinFallGrabHeight, MaxFallGrabHeight, Found);
	if (!bFound)
	{
		return false;
	}

	Ledge = Found;
	UCharacterMovementComponent* Movement = Character->GetCharacterMovement();
	Movement->StopMovementImmediately();
	Movement->SetMovementMode(MOVE_Flying);
	Character->GetCapsuleComponent()->SetCapsuleRadius(HangCapsuleRadius, false);

	GrabStart = Character->GetActorLocation();
	GrabStartRotation = Character->GetActorRotation();
	HangTransform(Ledge, GrabEnd, GrabEndRotation);
	GrabElapsed = 0.f;
	State = EEWClimbState::Grabbing;
	PlayHangIdle();
	return true;
}

void UEWClimbComponent::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
	Super::TickComponent(DeltaTime, TickType, ThisTickFunction);
	ACharacter* Character = GetCharacter();
	if (!Character)
	{
		return;
	}

	if (State == EEWClimbState::Hanging || State == EEWClimbState::Shimmying || State == EEWClimbState::ClimbingUp)
	{
		MeasureWallDepth(Character);
	}
	UpdateWallClearance(Character, DeltaTime);

	switch (State)
	{
	case EEWClimbState::None:
		// vallend langs een richel: vanzelf grijpen
		if (Character->GetCharacterMovement()->IsFalling() && Character->GetVelocity().Z < 0.f)
		{
			TryGrabLedge(false);
		}
		break;

	case EEWClimbState::Grabbing:
	{
		GrabElapsed += DeltaTime;
		const float Alpha = FMath::SmoothStep(0.f, 1.f, FMath::Clamp(GrabElapsed / GrabDuration, 0.f, 1.f));
		Character->SetActorLocationAndRotation(FMath::Lerp(GrabStart, GrabEnd, Alpha), FMath::Lerp(GrabStartRotation, GrabEndRotation, Alpha));
		if (Alpha >= 1.f)
		{
			State = EEWClimbState::Hanging;
			// van een ladder af: meteen door naar boven
			if (bClimbUpWhenHanging)
			{
				bClimbUpWhenHanging = false;
				TryClimbUp();
			}
		}
		break;
	}

	case EEWClimbState::Hanging:
		Character->GetCharacterMovement()->StopMovementImmediately();
		break;

	default:
		break;
	}
}

void UEWClimbComponent::HandleMoveInput(float Right, float Forward)
{
	LastMoveInputTime = GetWorld()->GetTimeSeconds();
	LastMoveRight = Right;
	if (State != EEWClimbState::Hanging)
	{
		return;
	}
	if (Forward > 0.6f && FMath::Abs(Right) < 0.5f)
	{
		TryClimbUp();
	}
	// achteruit = loslaten (feedback 8-11-2026: onder een schuin dak kon je niet op en ook niet los, behalve met C)
	else if (Forward < -0.6f && FMath::Abs(Right) < 0.5f)
	{
		Drop();
	}
	else if (FMath::Abs(Right) > 0.5f)
	{
		StartShimmy(FMath::Sign(Right));
	}
}

void UEWClimbComponent::StartShimmy(float Direction)
{
	ACharacter* Character = GetCharacter();
	UAnimSequenceBase* Animation = Direction > 0.f ? ShimmyRight : ShimmyLeft;
	if (!Animation)
	{
		return;
	}

	// loopt de richel daar door?
	const UCapsuleComponent* Capsule = Character->GetCapsuleComponent();
	const FVector Probe = Character->GetActorLocation() + Character->GetActorRightVector() * Direction * ShimmyProbe;
	const float FeetZ = Character->GetActorLocation().Z - Capsule->GetScaledCapsuleHalfHeight();
	const float TopHeight = Ledge.Top.Z - FeetZ;
	FLedge Next;
	if (!FindLedge(Probe, FeetZ, -Ledge.Normal, TopHeight - 25.f, TopHeight + 25.f, Next))
	{
		return;
	}

	ShimmyDirection = Direction;
	State = EEWClimbState::Shimmying;
	if (UAnimMontage* Montage = Play(Animation, 1, ShimmyBlend))
	{
		// verder zodra de stap begint uit te faden (niet pas als hij helemaal weg is): dan vloeit de volgende
		// stap of de hangpose er direct in over, in plaats van eerst terug te vallen naar de basishouding
		ShimmyMontage = Montage;
		FOnMontageBlendingOutStarted BlendingOut = FOnMontageBlendingOutStarted::CreateUObject(this, &UEWClimbComponent::OnShimmyEnded);
		Character->GetMesh()->GetAnimInstance()->Montage_SetBlendingOutDelegate(BlendingOut, Montage);
	}
	else
	{
		State = EEWClimbState::Hanging;
	}
}

void UEWClimbComponent::OnShimmyEnded(UAnimMontage* Montage, bool bInterrupted)
{
	if (State != EEWClimbState::Shimmying || Montage != ShimmyMontage.Get())
	{
		return;
	}
	ShimmyMontage.Reset();
	ACharacter* Character = GetCharacter();

	// opnieuw op de richel uitlijnen waar we nu zijn
	const UCapsuleComponent* Capsule = Character->GetCapsuleComponent();
	const float FeetZ = Character->GetActorLocation().Z - Capsule->GetScaledCapsuleHalfHeight();
	const float TopHeight = Ledge.Top.Z - FeetZ;
	FLedge Here;
	if (FindLedge(Character->GetActorLocation(), FeetZ, -Ledge.Normal, TopHeight - 25.f, TopHeight + 25.f, Here))
	{
		Ledge = Here;
		FVector Location;
		FRotator Rotation;
		HangTransform(Ledge, Location, Rotation);
		Character->SetActorLocationAndRotation(Location, Rotation);
	}

	State = EEWClimbState::Hanging;
	// knop nog ingedrukt in dezelfde richting? dan meteen verder schuiven
	const bool bStillHeld = GetWorld()->GetTimeSeconds() - LastMoveInputTime < 0.15f && FMath::Sign(LastMoveRight) == ShimmyDirection;
	if (!bInterrupted && bStillHeld)
	{
		StartShimmy(ShimmyDirection);
	}
	if (State == EEWClimbState::Hanging)
	{
		PlayHangIdle();
	}
}

bool UEWClimbComponent::TryClimbUp()
{
	ACharacter* Character = GetCharacter();
	if (State != EEWClimbState::Hanging || !ClimbUp)
	{
		UE_LOG(LogExoworld, Log, TEXT("Optrekken kan niet: toestand %d"), static_cast<int32>(State));
		return false;
	}

	// past de staande capsule bovenop?
	const UCapsuleComponent* Capsule = Character->GetCapsuleComponent();
	const float HalfHeight = Capsule->GetScaledCapsuleHalfHeight();
	const FVector StandOnTop = Ledge.Top - Ledge.Normal * (SavedRadius + 15.f) + FVector(0.f, 0.f, HalfHeight + 2.f);
	FCollisionQueryParams Params(SCENE_QUERY_STAT(EWClimbRoom), false, Character);
	TArray<FOverlapResult> Blocking;
	if (GetWorld()->OverlapMultiByChannel(Blocking, StandOnTop, FQuat::Identity, ECC_Pawn, FCollisionShape::MakeCapsule(SavedRadius, HalfHeight), Params)
		|| Blocking.Num() > 0)
	{
		UE_LOG(LogExoworld, Log, TEXT("Optrekken kan niet: bovenop staat %s in de weg (plek %s)"),
			Blocking.Num() > 0 ? *GetNameSafe(Blocking[0].GetActor()) : TEXT("iets"), *StandOnTop.ToCompactString());
		return false;
	}

	State = EEWClimbState::ClimbingUp;
	if (UPrimitiveComponent* Wall = Ledge.Component.Get())
	{
		Character->GetCapsuleComponent()->IgnoreComponentWhenMoving(Wall, true);
	}
	if (UAnimMontage* Montage = Play(ClimbUp, 1, 0.15f))
	{
		FOnMontageEnded Ended = FOnMontageEnded::CreateUObject(this, &UEWClimbComponent::OnClimbUpEnded);
		Character->GetMesh()->GetAnimInstance()->Montage_SetEndDelegate(Ended, Montage);
	}
	else
	{
		OnClimbUpEnded(nullptr, true);
	}
	return true;
}

void UEWClimbComponent::OnClimbUpEnded(UAnimMontage* Montage, bool bInterrupted)
{
	Release(true);
}

void UEWClimbComponent::Drop()
{
	if (!IsClimbing() || State == EEWClimbState::ClimbingUp)
	{
		return;
	}
	if (const ACharacter* Character = GetCharacter())
	{
		if (UAnimInstance* Anim = Character->GetMesh()->GetAnimInstance())
		{
			Anim->StopSlotAnimation(0.2f, ClimbSlot);
		}
	}
	Release(false);
}

void UEWClimbComponent::Release(bool bLanded)
{
	ACharacter* Character = GetCharacter();
	State = EEWClimbState::None;
	// even niet opnieuw grijpen, anders pak je dezelfde richel meteen weer
	GrabCooldownUntil = GetWorld()->GetTimeSeconds() + 0.6f;
	if (!Character)
	{
		return;
	}
	Character->GetCapsuleComponent()->SetCapsuleRadius(SavedRadius, true);
	if (UPrimitiveComponent* Wall = Ledge.Component.Get())
	{
		Character->GetCapsuleComponent()->IgnoreComponentWhenMoving(Wall, false);
	}
	Character->GetCharacterMovement()->SetMovementMode(MOVE_Falling);
}

UAnimMontage* UEWClimbComponent::Play(UAnimSequenceBase* Animation, int32 LoopCount, float BlendIn)
{
	const ACharacter* Character = GetCharacter();
	UAnimInstance* Anim = Character && Character->GetMesh() ? Character->GetMesh()->GetAnimInstance() : nullptr;
	return Anim && Animation ? Anim->PlaySlotAnimationAsDynamicMontage(Animation, ClimbSlot, BlendIn, BlendIn, 1.f, LoopCount) : nullptr;
}

void UEWClimbComponent::PlayHangIdle()
{
	Play(HangIdle, 1000, ShimmyBlend);
}

void UEWClimbComponent::UpdateWallClearance(ACharacter* Character, float DeltaTime)
{
	// De hang- en vooral de schuifanimaties zijn opgenomen met het lichaam dichter bij de muur dan onze hangplek:
	// gemeten staken kuiten en voeten tijdens het schuiven tot 32 cm in de muur. Daarom schuift de mesh elke frame
	// zoveel van de muur af als het diepste lichaamsdeel erin zou steken. Handen mogen bovenop de rand liggen.
	float Target = 0.f;
	if (State == EEWClimbState::Hanging || State == EEWClimbState::Shimmying || State == EEWClimbState::ClimbingUp)
	{
		struct FPart { const TCHAR* Bone; float Allowed; };
		const FPart Parts[] = {
			{ TEXT("calf_l"), -WallClearance }, { TEXT("calf_r"), -WallClearance },
			{ TEXT("ball_l"), -WallClearance }, { TEXT("ball_r"), -WallClearance },
			{ TEXT("head"), -WallClearance }, { TEXT("spine_05"), -WallClearance },
			{ TEXT("hand_l"), HandOverEdge }, { TEXT("hand_r"), HandOverEdge },
		};
		for (const FPart& Part : Parts)
		{
			// diepte zonder de huidige verschuiving (die zit al in de getoonde houding)
			const FVector Location = Character->GetMesh()->GetSocketLocation(Part.Bone);
			// boven de bovenkant (tijdens het optrekken) zit niets in de muur
			if (Location.Z > Ledge.Top.Z - 2.f)
			{
				continue;
			}
			const float Depth = FVector::DotProduct(Location - Ledge.Top, -Ledge.Normal) + WallOffset;
			Target = FMath::Max(Target, Depth - Part.Allowed);
		}
	}
	// snel weg van de muur, rustig terug
	WallOffset = FMath::FInterpTo(WallOffset, Target, DeltaTime, Target > WallOffset ? 40.f : 6.f);
	if (WallOffset < 0.05f && Target == 0.f)
	{
		WallOffset = 0.f;
	}

	USkeletalMeshComponent* Mesh = Character->GetMesh();
	FVector Relative = Mesh->GetRelativeLocation();
	const float WantedX = DefaultMeshX - WallOffset;
	if (!FMath::IsNearlyEqual(Relative.X, WantedX, 0.01f))
	{
		Relative.X = WantedX;
		Mesh->SetRelativeLocation(Relative);
	}
}

void UEWClimbComponent::MeasureWallDepth(const ACharacter* Character)
{
	// debug (ew.InteractDebug): hoe diep steken lichaamsdelen in de muur (positief = in de muur)
	static const IConsoleVariable* Debug = IConsoleManager::Get().FindConsoleVariable(TEXT("ew.InteractDebug"));
	if (!Debug || Debug->GetInt() <= 0)
	{
		return;
	}
	const TCHAR* Phase = State == EEWClimbState::Shimmying ? TEXT("schuiven") : (State == EEWClimbState::ClimbingUp ? TEXT("optrekken") : TEXT("hangen"));
	for (const TCHAR* Bone : { TEXT("hand_l"), TEXT("hand_r"), TEXT("calf_l"), TEXT("calf_r"), TEXT("ball_l"), TEXT("ball_r"), TEXT("head") })
	{
		const FVector Location = Character->GetMesh()->GetSocketLocation(Bone);
		if (Location.Z > Ledge.Top.Z - 2.f)
		{
			continue;
		}
		const float Depth = FVector::DotProduct(Location - Ledge.Top, -Ledge.Normal);
		float& Worst = WallDepth.FindOrAdd(FString::Printf(TEXT("%s %s"), Phase, Bone), -1000.f);
		Worst = FMath::Max(Worst, Depth);
	}
}

void UEWClimbComponent::LogWallDepth()
{
	FString Text;
	for (const TPair<FString, float>& Pair : WallDepth)
	{
		Text += FString::Printf(TEXT(" %s=%.0f"), *Pair.Key, Pair.Value);
	}
	UE_LOG(LogExoworld, Display, TEXT("Klimmen, diepste punt in de muur (cm, positief = erin):%s"), *Text);
	WallDepth.Reset();
}

static FAutoConsoleCommandWithWorldAndArgs GEWTestClimbCommand(
	TEXT("ew.TestClimb"),
	TEXT("ew.TestClimb <x> <y> <yaw> - hangt de speler aan de richel vóór dat punt (yaw = kijkrichting naar de muur), schuift 2,5 s naar links en 2,5 s naar rechts en logt hoe diep het lichaam in de muur steekt."),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		APlayerController* PC = World ? World->GetFirstPlayerController() : nullptr;
		ACharacter* Character = PC ? Cast<ACharacter>(PC->GetPawn()) : nullptr;
		UEWClimbComponent* Climb = Character ? Character->FindComponentByClass<UEWClimbComponent>() : nullptr;
		if (!Climb || Args.Num() < 3)
		{
			UE_LOG(LogExoworld, Warning, TEXT("ew.TestClimb: geen speler of te weinig argumenten"));
			return;
		}
		// voeten 150 cm onder de rand van een muur van 3 m
		const FRotator Facing(0.f, FCString::Atof(*Args[2]), 0.f);
		const float HalfHeight = Character->GetCapsuleComponent()->GetScaledCapsuleHalfHeight();
		Character->TeleportTo(FVector(FCString::Atof(*Args[0]), FCString::Atof(*Args[1]), 150.f + HalfHeight), Facing);
		PC->SetControlRotation(FRotator(-15.f, Facing.Yaw + 150.f, 0.f));
		Character->GetCharacterMovement()->SetMovementMode(MOVE_Flying);
		if (!Climb->TryGrabLedge(false))
		{
			UE_LOG(LogExoworld, Warning, TEXT("ew.TestClimb: geen richel gevonden"));
			return;
		}

		TWeakObjectPtr<UEWClimbComponent> WeakClimb = Climb;
		TWeakObjectPtr<APlayerController> WeakPC = PC;
		TSharedRef<float> Elapsed = MakeShared<float>(0.f);
		TSharedRef<FTimerHandle> Timer = MakeShared<FTimerHandle>();
		World->GetTimerManager().SetTimer(*Timer, FTimerDelegate::CreateLambda([WeakClimb, WeakPC, Elapsed, Timer, World]()
		{
			const float Before = *Elapsed;
			*Elapsed += 0.02f;
			UEWClimbComponent* Climber = WeakClimb.Get();
			if (!Climber)
			{
				World->GetTimerManager().ClearTimer(*Timer);
				return;
			}
			// 1 s hangen, 2,5 s links, 2,5 s rechts
			if (*Elapsed > 1.f && *Elapsed < 3.5f)
			{
				Climber->HandleMoveInput(-1.f, 0.f);
			}
			else if (*Elapsed >= 3.5f && *Elapsed < 6.f)
			{
				Climber->HandleMoveInput(1.f, 0.f);
			}
			else if (*Elapsed >= 6.6f && *Elapsed < 6.8f)
			{
				Climber->HandleMoveInput(0.f, 1.f);
			}
			for (const float ShotTime : { 1.6f, 4.2f, 7.2f, 7.6f })
			{
				if (Before < ShotTime && *Elapsed >= ShotTime && WeakPC.IsValid())
				{
					WeakPC->ConsoleCommand(TEXT("HighResShot 1"));
				}
			}
			if (*Elapsed > 9.5f)
			{
				Climber->LogWallDepth();
				World->GetTimerManager().ClearTimer(*Timer);
			}
		}), 0.02f, true);
	}));
