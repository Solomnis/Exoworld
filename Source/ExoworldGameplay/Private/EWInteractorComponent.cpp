#include "EWInteractorComponent.h"

#include "CollisionQueryParams.h"
#include "Engine/World.h"
#include "EWInteractableComponent.h"
#include "EWInteractionPromptWidget.h"
#include "GameFramework/Pawn.h"
#include "Animation/AnimInstance.h"
#include "Animation/AnimSequenceBase.h"
#include "Components/SkeletalMeshComponent.h"
#include "GameFramework/Character.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "TimerManager.h"

UEWInteractorComponent::UEWInteractorComponent()
{
	PrimaryComponentTick.bCanEverTick = true;
	// 10x per seconde is genoeg voor een prompt en scheelt zoekwerk
	PrimaryComponentTick.TickInterval = 0.1f;
}

void UEWInteractorComponent::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
	Super::TickComponent(DeltaTime, TickType, ThisTickFunction);

	if (Phase == EPhase::Aligning)
	{
		// zacht naar de stand-plek glijden en naar het object draaien
		AlignElapsed += DeltaTime;
		const float Alpha = AlignDuration > 0.f ? FMath::Clamp(AlignElapsed / AlignDuration, 0.f, 1.f) : 1.f;
		const float Smooth = FMath::SmoothStep(0.f, 1.f, Alpha);
		GetOwner()->SetActorLocationAndRotation(FMath::Lerp(AlignStartLocation, AlignEndLocation, Smooth),
			FQuat::Slerp(AlignStartRotation, AlignEndRotation, Smooth), true);
		if (Alpha >= 1.f)
		{
			StartAnimation();
		}
		return;
	}

	SetFocus(Phase == EPhase::Idle ? FindBestInteractable() : nullptr);
}

void UEWInteractorComponent::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
	if (Prompt)
	{
		Prompt->RemoveFromParent();
		Prompt = nullptr;
	}
	Super::EndPlay(EndPlayReason);
}

void UEWInteractorComponent::Interact()
{
	UEWInteractableComponent* Target = Focus.Get();
	if (!Target || IsBusy())
	{
		return;
	}

	if (Target->InteractionAnimation && Cast<ACharacter>(GetOwner()))
	{
		BeginAnimatedInteraction(Target);
		return;
	}

	Target->Interact(GetOwner());
	// de toestand kan veranderd zijn (deur open -> "Sluiten"), dus de prompt meteen bijwerken
	UpdatePrompt();
}

void UEWInteractorComponent::BeginAnimatedInteraction(UEWInteractableComponent* Target)
{
	ACharacter* Character = CastChecked<ACharacter>(GetOwner());
	ActiveTarget = Target;
	Phase = EPhase::Aligning;
	AlignElapsed = 0.f;
	SetFocus(nullptr);

	if (AController* Controller = Character->GetController())
	{
		Controller->SetIgnoreMoveInput(true);
	}
	Character->GetCharacterMovement()->StopMovementImmediately();

	// stand-plek: op StandDistance van het punt, aan de kant waar de speler nu staat, op de eigen hoogte
	const FVector Point = Target->GetComponentLocation();
	const FVector Here = Character->GetActorLocation();
	FVector Away = (Here - Point).GetSafeNormal2D();
	if (Away.IsNearlyZero())
	{
		Away = -Character->GetActorForwardVector();
	}
	AlignStartLocation = Here;
	AlignEndLocation = Target->StandDistance > 0.f ? FVector(Point.X, Point.Y, Here.Z) + Away * Target->StandDistance : Here;
	AlignStartRotation = Character->GetActorQuat();
	AlignEndRotation = FRotator(0.f, (-Away).Rotation().Yaw, 0.f).Quaternion();

	// ook bij elke frame uitlijnen, niet 10x per seconde
	SetComponentTickInterval(0.f);
}

void UEWInteractorComponent::StartAnimation()
{
	Phase = EPhase::Playing;
	SetComponentTickInterval(0.1f);

	ACharacter* Character = CastChecked<ACharacter>(GetOwner());
	UEWInteractableComponent* Target = ActiveTarget.Get();
	UAnimInstance* Anim = Character->GetMesh() ? Character->GetMesh()->GetAnimInstance() : nullptr;
	if (!Target || !Anim)
	{
		TriggerContact();
		FinishAnimatedInteraction();
		return;
	}

	const float Rate = Target->AnimationPlayRate;
	const float Length = Target->InteractionAnimation->GetPlayLength() / Rate;
	Anim->PlaySlotAnimationAsDynamicMontage(Target->InteractionAnimation, TEXT("DefaultSlot"), AnimationBlendIn, AnimationBlendOut, Rate);

	FTimerManager& Timers = GetWorld()->GetTimerManager();
	Timers.SetTimer(ContactTimer, FTimerDelegate::CreateUObject(this, &UEWInteractorComponent::TriggerContact), FMath::Max(Target->ContactTime / Rate, KINDA_SMALL_NUMBER), false);
	// beweging vrijgeven zodra de animatie begint uit te faden
	Timers.SetTimer(FinishTimer, FTimerDelegate::CreateUObject(this, &UEWInteractorComponent::FinishAnimatedInteraction), FMath::Max(Length - AnimationBlendOut, KINDA_SMALL_NUMBER), false);
}

void UEWInteractorComponent::TriggerContact()
{
	if (UEWInteractableComponent* Target = ActiveTarget.Get())
	{
		Target->Interact(GetOwner());
	}
}

void UEWInteractorComponent::FinishAnimatedInteraction()
{
	Phase = EPhase::Idle;
	ActiveTarget.Reset();
	if (const APawn* Pawn = Cast<APawn>(GetOwner()))
	{
		if (AController* Controller = Pawn->GetController())
		{
			Controller->SetIgnoreMoveInput(false);
		}
	}
}

UEWInteractableComponent* UEWInteractorComponent::FindBestInteractable() const
{
	const APawn* Pawn = Cast<APawn>(GetOwner());
	const APlayerController* PC = Pawn ? Pawn->GetController<APlayerController>() : nullptr;
	if (!PC)
	{
		return nullptr;
	}

	FVector ViewLocation;
	FRotator ViewRotation;
	PC->GetPlayerViewPoint(ViewLocation, ViewRotation);
	const FVector ViewForward = ViewRotation.Vector();
	const FVector PawnLocation = Pawn->GetActorLocation();

	TArray<UEWInteractableComponent*> Candidates;
	UEWInteractableComponent::GetInteractablesInWorld(GetWorld(), Candidates);

	UEWInteractableComponent* Best = nullptr;
	float BestScore = TNumericLimits<float>::Max();
	for (UEWInteractableComponent* Candidate : Candidates)
	{
		const FVector Point = Candidate->GetComponentLocation();
		const float Distance = FVector::Dist(PawnLocation, Point);
		if (Distance > Candidate->InteractionRange)
		{
			continue;
		}

		const float Angle = FMath::RadiansToDegrees(FMath::Acos(FVector::DotProduct(ViewForward, (Point - ViewLocation).GetSafeNormal())));
		if (Angle > MaxViewAngle)
		{
			continue;
		}

		// vooral waar de speler naar kijkt; dichterbij breekt gelijkspel
		const float Score = Angle + 0.05f * Distance;
		if (Score >= BestScore)
		{
			continue;
		}

		FCollisionQueryParams Params(SCENE_QUERY_STAT(EWInteractSight), false, Pawn);
		Params.AddIgnoredActor(Candidate->GetOwner());
		FHitResult Hit;
		if (!GetWorld()->LineTraceSingleByChannel(Hit, ViewLocation, Point, ECC_Visibility, Params))
		{
			BestScore = Score;
			Best = Candidate;
		}
	}
	return Best;
}

void UEWInteractorComponent::SetFocus(UEWInteractableComponent* NewFocus)
{
	if (Focus.Get() != NewFocus)
	{
		Focus = NewFocus;
		OnFocusChanged.Broadcast(NewFocus);
	}
	UpdatePrompt();
}

void UEWInteractorComponent::UpdatePrompt()
{
	APawn* Pawn = Cast<APawn>(GetOwner());
	APlayerController* PC = Pawn ? Pawn->GetController<APlayerController>() : nullptr;
	if (!PC || !PC->IsLocalController())
	{
		return;
	}

	// pas na het overnemen door een speler bestaat er een viewport om de prompt op te zetten
	if (!Prompt)
	{
		Prompt = CreateWidget<UEWInteractionPromptWidget>(PC, UEWInteractionPromptWidget::StaticClass());
		// onderin het midden, iets boven de rand
		Prompt->SetAnchorsInViewport(FAnchors(0.5f, 0.82f));
		Prompt->SetAlignmentInViewport(FVector2D(0.5f, 0.5f));
		Prompt->AddToViewport();
	}

	const UEWInteractableComponent* Target = Focus.Get();
	Prompt->ShowPrompt(Target ? FText::Format(NSLOCTEXT("Exoworld", "PromptFormat", "[{0}]  {1}"), KeyLabel, Target->GetPromptText()) : FText::GetEmpty());
}
