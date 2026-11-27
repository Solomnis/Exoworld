// Honger en kou van de speler (2026-11-28, roadmap "Verfijnen": "Cold/Hunger van de speler laten oplopen zodat
// warmen/eten iets doet"). Alleen voor de speler; NPC's hebben hun eigen behoeften (UEWFeelingsComponent).
//  - Honger: 0 -> 100 in 16 speluren (speltijd uit UEWTimeWeatherSubsystem). Eten uit de pot: -40 (AEWHearth).
//  - Kou: buiten 's nachts en in de regen erbij, binnen (dak boven het hoofd) of binnen 3 m van een actor met tag
//    EW_Warmte (haard, vuurkorf) eraf. Warmen bij de haard: -50.
//  - Effect: boven 60 trager uithoudingsvermogen-herstel (UpdateStamina); af en toe een gedachte als ondertitel.
#include "EWCharacter.h"

#include "AbilitySystemComponent.h"
#include "EWAbilitySystemComponent.h"
#include "EWAttributeSet.h"
#include "EWSubtitleSubsystem.h"
#include "EWTimeWeatherSubsystem.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "HAL/IConsoleManager.h"
#include "GameFramework/PlayerController.h"

#define LOCTEXT_NAMESPACE "Exoworld"

static TAutoConsoleVariable<float> CVarEWNeedsRate(TEXT("ew.NeedsRate"), 1.f,
	TEXT("Snelheid waarmee honger en kou van de speler oplopen (1 = normaal, 0 = uit)."));

void AEWCharacter::UpdateNeeds(float DeltaSeconds)
{
	if (!IsPlayerControlled() || !AbilitySystem || !Attributes)
	{
		return;
	}
	NeedsCheck -= DeltaSeconds;
	if (NeedsCheck > 0.f)
	{
		return;
	}
	const float Step = 1.f - NeedsCheck;                 // ~1 s per stap
	NeedsCheck = 1.f;
	UWorld* World = GetWorld();
	const UEWTimeWeatherSubsystem* TW = World ? World->GetSubsystem<UEWTimeWeatherSubsystem>() : nullptr;
	const float GameHours = (TW ? TW->GetTimeScale() : 1.f) * Step / 3600.f * CVarEWNeedsRate.GetValueOnGameThread();

	// dak boven het hoofd: lijn 8 m omhoog
	FHitResult Hit;
	FCollisionQueryParams Q(SCENE_QUERY_STAT(EWNeedsRoof), false, this);
	bUnderRoof = World->LineTraceSingleByChannel(Hit, GetActorLocation(), GetActorLocation() + FVector(0, 0, 800), ECC_Visibility, Q);
	bool bNearFire = false;
	for (TActorIterator<AActor> It(World); It && !bNearFire; ++It)
	{
		bNearFire = It->ActorHasTag(TEXT("EW_Warmte")) && FVector::DistSquared(It->GetActorLocation(), GetActorLocation()) < 300.f * 300.f;
	}

	const float Night = TW && TW->IsNight() ? 1.f : 0.f;
	const float Rain = TW ? TW->GetRain() : 0.f;
	const float ColdPerHour = (bNearFire || bUnderRoof) ? (bNearFire ? -60.f : -15.f) : (8.f * Night + 30.f * Rain - 5.f * (1.f - Night));
	const float Hunger = FMath::Clamp(Attributes->GetHunger() + 100.f / 16.f * GameHours, 0.f, 100.f);
	const float Cold = FMath::Clamp(Attributes->GetCold() + ColdPerHour * GameHours, 0.f, 100.f);
	AbilitySystem->SetNumericAttributeBase(UEWAttributeSet::GetHungerAttribute(), Hunger);
	AbilitySystem->SetNumericAttributeBase(UEWAttributeSet::GetColdAttribute(), Cold);

	// gedachte, hooguit eens per 90 s echte tijd
	const double Now = World->GetTimeSeconds();
	if ((Hunger > 70.f || Cold > 70.f) && Now - NeedsLastSay > 90.0)
	{
		NeedsLastSay = Now;
		const FText Line = Hunger >= Cold ? LOCTEXT("NeedHunger", "Ik heb honger. Ergens een kom stoofpot of een brood halen.")
		                                  : LOCTEXT("NeedCold", "Brr, het is koud. Even bij een vuur warmen.");
		if (UEWSubtitleSubsystem* Subtitles = UEWSubtitleSubsystem::Get(this))
		{
			Subtitles->ShowLine(FText::GetEmpty(), Line);
		}
	}
}

// ew.Needs: honger/kou van de speler in het log (en zetten: ew.Needs <honger> <kou>)
static FAutoConsoleCommandWithWorldAndArgs GEWNeedsCommand(
	TEXT("ew.Needs"),
	TEXT("ew.Needs [honger kou] - toon (of zet) honger en kou van de speler."),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		APlayerController* PC = World ? World->GetFirstPlayerController() : nullptr;
		AEWCharacter* C = PC ? Cast<AEWCharacter>(PC->GetPawn()) : nullptr;
		UAbilitySystemComponent* ASC = C ? C->GetAbilitySystemComponent() : nullptr;
		if (!ASC || !C->GetAttributes())
		{
			return;
		}
		if (Args.Num() >= 2)
		{
			ASC->SetNumericAttributeBase(UEWAttributeSet::GetHungerAttribute(), FCString::Atof(*Args[0]));
			ASC->SetNumericAttributeBase(UEWAttributeSet::GetColdAttribute(), FCString::Atof(*Args[1]));
		}
		UE_LOG(LogTemp, Display, TEXT("[EW] Needs: honger %.1f, kou %.1f, uithouding %.0f"), C->GetAttributes()->GetHunger(),
			C->GetAttributes()->GetCold(), C->GetAttributes()->GetStamina());
	}));

#undef LOCTEXT_NAMESPACE
