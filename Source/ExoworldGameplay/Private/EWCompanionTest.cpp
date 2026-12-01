// Testcommando (2026-11-30): een tweede personage naast de speler, om beeld en prestaties van een metgezel te beoordelen.
// Dit is nog niet de echte metgezel: geen AI en volgt niet. Het personage is tijdelijk, komt niet in de savegame
// (AEWCharacter is geen IEWSaveable) en krijgt geen startbeurs (die hoort bij een spelercontroller).

#include "EWAppearanceComponent.h"
#include "EWCharacter.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "ExoworldCore.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "TimerManager.h"

static const FName EWCompanionTestTag(TEXT("EW_TestMetgezel"));

static FAutoConsoleCommandWithWorldAndArgs GEWTestCompanionCommand(
	TEXT("ew.TestMetgezel"),
	TEXT("ew.TestMetgezel <uiterlijk|weg> [opzij cm=90] [praat] [loop] - zet een tweede personage rechts naast de speler (zelfde klasse, ")
	TEXT("zonder AI); 'praat' = 300 s praten en glimlachen zodra het uiterlijk geladen is; 'loop' = 12 s rechtdoor lopen (bv. langs een slagboom); weg = weghalen. Een nieuw personage vervangt het vorige."),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		const APlayerController* PC = World ? World->GetFirstPlayerController() : nullptr;
		AEWCharacter* Player = PC ? Cast<AEWCharacter>(PC->GetPawn()) : nullptr;
		const UEWAppearanceComponent* PlayerLook = Player ? Player->FindComponentByClass<UEWAppearanceComponent>() : nullptr;
		if (!PlayerLook || Args.IsEmpty())
		{
			UE_LOG(LogExoworld, Warning, TEXT("ew.TestMetgezel: geen speler of geen uiterlijk opgegeven"));
			return;
		}
		const bool bRemove = Args[0] == TEXT("weg");
		const int32 Look = bRemove ? INDEX_NONE : PlayerLook->FindAppearance(FName(*Args[0]));
		if (!bRemove && Look == INDEX_NONE)
		{
			UE_LOG(LogExoworld, Warning, TEXT("ew.TestMetgezel: uiterlijk '%s' bestaat niet"), *Args[0]);
			return;
		}
		for (TActorIterator<AEWCharacter> It(World); It; ++It)
		{
			if (It->ActorHasTag(EWCompanionTestTag))
			{
				It->Destroy();
			}
		}
		if (bRemove)
		{
			UE_LOG(LogExoworld, Display, TEXT("[EW] testmetgezel weg"));
			return;
		}

		const float Side = Args.Num() > 1 && Args[1].IsNumeric() ? FCString::Atof(*Args[1]) : 90.f;
		const FTransform Where(Player->GetActorRotation(), Player->GetActorLocation() + Player->GetActorRightVector() * Side);
		AEWCharacter* Companion = World->SpawnActorDeferred<AEWCharacter>(Player->GetClass(), Where, nullptr, nullptr,
			ESpawnActorCollisionHandlingMethod::AdjustIfPossibleButAlwaysSpawn);
		if (!Companion)
		{
			UE_LOG(LogExoworld, Warning, TEXT("ew.TestMetgezel: neerzetten mislukt"));
			return;
		}
		Companion->SetFlags(RF_Transient);
		Companion->Tags.Add(EWCompanionTestTag);
		// nooit de besturing van de speler overnemen, en geen AI-controller
		Companion->AutoPossessPlayer = EAutoReceiveInput::Disabled;
		Companion->AutoPossessAI = EAutoPossessAI::Disabled;
		Companion->GetCharacterMovement()->bRunPhysicsWithNoController = true;
		if (UEWAppearanceComponent* App = Companion->FindComponentByClass<UEWAppearanceComponent>())
		{
			App->DefaultAppearance = Look;
		}
		Companion->FinishSpawning(Where);

		if (Args.Contains(TEXT("praat")))
		{
			// Het uiterlijk laadt op de achtergrond en dat duurt niet altijd even lang: elke seconde kijken of het er is
			// (2026-11-30: met een vaste wachttijd van 5 s praatte de metgezel in de meting niet).
			TSharedRef<FTimerHandle> Timer = MakeShared<FTimerHandle>();
			TSharedRef<int32> Tries = MakeShared<int32>(0);
			World->GetTimerManager().SetTimer(*Timer, FTimerDelegate::CreateWeakLambda(Companion, [Companion, Timer, Tries]()
			{
				UEWAppearanceComponent* App = Companion->FindComponentByClass<UEWAppearanceComponent>();
				const bool bReady = App && App->GetSpawnedActor();
				if (!bReady && ++*Tries < 60)
				{
					return;
				}
				// kopie: ClearTimer verwijdert deze lambda (en wat hij vasthoudt)
				FTimerHandle Handle = *Timer;
				if (bReady)
				{
					App->Talk(300.f);
					const bool bSmile = App->SetSmile(1.f);
					UE_LOG(LogExoworld, Display, TEXT("[EW] testmetgezel: praten gevraagd, glimlach %s (na %d s)"),
						bSmile ? TEXT("gezet") : TEXT("kan niet"), *Tries + 1);
				}
				else
				{
					UE_LOG(LogExoworld, Warning, TEXT("[EW] testmetgezel: uiterlijk na 60 s nog niet geladen"));
				}
				Companion->GetWorldTimerManager().ClearTimer(Handle);
			}), 1.f, true);
		}
		if (Args.Contains(TEXT("loop")))
		{
			TSharedRef<FTimerHandle> WalkTimer = MakeShared<FTimerHandle>();
			const double EndTime = World->GetTimeSeconds() + 12.0;
			World->GetTimerManager().SetTimer(*WalkTimer, FTimerDelegate::CreateWeakLambda(Companion, [Companion, WalkTimer, EndTime]()
			{
				if (Companion->GetWorld()->GetTimeSeconds() < EndTime)
				{
					Companion->AddMovementInput(Companion->GetActorForwardVector(), 1.f, true);
					return;
				}
				UE_LOG(LogExoworld, Display, TEXT("[EW] testmetgezel klaar met lopen op %s"), *Companion->GetActorLocation().ToCompactString());
				// kopie: ClearTimer verwijdert deze lambda (en wat hij vasthoudt)
				FTimerHandle Handle = *WalkTimer;
				Companion->GetWorldTimerManager().ClearTimer(Handle);
			}), 0.01f, true);
		}
		UE_LOG(LogExoworld, Display, TEXT("[EW] testmetgezel %s op %s (speler op %s)"), *Args[0],
			*Companion->GetActorLocation().ToCompactString(), *Player->GetActorLocation().ToCompactString());
	}));
