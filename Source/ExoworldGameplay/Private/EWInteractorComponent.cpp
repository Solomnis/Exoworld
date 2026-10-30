#include "EWInteractorComponent.h"

#include "CollisionQueryParams.h"
#include "Engine/World.h"
#include "EWInteractableComponent.h"
#include "EWInteractionPromptWidget.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/PlayerController.h"

UEWInteractorComponent::UEWInteractorComponent()
{
	PrimaryComponentTick.bCanEverTick = true;
	// 10x per seconde is genoeg voor een prompt en scheelt zoekwerk
	PrimaryComponentTick.TickInterval = 0.1f;
}

void UEWInteractorComponent::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
	Super::TickComponent(DeltaTime, TickType, ThisTickFunction);
	SetFocus(FindBestInteractable());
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
	if (UEWInteractableComponent* Target = Focus.Get())
	{
		Target->Interact(GetOwner());
		// de toestand kan veranderd zijn (deur open -> "Sluiten"), dus de prompt meteen bijwerken
		UpdatePrompt();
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
