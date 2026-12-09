#include "EWTalkComponent.h"

#include "EngineUtils.h"
#include "EWCharacter.h"
#include "EWConversationData.h"
#include "EWDailyRoutineComponent.h"
#include "EWGameplayTags.h"
#include "EWInventoryComponent.h"
#include "EWItemDefinition.h"
#include "EWInteractableComponent.h"
#include "EWSitComponent.h"
#include "EWSubtitleSubsystem.h"
#include "ExoworldCore.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"

namespace
{
	/** Groeten: zo vaak kijken of de speler in de buurt is (s). */
	constexpr float GreetCheckInterval = 0.25f;
	/** Sneller dan dit (cm/s) = de NPC loopt; dan niet draaien (de beweging stuurt de richting). */
	constexpr float StandStillSpeed = 20.f;
}

UEWTalkComponent::UEWTalkComponent()
{
	PrimaryComponentTick.bCanEverTick = true;
	PrimaryComponentTick.bStartWithTickEnabled = false;
}

const FEWTalkProfile* UEWTalkComponent::FindProfile() const
{
	return TalkProfile.IsNone() ? nullptr : FEWConversationData::Get().FindProfile(TalkProfile);
}

void UEWTalkComponent::BeginPlay()
{
	Super::BeginPlay();

	AActor* Owner = GetOwner();
	const FEWTalkProfile* Profile = FindProfile();
	if (!Owner || !Profile)
	{
		if (!TalkProfile.IsNone())
		{
			UE_LOG(LogExoworld, Warning, TEXT("%s: gespreksprofiel '%s' niet in %s"), *GetNameSafe(Owner), *TalkProfile.ToString(),
				*FEWConversationData::GetFilePath());
		}
		return;
	}

	// de interactie via het gewone systeem: prompt "[E]  Praten Poortwachter"
	Interactable = NewObject<UEWInteractableComponent>(Owner, TEXT("TalkInteract"));
	Interactable->InteractionType = EWTags::Interaction_Talk;
	Interactable->ObjectName = Profile->Name;
	Interactable->ActionText = Profile->Action;
	Interactable->InteractionRange = InteractionRange;
	Interactable->bApproachFromAnySide = true;
	Interactable->SetupAttachment(Owner->GetRootComponent());
	Interactable->SetRelativeLocation(FVector(0.f, 0.f, PromptHeight));
	Owner->AddInstanceComponent(Interactable);
	Interactable->RegisterComponent();
	Interactable->OnInteracted.AddUniqueDynamic(this, &UEWTalkComponent::HandleInteracted);

	if (Profile->GreetRadius > 0.f)
	{
		SetComponentTickInterval(GreetCheckInterval);
		SetComponentTickEnabled(true);
	}
}

void UEWTalkComponent::HandleInteracted(UEWInteractableComponent* Source, AActor* Instigator)
{
	Talk(Instigator);
}

bool UEWTalkComponent::Talk(AActor* Listener)
{
	const FEWTalkProfile* Profile = FindProfile();
	if (!Profile || !SayFrom(Profile->Talk, TalkCounter, Listener, true))
	{
		return false;
	}
	// net gepraat: niet meteen daarna ook nog groeten
	LastGreetTime = GetWorld()->GetTimeSeconds();
	bGreetArmed = false;
	return true;
}

bool UEWTalkComponent::Greet(AActor* Listener)
{
	const FEWTalkProfile* Profile = FindProfile();
	if (!Profile || !SayFrom(Profile->Greet, GreetCounter, Listener, false))
	{
		return false;
	}
	LastGreetTime = GetWorld()->GetTimeSeconds();
	bGreetArmed = false;
	return true;
}

bool UEWTalkComponent::SayFrom(const TArray<FEWTalkLine>& Lines, int32& RotateCounter, AActor* Listener, bool bInterrupt)
{
	const int32 Index = FEWConversationData::PickLine(Lines, this, RotateCounter);
	if (!Lines.IsValidIndex(Index))
	{
		return false;
	}
	const FEWTalkLine& Line = Lines[Index];
	const FEWTalkProfile* Profile = FindProfile();
	const FText Speaker = Profile ? Profile->Name : FText::GetEmpty();

	// betalen (2026-11-27, tol): stuivers uit de beurs van de luisteraar; te weinig -> weigering, geen feit
	if (Line.Cost > 0)
	{
		const AEWCharacter* Payer = Cast<AEWCharacter>(Listener);
		UEWInventoryComponent* Inv = Payer ? Payer->GetInventory() : nullptr;
		UEWItemDefinition* Coin = LoadObject<UEWItemDefinition>(nullptr, TEXT("/Game/Exoworld/Shared/Data/Items/DA_Item_Stuiver.DA_Item_Stuiver"));
		if (!Inv || !Coin || Inv->CountItem(Coin) < Line.Cost)
		{
			if (UEWSubtitleSubsystem* Subtitles = UEWSubtitleSubsystem::Get(this))
			{
				Subtitles->ShowLine(Speaker, Line.NoMoney.IsEmpty() ? NSLOCTEXT("Exoworld", "TalkNoMoney", "Daar hebt gij niet genoeg geld voor.") : Line.NoMoney, 0.f, bInterrupt);
			}
			if (Listener)
			{
				StartFacing(Listener, 3.f);
			}
			return true;
		}
		Inv->RemoveItem(Coin, Line.Cost);
		UE_LOG(LogExoworld, Display, TEXT("[EW] %s: %d stuiver betaald (over: %d)"), *Speaker.ToString(), Line.Cost, Inv->CountItem(Coin));
	}

	if (UEWSubtitleSubsystem* Subtitles = UEWSubtitleSubsystem::Get(this))
	{
		Subtitles->ShowLine(Speaker, Line.Text, 0.f, bInterrupt);
	}
	else
	{
		UE_LOG(LogExoworld, Display, TEXT("%s: %s"), *Speaker.ToString(), *Line.Text.ToString());
	}
	FEWConversationData::ApplyLineFact(Line, this);

	// voorwerp geven (2026-12-09, HQ01: het touw zit echt in je tas, T6)
	if (!Line.GiveItem.IsNone() && Line.GiveCount > 0)
	{
		const AEWCharacter* Receiver = Cast<AEWCharacter>(Listener);
		UEWInventoryComponent* Inv = Receiver ? Receiver->GetInventory() : nullptr;
		const FString ItemPath = FString::Printf(TEXT("/Game/Exoworld/Shared/Data/Items/DA_Item_%s.DA_Item_%s"), *Line.GiveItem.ToString(), *Line.GiveItem.ToString());
		UEWItemDefinition* Item = LoadObject<UEWItemDefinition>(nullptr, *ItemPath);
		if (Inv && Item)
		{
			Inv->AddItem(Item, Line.GiveCount);
			UE_LOG(LogExoworld, Display, TEXT("[EW] %s geeft %d x %s"), *Speaker.ToString(), Line.GiveCount, *Item->DisplayName.ToString());
		}
		else
		{
			UE_LOG(LogExoworld, Warning, TEXT("[EW] %s: kan %s niet geven (%s)"), *Speaker.ToString(), *Line.GiveItem.ToString(), Item ? TEXT("geen tas") : TEXT("voorwerp ontbreekt"));
		}
	}

	if (Listener)
	{
		StartFacing(Listener, FMath::Clamp(UEWSubtitleSubsystem::ComputeDuration(Line.Text), 2.f, 4.f));
	}
	return true;
}

void UEWTalkComponent::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
	Super::TickComponent(DeltaTime, TickType, ThisTickFunction);

	UpdateFacing(DeltaTime);

	GreetCheckTimer -= DeltaTime;
	if (GreetCheckTimer <= 0.f)
	{
		GreetCheckTimer = GreetCheckInterval;
		UpdateGreeting();
	}
}

void UEWTalkComponent::UpdateGreeting()
{
	const FEWTalkProfile* Profile = FindProfile();
	if (!Profile || Profile->GreetRadius <= 0.f || Profile->Greet.IsEmpty())
	{
		return;
	}
	const APlayerController* PC = GetWorld()->GetFirstPlayerController();
	APawn* Player = PC ? PC->GetPawn() : nullptr;
	const AActor* Owner = GetOwner();
	if (!Player || !Owner || Player == Owner)
	{
		return;
	}

	const bool bInside = FVector::DistSquared(Player->GetActorLocation(), Owner->GetActorLocation()) <= FMath::Square(Profile->GreetRadius);
	if (!bInside)
	{
		bGreetArmed = true;
		return;
	}
	if (!bGreetArmed || GetWorld()->GetTimeSeconds() - LastGreetTime < Profile->GreetCooldown)
	{
		return;
	}
	if (const UEWDailyRoutineComponent* Routine = Owner->FindComponentByClass<UEWDailyRoutineComponent>())
	{
		if (Routine->IsOffWorld())
		{
			return;
		}
		if (!Profile->GreetActivity.IsNone() && (!Routine->HasArrived() || Routine->GetActivity() != Profile->GreetActivity))
		{
			return;
		}
	}
	else if (!Profile->GreetActivity.IsNone())
	{
		return;
	}
	Greet(Player);
}

bool UEWTalkComponent::CanTurn() const
{
	const AActor* Owner = GetOwner();
	if (!Owner || Owner->GetVelocity().SizeSquared2D() > FMath::Square(StandStillSpeed))
	{
		return false;
	}
	const AEWCharacter* Character = Cast<AEWCharacter>(Owner);
	return !(Character && Character->GetSit() && Character->GetSit()->IsSeated());
}

int32 UEWTalkComponent::GetRoutineStop() const
{
	const UEWDailyRoutineComponent* Routine = GetOwner() ? GetOwner()->FindComponentByClass<UEWDailyRoutineComponent>() : nullptr;
	return Routine ? Routine->GetActiveStop() : INDEX_NONE;
}

void UEWTalkComponent::StartFacing(AActor* Listener, float Seconds)
{
	if (!Listener || Listener == GetOwner() || !CanTurn())
	{
		return;
	}
	if (Facing == EFacing::None)
	{
		// richting van daarvoor onthouden (zo had het dagritme hem neergezet)
		ReturnYaw = GetOwner()->GetActorRotation().Yaw;
		FaceStop = GetRoutineStop();
	}
	Facing = EFacing::Facing;
	FaceTarget = Listener;
	FaceTimeLeft = Seconds;
	// elke frame, voor een vloeiende draai
	SetComponentTickInterval(0.f);
	SetComponentTickEnabled(true);
}

void UEWTalkComponent::StopFacing()
{
	Facing = EFacing::None;
	FaceTarget = nullptr;
	const FEWTalkProfile* Profile = FindProfile();
	const bool bGreets = Profile && Profile->GreetRadius > 0.f;
	SetComponentTickInterval(GreetCheckInterval);
	SetComponentTickEnabled(bGreets);
}

void UEWTalkComponent::UpdateFacing(float DeltaTime)
{
	if (Facing == EFacing::None)
	{
		return;
	}
	AActor* Owner = GetOwner();
	// het dagritme gaat voor: loopt hij weer, zit hij, of is zijn stop gewisseld, dan niet (terug)draaien
	if (!Owner || !CanTurn() || GetRoutineStop() != FaceStop)
	{
		StopFacing();
		return;
	}

	float TargetYaw = ReturnYaw;
	if (Facing == EFacing::Facing)
	{
		FaceTimeLeft -= DeltaTime;
		const AActor* Target = FaceTarget.Get();
		const FVector ToTarget = Target ? (Target->GetActorLocation() - Owner->GetActorLocation()).GetSafeNormal2D() : FVector::ZeroVector;
		if (!ToTarget.IsNearlyZero())
		{
			TargetYaw = ToTarget.Rotation().Yaw;
		}
		if (FaceTimeLeft <= 0.f || !Target)
		{
			Facing = EFacing::Returning;
			TargetYaw = ReturnYaw;
		}
	}

	const float Yaw = Owner->GetActorRotation().Yaw;
	const float Delta = FMath::FindDeltaAngleDegrees(Yaw, TargetYaw);
	// zacht inzetten en uitlopen, begrensd op TurnSpeed
	const float MaxStep = TurnSpeed * DeltaTime;
	const float Step = FMath::Clamp(Delta * FMath::Min(1.f, 6.f * DeltaTime), -MaxStep, MaxStep);
	Owner->SetActorRotation(FRotator(0.f, Yaw + Step, 0.f));

	if (Facing == EFacing::Returning && FMath::Abs(Delta) < 1.f)
	{
		Owner->SetActorRotation(FRotator(0.f, ReturnYaw, 0.f));
		StopFacing();
	}
}

static FAutoConsoleCommandWithWorldAndArgs GEWTalkCommand(
	TEXT("ew.Talk"),
	TEXT("ew.Talk <profiel> - laat de eerste NPC met dit gespreksprofiel praten alsof de speler met hem praat."),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		if (!World || Args.Num() == 0)
		{
			UE_LOG(LogExoworld, Warning, TEXT("ew.Talk: geef een profiel, bijv. ew.Talk Poortwachter_Dijkpoort"));
			return;
		}
		const FName Profile(*Args[0]);
		const APlayerController* PC = World->GetFirstPlayerController();
		APawn* Player = PC ? PC->GetPawn() : nullptr;
		for (TActorIterator<AActor> It(World); It; ++It)
		{
			UEWTalkComponent* Talk = It->FindComponentByClass<UEWTalkComponent>();
			if (Talk && Talk->TalkProfile == Profile)
			{
				const bool bSaid = Talk->Talk(Player);
				UE_LOG(LogExoworld, Display, TEXT("ew.Talk: %s (%s)%s"), *It->GetActorNameOrLabel(), *Args[0], bSaid ? TEXT("") : TEXT(" - niets te zeggen"));
				return;
			}
		}
		UE_LOG(LogExoworld, Warning, TEXT("ew.Talk: geen NPC met profiel '%s'"), *Args[0]);
	}));

/**
 * ew.Approach <profiel> [afstand_cm] (2026-12-09, speeltest met echte invoer): zet de speler afstand_cm (standaard 150)
 * voor de NPC met dit gespreksprofiel, met lichaam en camera naar hem toe, zodat `ew.Key E` het gesprek via focus en
 * prompt start zoals bij een speler. Logt hoe ver de speler verplaatst werd (het lopen zelf doet de looproute).
 */
static FAutoConsoleCommandWithWorldAndArgs GEWApproachCommand(
	TEXT("ew.Approach"),
	TEXT("ew.Approach <profiel> [afstand_cm] - zet de speler voor de NPC met dit gespreksprofiel, naar hem kijkend."),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		APlayerController* PC = World ? World->GetFirstPlayerController() : nullptr;
		APawn* Player = PC ? PC->GetPawn() : nullptr;
		if (!Player || Args.Num() == 0)
		{
			UE_LOG(LogExoworld, Warning, TEXT("ew.Approach: geen speler of geen profiel"));
			return;
		}
		const FName Profile(*Args[0]);
		const float Dist = Args.Num() > 1 ? FCString::Atof(*Args[1]) : 150.f;
		for (TActorIterator<AActor> It(World); It; ++It)
		{
			const UEWTalkComponent* Talk = It->FindComponentByClass<UEWTalkComponent>();
			if (!Talk || Talk->TalkProfile != Profile)
			{
				continue;
			}
			const FVector Npc = It->GetActorLocation();
			const FVector From = Player->GetActorLocation();
			// voor de NPC: eerst in zijn kijkrichting (een NPC kijkt naar zijn bezoekers), dan vanaf de speler, dan opzij en
			// achter; de eerste plek met vrij zicht op zijn prompt en zonder muur ertussen (zoals een speler een stap opzij
			// doet). Speeltest 2026-12-09: vanaf de kant van de speler of recht voor Gerlach stond je achter een muurhoek.
			const FVector Fwd = It->GetActorForwardVector().GetSafeNormal2D();
			const FVector ToPlayer = (From - Npc).GetSafeNormal2D();
			const FVector Right = FVector::CrossProduct(FVector::UpVector, Fwd);
			const FVector Tries[] = { Fwd, ToPlayer, Right, -Right, -Fwd };
			const FVector Prompt = Npc + FVector(0.f, 0.f, 60.f);
			FCollisionQueryParams Q(SCENE_QUERY_STAT(EWApproach), false, Player);
			Q.AddIgnoredActor(*It);
			FVector Dir = Fwd.IsNearlyZero() ? ToPlayer : Fwd;
			int32 Choice = -1;
			for (int32 i = 0; i < UE_ARRAY_COUNT(Tries); ++i)
			{
				if (Tries[i].IsNearlyZero())
				{
					continue;
				}
				const FVector Eye(Npc.X + Tries[i].X * Dist, Npc.Y + Tries[i].Y * Dist, Npc.Z + 60.f);
				FHitResult Hit;
				// vrij zicht van de plek (ooghoogte) en van iets erachter (de camera staat achter de speler)
				if (!World->LineTraceSingleByChannel(Hit, Eye, Prompt, ECC_Visibility, Q) &&
				    !World->LineTraceSingleByChannel(Hit, Eye + Tries[i] * 200.f + FVector(0.f, 0.f, 60.f), Prompt, ECC_Visibility, Q))
				{
					Dir = Tries[i];
					Choice = i;
					break;
				}
			}
			const FVector Spot(Npc.X + Dir.X * Dist, Npc.Y + Dir.Y * Dist, FMath::Max(From.Z, Npc.Z));
			const FRotator Face(0.f, (-Dir).Rotation().Yaw, 0.f);
			Player->TeleportTo(Spot, Face);
			PC->SetControlRotation(FRotator(-8.f, Face.Yaw, 0.f));
			UE_LOG(LogExoworld, Display, TEXT("[EW] ew.Approach %s: speler %.1f m verplaatst (van %.0f %.0f), staat %.1f m voor %s op %.0f %.0f (kant %d%s)"),
				*Args[0], FVector::Dist2D(From, Spot) / 100.f, From.X, From.Y, Dist / 100.f, *It->GetActorNameOrLabel(), Npc.X, Npc.Y,
				Choice, Choice < 0 ? TEXT(", GEEN vrij zicht") : TEXT(""));
			return;
		}
		UE_LOG(LogExoworld, Warning, TEXT("ew.Approach: geen NPC met profiel '%s'"), *Args[0]);
	}));
