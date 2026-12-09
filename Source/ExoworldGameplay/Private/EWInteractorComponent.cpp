#include "EWInteractorComponent.h"
#include "EWFeelingsComponent.h"
#include "EWCharacter.h"

#include "CollisionQueryParams.h"
#include "Engine/World.h"
#include "EWInteractableComponent.h"
#include "EWAnimInstance.h"
#include "EWMontageUtils.h"
#include "EWInventoryComponent.h"
#include "EWItemDefinition.h"
#include "EWPickup.h"
#include "Components/CapsuleComponent.h"
#include "EWSitComponent.h"
#include "EWLadderComponent.h"
#include "EWClimbComponent.h"
#include "EWInteractionPromptWidget.h"
#include "GameFramework/Pawn.h"
#include "Animation/AnimInstance.h"
#include "Animation/AnimMontage.h"
#include "Animation/AnimSequenceBase.h"
#include "Components/SkeletalMeshComponent.h"
#include "GameFramework/Character.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "TimerManager.h"
#include "EngineUtils.h"
#include "ExoworldCore.h"

static TAutoConsoleVariable<int32> CVarInteractDebug(
	TEXT("ew.InteractDebug"), 0,
	TEXT("1 = op het contactmoment de afstand hand-doel loggen en een screenshot maken; 2 = ook elke focuswissel loggen."));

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

	if (Phase == EPhase::Playing)
	{
		PlayElapsed += DeltaTime;
		UpdateHandIK();
		return;
	}

	// geen prompt/focus zolang het personage met iets anders bezig is (ladder, richel, zitten, sprong/klim)
	const AEWCharacter* Character = Cast<AEWCharacter>(GetOwner());
	const bool bOtherAction = Character && Character->IsBusyWithAction();
	SetFocus(Phase == EPhase::Idle && !bOtherAction ? FindBestInteractable() : nullptr);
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
	InteractWith(Focus.Get());
}

void UEWInteractorComponent::InteractWith(UEWInteractableComponent* Target)
{
	if (!Target || !Target->bEnabled || IsBusy())
	{
		return;
	}

	if (Target->HasAnimation() && Cast<ACharacter>(GetOwner()))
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

	// handdoel en de kant waar de speler staat (een deur van twee kanten, een knop alleen van voren,
	// een voorwerp op de grond van overal)
	const USceneComponent* HandTarget = Target->GetHandTarget();
	const FVector Point = HandTarget->GetComponentLocation();
	const FVector Here = Character->GetActorLocation();
	const FVector Normal = HandTarget->GetForwardVector().GetSafeNormal2D();
	if (Target->bApproachFromAnySide && (Here - Point).SizeSquared2D() > 1.f)
	{
		ApproachNormal = (Here - Point).GetSafeNormal2D();
	}
	else
	{
		ApproachNormal = (Target->bTwoSided && FVector::DotProduct(Here - Point, Normal) < 0.f) ? -Normal : Normal;
	}
	const FVector Facing = -ApproachNormal;
	const FVector Right(-Facing.Y, Facing.X, 0.f);

	// hand aan de kant van het doel: staat het doel rechts van de speler, dan de rechterhand
	const bool bTargetOnRight = FVector::DotProduct(Point - Here, Right) > 0.f;
	const FEWInteractionAnimation& Preferred = bTargetOnRight ? Target->RightHand : Target->LeftHand;
	const FEWInteractionAnimation& Other = bTargetOnRight ? Target->LeftHand : Target->RightHand;
	const bool bUsePreferred = Preferred.Animation != nullptr;
	Choice.Settings = bUsePreferred ? Preferred : Other;
	Choice.bRightHand = bUsePreferred ? bTargetOnRight : !bTargetOnRight;

	// stand-plek: voor het handdoel, lichaam iets opzij zodat de gekozen hand er natuurlijk bij kan
	AlignStartLocation = Here;
	AlignEndLocation = Here;
	if (Target->StandDistance > 0.f)
	{
		const float Side = Choice.bRightHand ? -Target->StandSideOffset : Target->StandSideOffset;
		const FVector Stand = Point + ApproachNormal * Target->StandDistance + Right * Side;
		AlignEndLocation = FVector(Stand.X, Stand.Y, Here.Z);
	}
	AlignStartRotation = Character->GetActorQuat();
	AlignEndRotation = FRotator(0.f, Facing.Rotation().Yaw, 0.f).Quaternion();

	// ook bij elke frame uitlijnen, niet 10x per seconde
	SetComponentTickInterval(0.f);
}

void UEWInteractorComponent::StartAnimation()
{
	Phase = EPhase::Playing;

	ACharacter* Character = CastChecked<ACharacter>(GetOwner());
	UEWInteractableComponent* Target = ActiveTarget.Get();
	UAnimInstance* Anim = Character->GetMesh() ? Character->GetMesh()->GetAnimInstance() : nullptr;
	if ((!Target && !bPuttingDown) || !Anim)
	{
		TriggerContact();
		FinishAnimatedInteraction();
		return;
	}

	const FEWInteractionAnimation& Settings = Choice.Settings;
	const float Rate = Settings.PlayRate;
	float Length = Settings.Animation->GetPlayLength() / Rate;
	if (Settings.NeedsCustomMontage())
	{
		UAnimMontage* Montage = MakeInteractionMontage(Settings);
		Length = Montage->GetPlayLength() / Rate;
		Anim->Montage_Play(Montage, Rate);
	}
	else
	{
		Anim->PlaySlotAnimationAsDynamicMontage(Settings.Animation, TEXT("DefaultSlot"), AnimationBlendIn, AnimationBlendOut, Rate);
	}
	PlayElapsed = 0.f;
	// elke frame, voor de hand-IK
	SetComponentTickInterval(0.f);

	FTimerManager& Timers = GetWorld()->GetTimerManager();
	Timers.SetTimer(ContactTimer, FTimerDelegate::CreateUObject(this, &UEWInteractorComponent::TriggerContact), FMath::Max(Settings.ContactTime / Rate, KINDA_SMALL_NUMBER), false);
	// beweging vrijgeven zodra de animatie begint uit te faden
	Timers.SetTimer(FinishTimer, FTimerDelegate::CreateUObject(this, &UEWInteractorComponent::FinishAnimatedInteraction), FMath::Max(Length - AnimationBlendOut, KINDA_SMALL_NUMBER), false);
}

UAnimMontage* UEWInteractorComponent::MakeInteractionMontage(const FEWInteractionAnimation& Settings) const
{
	const FEWMontagePart Parts[] = {
		{ Settings.Animation, Settings.StartTime, Settings.EndTime },
		{ Settings.FollowUp, 0.f, Settings.FollowUpEndTime },
	};
	return EWMontage::Build(Parts, AnimationBlendIn, AnimationBlendOut);
}

FVector UEWInteractorComponent::GetHandTargetLocation() const
{
	if (bPuttingDown)
	{
		// de hand houdt het voorwerp vast: pols net boven de bovenkant ervan. Kleine platte dingen (mes, munt) laat hij
		// vanaf ~25 cm los: lager kan niet vanuit deze hurkhouding (daarvoor zou hij op een knie moeten)
		const float Height = PutDownItem ? 100.f * PutDownItem->WorldScale.Z : 20.f;
		return PutDownPoint + FVector(0.f, 0.f, FMath::Max(Height + 4.f, 25.f));
	}
	const UEWInteractableComponent* Target = ActiveTarget.Get();
	// net vóór het oppervlak aan de kant van de speler
	return Target->GetHandTarget()->GetComponentLocation() + ApproachNormal * Target->HandSurfaceOffset;
}

void UEWInteractorComponent::UpdateHandIK()
{
	const ACharacter* Character = Cast<ACharacter>(GetOwner());
	UEWAnimInstance* Anim = Character && Character->GetMesh() ? Cast<UEWAnimInstance>(Character->GetMesh()->GetAnimInstance()) : nullptr;
	if (!Anim || (!ActiveTarget.IsValid() && !bPuttingDown))
	{
		return;
	}

	// 0 -> 1 tot het contactmoment, even vasthouden (de hand gaat mee met een draaiende deur), dan loslaten
	const float Contact = Choice.Settings.ContactTime / Choice.Settings.PlayRate;
	float Alpha;
	if (PlayElapsed < Contact)
	{
		Alpha = HandReachTime > 0.f ? FMath::Clamp(1.f - (Contact - PlayElapsed) / HandReachTime, 0.f, 1.f) : 1.f;
	}
	else
	{
		const float After = PlayElapsed - Contact - HandHoldTime;
		Alpha = After <= 0.f ? 1.f : (HandReleaseTime > 0.f ? FMath::Clamp(1.f - After / HandReleaseTime, 0.f, 1.f) : 0.f);
	}
	const bool bReachWithBody = bPuttingDown || ActiveTarget->bReachWithBody;
	Anim->SetHandIK(Choice.bRightHand, GetHandTargetLocation(), FMath::SmoothStep(0.f, 1.f, Alpha), bReachWithBody);
}

void UEWInteractorComponent::TriggerContact()
{
	if (bPuttingDown)
	{
		SpawnPutDownItem();
		return;
	}
	if (UEWInteractableComponent* Target = ActiveTarget.Get())
	{
		const ACharacter* Character = Cast<ACharacter>(GetOwner());
		if (CVarInteractDebug.GetValueOnGameThread() > 0 && Character && Character->GetMesh())
		{
			const FVector Hand = Character->GetMesh()->GetSocketLocation(Choice.bRightHand ? TEXT("hand_r") : TEXT("hand_l"));
			const FVector Goal = GetHandTargetLocation();
			UE_LOG(LogExoworld, Display, TEXT("Interactie-contact %s: %s-hand %.0f cm van het doel (hand z=%.0f, doel z=%.0f)"),
				*GetNameSafe(Target->GetOwner()), Choice.bRightHand ? TEXT("rechter") : TEXT("linker"), FVector::Dist(Hand, Goal), Hand.Z, Goal.Z);
			if (APlayerController* PC = Character->GetController<APlayerController>())
			{
				PC->ConsoleCommand(TEXT("HighResShot 1"));
			}
		}
		Target->Interact(GetOwner());
	}
}

bool UEWInteractorComponent::PutDown(UEWItemDefinition* Item)
{
	ACharacter* Character = Cast<ACharacter>(GetOwner());
	const UEWInventoryComponent* Inventory = Character ? Character->FindComponentByClass<UEWInventoryComponent>() : nullptr;
	if (!Character || !Inventory || IsBusy() || !Character->GetCharacterMovement()->IsMovingOnGround())
	{
		return false;
	}
	if (!Item && Inventory->GetEntries().Num() > 0)
	{
		Item = Inventory->GetEntries().Last().Item;
	}
	if (!Item || Inventory->CountItem(Item) <= 0)
	{
		return false;
	}

	// een plek op de vloer voor de voeten, iets naar de kant van de rechterhand
	const FVector Feet = Character->GetActorLocation() - FVector(0.f, 0.f, Character->GetCapsuleComponent()->GetScaledCapsuleHalfHeight());
	const FVector Spot = Feet + Character->GetActorForwardVector() * PutDownDistance + Character->GetActorRightVector() * 20.f;
	FCollisionQueryParams Params(SCENE_QUERY_STAT(EWPutDown), false, Character);
	FHitResult Floor;
	if (!GetWorld()->LineTraceSingleByChannel(Floor, Spot + FVector(0.f, 0.f, 60.f), Spot - FVector(0.f, 0.f, 60.f), ECC_Visibility, Params)
		|| Floor.ImpactNormal.Z < 0.7f)
	{
		return false;
	}

	const AEWPickup* Defaults = GetDefault<AEWPickup>();
	Choice.Settings = Defaults->GroundAnimation;
	Choice.bRightHand = true;
	if (!Choice.Settings.Animation)
	{
		return false;
	}

	PutDownItem = Item;
	PutDownPoint = Floor.ImpactPoint;
	bPuttingDown = true;
	SetFocus(nullptr);
	if (AController* Controller = Character->GetController())
	{
		Controller->SetIgnoreMoveInput(true);
	}
	Character->GetCharacterMovement()->StopMovementImmediately();
	StartAnimation();
	return true;
}

void UEWInteractorComponent::SpawnPutDownItem()
{
	UEWInventoryComponent* Inventory = GetOwner()->FindComponentByClass<UEWInventoryComponent>();
	if (!Inventory || !PutDownItem || Inventory->RemoveItem(PutDownItem, 1) <= 0)
	{
		return;
	}
	const AEWPickup* Dropped = AEWPickup::SpawnDropped(GetWorld(), PutDownItem, 1, PutDownPoint, GetOwner()->GetActorRotation().Yaw);
	UE_LOG(LogExoworld, Log, TEXT("%s legt %s neer"), *GetNameSafe(GetOwner()), *PutDownItem->DisplayName.ToString());

	const ACharacter* Character = Cast<ACharacter>(GetOwner());
	if (CVarInteractDebug.GetValueOnGameThread() > 0 && Character && Dropped)
	{
		const FVector Hand = Character->GetMesh()->GetSocketLocation(TEXT("hand_r"));
		const FBox Box = Dropped->GetComponentsBoundingBox();
		UE_LOG(LogExoworld, Display, TEXT("Neerleggen %s: rechterhand %.0f cm van het doel, onderkant %.1f cm boven de vloer, %.0f cm voor de voeten"),
			*PutDownItem->DisplayName.ToString(), FVector::Dist(Hand, GetHandTargetLocation()), Box.Min.Z - PutDownPoint.Z,
			FVector::Dist2D(PutDownPoint, Character->GetActorLocation()));
		if (APlayerController* PC = Character->GetController<APlayerController>())
		{
			PC->ConsoleCommand(TEXT("HighResShot 1"));
		}
	}
}

void UEWInteractorComponent::FinishAnimatedInteraction()
{
	Phase = EPhase::Idle;
	bPuttingDown = false;
	PutDownItem = nullptr;
	ActiveTarget.Reset();
	SetComponentTickInterval(0.1f);
	if (const ACharacter* Character = Cast<ACharacter>(GetOwner()))
	{
		if (UEWAnimInstance* Anim = Character->GetMesh() ? Cast<UEWAnimInstance>(Character->GetMesh()->GetAnimInstance()) : nullptr)
		{
			Anim->ClearHandIK();
		}
	}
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
		if (CVarInteractDebug.GetValueOnGameThread() >= 2)
		{
			UE_LOG(LogExoworld, Display, TEXT("[EW] focus: %s"), NewFocus ? *FString::Printf(TEXT("%s.%s (%s)"),
				*GetNameSafe(NewFocus->GetOwner()), *NewFocus->GetName(), *NewFocus->GetPromptText().ToString()) : TEXT("geen"));
		}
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

static FAutoConsoleCommandWithWorldAndArgs GEWTestInteractCommand(
	TEXT("ew.TestInteract"),
	TEXT("ew.TestInteract <naam> - zet de speler 1,2 m voor het interactieve punt waarvan de actornaam <naam> bevat en start de interactie."),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		APlayerController* PC = World ? World->GetFirstPlayerController() : nullptr;
		APawn* Pawn = PC ? PC->GetPawn() : nullptr;
		UEWInteractorComponent* Interactor = Pawn ? Pawn->FindComponentByClass<UEWInteractorComponent>() : nullptr;
		if (!Interactor || Args.Num() == 0)
		{
			UE_LOG(LogExoworld, Warning, TEXT("ew.TestInteract: geen speler met interactor, of geen naam"));
			return;
		}

		TArray<UEWInteractableComponent*> All;
		UEWInteractableComponent::GetInteractablesInWorld(World, All);
		// dichtstbijzijnde eerst (2026-11-27: "EWDoor" pakte een willekeurige van de 517 deuren)
		const FVector PawnAt = Pawn->GetActorLocation();
		All.Sort([&PawnAt](const UEWInteractableComponent& A, const UEWInteractableComponent& B)
		{
			return FVector::DistSquared(A.GetComponentLocation(), PawnAt) < FVector::DistSquared(B.GetComponentLocation(), PawnAt);
		});
		for (UEWInteractableComponent* Candidate : All)
		{
			const AActor* Owner = Candidate->GetOwner();
			const UEWFeelingsComponent* Feel = Owner ? Owner->FindComponentByClass<UEWFeelingsComponent>() : nullptr;
			const bool bSpeaker = Feel && Feel->SpeakerName.ToString().Contains(Args[0]);       // NPC op rolnaam (Bakker)
			if (!Owner || !(bSpeaker || Owner->GetActorNameOrLabel().Contains(Args[0]) || Owner->GetName().Contains(Args[0])))
			{
				continue;
			}
			const FVector Point = Candidate->GetComponentLocation();
			FVector Away = (Pawn->GetActorLocation() - Point).GetSafeNormal2D();
			if (Away.IsNearlyZero())
			{
				Away = FVector::ForwardVector;
			}
			const FVector Stand = Point + Away * 120.f;
			Pawn->TeleportTo(FVector(Stand.X, Stand.Y, Pawn->GetActorLocation().Z), (-Away).Rotation());
			// camera schuin achter de speler, iets van opzij, zodat de hand zichtbaar is
			PC->SetControlRotation(FRotator(-20.f, (-Away).Rotation().Yaw + 35.f, 0.f));
			Interactor->InteractWith(Candidate);
			UE_LOG(LogExoworld, Display, TEXT("ew.TestInteract: %s"), *Owner->GetActorNameOrLabel());

			// stapte de speler op een ladder: 6 s "vooruit" (omhoog), screenshots onderweg, eindpositie loggen
			if (UEWLadderComponent* Ladder = Pawn->FindComponentByClass<UEWLadderComponent>(); Ladder && Ladder->IsOnLadder())
			{
				TWeakObjectPtr<APlayerController> WeakPC = PC;
				TWeakObjectPtr<UEWLadderComponent> WeakLadder = Ladder;
				TSharedRef<float> Elapsed = MakeShared<float>(0.f);
				TSharedRef<FTimerHandle> InputTimer = MakeShared<FTimerHandle>();
				const float StartZ = Pawn->GetActorLocation().Z;
				// "updown": 3,3 s omhoog (voorbij het begin van de tweede klimcyclus), dan omlaag tot eraf
				const bool bUpDown = Args.Num() > 1 && Args[1] == TEXT("updown");
				// tweede argument een getal: zo lang omhoog klimmen (2026-11-28, hoge muurladders: 5,8 m duurt ~15 s)
				const float ClimbSecs = Args.Num() > 1 && Args[1].IsNumeric() ? FCString::Atof(*Args[1]) : 6.f;
				World->GetTimerManager().SetTimer(*InputTimer, FTimerDelegate::CreateLambda([WeakPC, WeakLadder, Elapsed, InputTimer, World, StartZ, bUpDown, ClimbSecs]()
				{
					const float Before = *Elapsed;
					*Elapsed += 0.02f;
					APlayerController* Controller = WeakPC.Get();
					const APawn* Climber = Controller ? Controller->GetPawn() : nullptr;
					if (!Climber)
					{
						World->GetTimerManager().ClearTimer(*InputTimer);
						return;
					}
					if (*Elapsed < (bUpDown ? 9.f : ClimbSecs) && WeakLadder.IsValid() && WeakLadder->IsOnLadder())
					{
						WeakLadder->HandleMoveInput(0.f, bUpDown && *Elapsed > 3.3f ? -1.f : 1.f);
					}
					for (const float ShotTime : { 1.5f, 3.0f, 4.6f, 6.5f })
					{
						if (Before < ShotTime && *Elapsed >= ShotTime)
						{
							const UEWClimbComponent* Climb = Climber->FindComponentByClass<UEWClimbComponent>();
							UE_LOG(LogExoworld, Display, TEXT("ew.TestInteract ladder t=%.1f: %.0f cm gestegen, op ladder=%d, klimt=%d"), ShotTime,
								Climber->GetActorLocation().Z - StartZ, WeakLadder.IsValid() && WeakLadder->IsOnLadder(), Climb && Climb->IsClimbing());
							Controller->ConsoleCommand(TEXT("HighResShot 1"));
						}
					}
					if (*Elapsed > FMath::Max(8.f, ClimbSecs + 3.f))
					{
						UE_LOG(LogExoworld, Display, TEXT("ew.TestInteract ladder klaar: %.0f cm gestegen, staat op %s"), Climber->GetActorLocation().Z - StartZ,
							*Climber->GetActorLocation().ToCompactString());
						World->GetTimerManager().ClearTimer(*InputTimer);
					}
				}), 0.02f, true);
			}

			// ging de speler zitten: na 2,5 s een screenshot, dan opstaan en halverwege nog een screenshot
			if (UEWSitComponent* Sit = Pawn->FindComponentByClass<UEWSitComponent>(); Sit && Sit->IsSeated())
			{
				TWeakObjectPtr<APlayerController> WeakPC = PC;
				TWeakObjectPtr<UEWSitComponent> WeakSit = Sit;
				auto Shot = [WeakPC, WeakSit](const TCHAR* Label)
				{
					if (APlayerController* Controller = WeakPC.Get())
					{
						const APawn* Seated = Controller->GetPawn();
						UE_LOG(LogExoworld, Display, TEXT("ew.TestInteract %s: zit=%d, root z=%.0f"), Label, WeakSit.IsValid() && WeakSit->IsSeated(),
							Seated ? Seated->GetActorLocation().Z - Seated->GetSimpleCollisionHalfHeight() : 0.f);
						Controller->ConsoleCommand(TEXT("HighResShot 1"));
					}
				};
				FTimerManager& Timers = World->GetTimerManager();
				// elke timer een eigen handle: SetTimer met een bestaande handle stopt de vorige
				FTimerHandle ShotSeated, StandUp, ShotStanding;
				Timers.SetTimer(ShotSeated, FTimerDelegate::CreateLambda([Shot]() { Shot(TEXT("zittend")); }), 2.5f, false);
				Timers.SetTimer(StandUp, FTimerDelegate::CreateLambda([WeakSit]() { if (WeakSit.IsValid()) { WeakSit->StandUp(); } }), 3.5f, false);
				Timers.SetTimer(ShotStanding, FTimerDelegate::CreateLambda([Shot]() { Shot(TEXT("opstaan")); }), 3.9f, false);

				// hoogste voet (boven de vloer) tijdens zitten en opstaan: een voet op de bank = ~45 cm
				TWeakObjectPtr<ACharacter> WeakCharacter = Cast<ACharacter>(Pawn);
				TSharedRef<float> MaxFoot = MakeShared<float>(0.f);
				TSharedRef<float> Elapsed = MakeShared<float>(0.f);
				TSharedRef<FTimerHandle> FootTimer = MakeShared<FTimerHandle>();
				Timers.SetTimer(*FootTimer, FTimerDelegate::CreateLambda([WeakCharacter, MaxFoot, Elapsed, FootTimer, World]()
				{
					*Elapsed += 0.03f;
					if (const ACharacter* Character = WeakCharacter.Get())
					{
						const float Floor = Character->GetActorLocation().Z - Character->GetSimpleCollisionHalfHeight();
						for (const TCHAR* Foot : { TEXT("foot_l"), TEXT("foot_r") })
						{
							const float Height = Character->GetMesh()->GetSocketLocation(Foot).Z - Floor;
							if (Height > 25.f)
							{
								UE_LOG(LogExoworld, Display, TEXT("ew.TestInteract: t=%.2f %s %.0f cm hoog"), *Elapsed, Foot, Height);
							}
							*MaxFoot = FMath::Max(*MaxFoot, Height);
						}
					}
					if (*Elapsed > 5.f)
					{
						UE_LOG(LogExoworld, Display, TEXT("ew.TestInteract: hoogste voet tijdens zitten/opstaan %.0f cm boven de vloer"), *MaxFoot);
						World->GetTimerManager().ClearTimer(*FootTimer);
					}
				}), 0.03f, true);
			}
			return;
		}
		FString Names;
		for (const UEWInteractableComponent* Candidate : All)
		{
			Names += FString::Printf(TEXT(" %s"), *GetNameSafe(Candidate->GetOwner()));
		}
		UE_LOG(LogExoworld, Warning, TEXT("ew.TestInteract: niets gevonden met '%s'; wel:%s"), *Args[0], *Names);
	}));

static FAutoConsoleCommandWithWorldAndArgs GEWTestPutDownCommand(
	TEXT("ew.TestPutDown"),
	TEXT("ew.TestPutDown <itempad> - stopt een stuk van het voorwerp in de inventaris en legt het neer (bijv. /Game/Exoworld/Shared/Data/Items/DA_Item_DebugBox)."),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		APlayerController* PC = World ? World->GetFirstPlayerController() : nullptr;
		APawn* Pawn = PC ? PC->GetPawn() : nullptr;
		UEWInteractorComponent* Interactor = Pawn ? Pawn->FindComponentByClass<UEWInteractorComponent>() : nullptr;
		UEWInventoryComponent* Inventory = Pawn ? Pawn->FindComponentByClass<UEWInventoryComponent>() : nullptr;
		UEWItemDefinition* Item = Args.Num() > 0 ? LoadObject<UEWItemDefinition>(nullptr, *Args[0]) : nullptr;
		if (!Interactor || !Inventory || !Item)
		{
			UE_LOG(LogExoworld, Warning, TEXT("ew.TestPutDown: geen speler, inventaris of voorwerp"));
			return;
		}
		PC->SetControlRotation(FRotator(-25.f, Pawn->GetActorRotation().Yaw + 60.f, 0.f));
		Inventory->AddItem(Item, 1);
		// even wachten tot de speler op de grond staat (bij het starten valt hij nog van het startpunt)
		TWeakObjectPtr<UEWInteractorComponent> WeakInteractor = Interactor;
		TWeakObjectPtr<UEWItemDefinition> WeakItem = Item;
		FTimerHandle Handle;
		World->GetTimerManager().SetTimer(Handle, FTimerDelegate::CreateLambda([WeakInteractor, WeakItem]()
		{
			if (WeakInteractor.IsValid() && WeakItem.IsValid())
			{
				UE_LOG(LogExoworld, Display, TEXT("ew.TestPutDown: %s, gelukt=%d"), *WeakItem->GetName(), WeakInteractor->PutDown(WeakItem.Get()));
			}
		}), 1.5f, false);
	}));
