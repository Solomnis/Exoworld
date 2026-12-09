#include "EWQuestSubsystem.h"
#include "Dom/JsonObject.h"
#include "Dom/JsonValue.h"
#include "Engine/Engine.h"
#include "Engine/GameInstance.h"
#include "Engine/World.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/PlayerController.h"
#include "Camera/PlayerCameraManager.h"
#include "TimerManager.h"
#include "EngineUtils.h"
#include "Components/CapsuleComponent.h"
#include "GameFramework/Character.h"
#include "EWSaveSubsystem.h"
#include "EWSubtitleSubsystem.h"
#include "ExoworldCore.h"
#include "HAL/IConsoleManager.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"

namespace
{
	FString QuestFile() { return FPaths::Combine(FPaths::ProjectConfigDir(), TEXT("EWQuests.json")); }
}

UEWQuestSubsystem* UEWQuestSubsystem::Get(const UObject* WorldContext)
{
	const UWorld* World = GEngine ? GEngine->GetWorldFromContextObject(WorldContext, EGetWorldErrorMode::ReturnNull) : nullptr;
	const UGameInstance* GameInstance = World ? World->GetGameInstance() : nullptr;
	return GameInstance ? GameInstance->GetSubsystem<UEWQuestSubsystem>() : nullptr;
}

void UEWQuestSubsystem::Initialize(FSubsystemCollectionBase& Collection)
{
	Super::Initialize(Collection);
	UEWSaveSubsystem* Saves = Collection.InitializeDependency<UEWSaveSubsystem>();
	if (Saves)
	{
		FactHandle = Saves->OnFactChanged.AddUObject(this, &UEWQuestSubsystem::HandleFactChanged);
	}
	Reload();
	HintTicker = FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateUObject(this, &UEWQuestSubsystem::TickHints), 1.f);
}

void UEWQuestSubsystem::Deinitialize()
{
	FTSTicker::GetCoreTicker().RemoveTicker(HintTicker);
	if (UEWSaveSubsystem* Saves = GetGameInstance() ? GetGameInstance()->GetSubsystem<UEWSaveSubsystem>() : nullptr)
	{
		Saves->OnFactChanged.Remove(FactHandle);
	}
	Super::Deinitialize();
}

bool UEWQuestSubsystem::ParseQuests(const FString& Json, TArray<FEWQuestDef>& Out, FString& Error)
{
	Out.Reset();
	TSharedPtr<FJsonObject> Root;
	if (!FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Json), Root) || !Root.IsValid())
	{
		Error = TEXT("geen geldige JSON");
		return false;
	}
	const TArray<TSharedPtr<FJsonValue>>* QuestValues = nullptr;
	if (!Root->TryGetArrayField(TEXT("quests"), QuestValues))
	{
		Error = TEXT("veld 'quests' ontbreekt");
		return false;
	}
	for (const TSharedPtr<FJsonValue>& QV : *QuestValues)
	{
		const TSharedPtr<FJsonObject> Q = QV->AsObject();
		if (!Q.IsValid()) { continue; }
		FEWQuestDef Def;
		Def.Id = FName(Q->GetStringField(TEXT("id")));
		Q->TryGetStringField(TEXT("titel"), Def.Title);
		FString StartFact;
		if (Q->TryGetStringField(TEXT("start_feit"), StartFact)) { Def.StartFact = FName(StartFact); }
		Q->TryGetNumberField(TEXT("start_waarde"), Def.StartValue);
		Q->TryGetNumberField(TEXT("hulp_na_s"), Def.HintAfterSeconds);
		Q->TryGetNumberField(TEXT("ophalen_na_s"), Def.FetchAfterSeconds);
		const TArray<TSharedPtr<FJsonValue>>* StepValues = nullptr;
		if (Def.Id.IsNone() || !Q->TryGetArrayField(TEXT("stappen"), StepValues) || StepValues->Num() == 0)
		{
			Error = FString::Printf(TEXT("quest '%s' zonder id of stappen"), *Def.Id.ToString());
			return false;
		}
		for (const TSharedPtr<FJsonValue>& SV : *StepValues)
		{
			const TSharedPtr<FJsonObject> S = SV->AsObject();
			if (!S.IsValid()) { continue; }
			FEWQuestStep Step;
			Step.Id = FName(S->GetStringField(TEXT("id")));
			S->TryGetStringField(TEXT("doel"), Step.Goal);
			FString Fact;
			if (!S->TryGetStringField(TEXT("feit"), Fact) || Fact.IsEmpty())
			{
				Error = FString::Printf(TEXT("%s stap '%s' zonder feit"), *Def.Id.ToString(), *Step.Id.ToString());
				return false;
			}
			Step.Fact = FName(Fact);
			S->TryGetNumberField(TEXT("waarde"), Step.Value);
			S->TryGetStringField(TEXT("hulp"), Step.Hint);
			S->TryGetStringField(TEXT("hulp_spreker"), Step.HintSpeaker);
			const TArray<TSharedPtr<FJsonValue>>* Where = nullptr;
			if (S->TryGetArrayField(TEXT("ophalen"), Where) && Where->Num() >= 3)
			{
				Step.FetchLocation = FVector((*Where)[0]->AsNumber(), (*Where)[1]->AsNumber(), (*Where)[2]->AsNumber());
				Step.FetchYaw = Where->Num() > 3 ? float((*Where)[3]->AsNumber()) : 0.f;
			}
			S->TryGetStringField(TEXT("ophalen_zin"), Step.FetchLine);
			S->TryGetStringField(TEXT("ophalen_spreker"), Step.FetchSpeaker);
			FString FetchNpc;
			if (S->TryGetStringField(TEXT("ophalen_npc"), FetchNpc)) { Step.FetchNpc = FName(*FetchNpc); }
			Def.Steps.Add(Step);
		}
		Out.Add(MoveTemp(Def));
	}
	return true;
}

int32 UEWQuestSubsystem::EvaluateStep(const FEWQuestDef& Quest, TFunctionRef<int32(FName)> GetFact)
{
	if (!Quest.StartFact.IsNone() && GetFact(Quest.StartFact) < Quest.StartValue)
	{
		return 0;
	}
	for (int32 i = 0; i < Quest.Steps.Num(); ++i)
	{
		if (GetFact(Quest.Steps[i].Fact) < Quest.Steps[i].Value)
		{
			return i + 1;
		}
	}
	return Quest.Steps.Num() + 1;
}

FName UEWQuestSubsystem::StepFactName(FName Quest)
{
	return FName(*(Quest.ToString() + TEXT(".Stap")));
}

const FEWQuestDef* UEWQuestSubsystem::FindQuest(FName Quest) const
{
	return Quests.FindByPredicate([Quest](const FEWQuestDef& Q) { return Q.Id == Quest; });
}

int32 UEWQuestSubsystem::GetStep(FName Quest) const
{
	const FEWQuestDef* Def = FindQuest(Quest);
	const UEWSaveSubsystem* Saves = GetGameInstance() ? GetGameInstance()->GetSubsystem<UEWSaveSubsystem>() : nullptr;
	if (!Def || !Saves) { return 0; }
	return EvaluateStep(*Def, [Saves](FName F) { return Saves->GetFact(F); });
}

bool UEWQuestSubsystem::IsComplete(FName Quest) const
{
	const FEWQuestDef* Def = FindQuest(Quest);
	return Def && GetStep(Quest) > Def->Steps.Num();
}

FString UEWQuestSubsystem::GetCurrentGoal(FName Quest) const
{
	const FEWQuestDef* Def = FindQuest(Quest);
	const int32 Step = GetStep(Quest);
	return (Def && Step >= 1 && Step <= Def->Steps.Num()) ? Def->Steps[Step - 1].Goal : FString();
}

void UEWQuestSubsystem::Refresh()
{
	UEWSaveSubsystem* Saves = GetGameInstance() ? GetGameInstance()->GetSubsystem<UEWSaveSubsystem>() : nullptr;
	if (!Saves || bRefreshing) { return; }
	TGuardValue<bool> Guard(bRefreshing, true);
	for (const FEWQuestDef& Q : Quests)
	{
		const int32 Step = EvaluateStep(Q, [Saves](FName F) { return Saves->GetFact(F); });
		const FName StepFact = StepFactName(Q.Id);
		if (Saves->GetFact(StepFact) != Step)
		{
			Saves->SetFact(StepFact, Step);
			UE_LOG(LogExoworld, Display, TEXT("[EW] quest %s: stap %d/%d %s"), *Q.Id.ToString(), Step, Q.Steps.Num(),
				Step > Q.Steps.Num() ? TEXT("(klaar)") : *GetCurrentGoal(Q.Id));
			OnQuestStep.Broadcast(Q.Id, Step);
			TimeInStep.Add(Q.Id, 0.f);
			TimeAway.Add(Q.Id, 0.f);
			// quest klaar: meteen opslaan (QUESTS/HQ01 S6 "stand niet kwijt na laden"); alleen in een speelwereld
			const UWorld* World = GetGameInstance() ? GetGameInstance()->GetWorld() : nullptr;
			if (Step > Q.Steps.Num() && World && World->IsGameWorld())
			{
				Saves->SaveToSlot(UEWSaveSubsystem::QuickSlot);
				UE_LOG(LogExoworld, Display, TEXT("[EW] quest %s klaar: opgeslagen in '%s'"), *Q.Id.ToString(), *UEWSaveSubsystem::QuickSlot);
			}
		}
	}
}

static TAutoConsoleVariable<float> CVarEWQuestFetchSeconds(TEXT("ew.QuestFetchSeconds"), 0.f,
	TEXT("Overschrijft ophalen_na_s van alle quests (0 = waarde uit Config/EWQuests.json). Voor tests."));
// binnen deze afstand van de ophaalplek is de speler niet "weg" (hij treuzelt alleen: de hulpzin is genoeg)
static constexpr float FetchMinDistance = 4000.f;

static TAutoConsoleVariable<float> CVarEWQuestHintSeconds(TEXT("ew.QuestHintSeconds"), 0.f,
	TEXT("Overschrijft hulp_na_s van alle quests (0 = waarde uit Config/EWQuests.json). Voor tests."));

bool UEWQuestSubsystem::TickHints(float DeltaSeconds)
{
	const UWorld* World = GetGameInstance() ? GetGameInstance()->GetWorld() : nullptr;
	if (!World || !World->IsGameWorld() || World->IsPaused())
	{
		return true;
	}
	const double Now = World->GetTimeSeconds();
	const float Elapsed = (LastHintTick < 0.0 || Now < LastHintTick) ? 0.f : float(Now - LastHintTick);   // nieuwe kaart: opnieuw
	LastHintTick = Now;
	TickFetchedNpc(const_cast<UWorld*>(World));
	for (const FEWQuestDef& Q : Quests)
	{
		const float After = CVarEWQuestHintSeconds.GetValueOnGameThread() > 0.f ? CVarEWQuestHintSeconds.GetValueOnGameThread() : Q.HintAfterSeconds;
		const int32 Step = GetStep(Q.Id);
		// "Berend haalt je op" (QUESTS HQ01 Falen, T7): lang geen voortgang en ver van de plek van de stap
		const float FetchAfter = CVarEWQuestFetchSeconds.GetValueOnGameThread() > 0.f ? CVarEWQuestFetchSeconds.GetValueOnGameThread() : Q.FetchAfterSeconds;
		if (FetchAfter > 0.f && Step >= 1 && Step <= Q.Steps.Num() && !Q.Steps[Step - 1].FetchLocation.IsZero())
		{
			float& Away = TimeAway.FindOrAdd(Q.Id);
			Away += Elapsed;
			if (Away >= FetchAfter)
			{
				Away = 0.f;
				FetchPlayer(const_cast<UWorld*>(World), Q, Step);
			}
		}
		if (After <= 0.f || Step < 1 || Step > Q.Steps.Num() || Q.Steps[Step - 1].Hint.IsEmpty())
		{
			continue;
		}
		float& T = TimeInStep.FindOrAdd(Q.Id);
		T += Elapsed;
		if (T >= After)
		{
			T = 0.f;   // na een hulpzin opnieuw wachten
			const FEWQuestStep& S = Q.Steps[Step - 1];
			if (UEWSubtitleSubsystem* Subs = UEWSubtitleSubsystem::Get(World))
			{
				Subs->ShowLine(FText::FromString(S.HintSpeaker), FText::FromString(S.Hint), 6.f, false);
			}
			UE_LOG(LogExoworld, Display, TEXT("[EW] quest %s: hulp bij stap %d: %s"), *Q.Id.ToString(), Step, *S.Hint);
		}
	}
	return true;
}

void UEWQuestSubsystem::FetchPlayer(UWorld* World, const FEWQuestDef& Quest, int32 Step)
{
	APlayerController* PC = World->GetFirstPlayerController();
	APawn* Pawn = PC ? PC->GetPawn() : nullptr;
	const FEWQuestStep& S = Quest.Steps[Step - 1];
	if (!Pawn || PC->IsMoveInputIgnored())        // in gesprek, op de schuit, zittend: niet nu
	{
		return;
	}
	const float Dist = FVector::Dist2D(Pawn->GetActorLocation(), S.FetchLocation);
	if (Dist < FetchMinDistance)
	{
		UE_LOG(LogExoworld, Display, TEXT("[EW] quest %s: ophalen bij stap %d overgeslagen (%.0f m van de plek)"), *Quest.Id.ToString(), Step, Dist / 100.f);
		return;
	}
	UE_LOG(LogExoworld, Display, TEXT("[EW] quest %s: ophalen bij stap %d: speler %.0f m weg, naar %s"), *Quest.Id.ToString(), Step,
		Dist / 100.f, *S.FetchLocation.ToCompactString());
	if (PC->PlayerCameraManager)
	{
		PC->PlayerCameraManager->StartCameraFade(0.f, 1.f, 0.8f, FLinearColor::Black, false, true);
	}
	PC->SetIgnoreMoveInput(true);
	TWeakObjectPtr<APlayerController> WeakPC(PC);
	const FVector Where = S.FetchLocation;
	const float Yaw = S.FetchYaw;
	const FString Speaker = S.FetchSpeaker.IsEmpty() ? S.HintSpeaker : S.FetchSpeaker;
	const FString Line = S.FetchLine;
	const FName Npc = S.FetchNpc;
	TWeakObjectPtr<UEWQuestSubsystem> WeakThis(this);
	FTimerHandle Handle;
	World->GetTimerManager().SetTimer(Handle, FTimerDelegate::CreateWeakLambda(PC, [WeakPC, WeakThis, Where, Yaw, Speaker, Line, Npc]()
	{
		APlayerController* P = WeakPC.Get();
		APawn* Pn = P ? P->GetPawn() : nullptr;
		if (!Pn)
		{
			return;
		}
		Pn->TeleportTo(Where, FRotator(0.f, Yaw, 0.f));
		P->SetControlRotation(FRotator(-10.f, Yaw, 0.f));
		if (!Npc.IsNone() && WeakThis.IsValid())
		{
			WeakThis->PlaceFetcher(P->GetWorld(), Pn, Npc, Where, Yaw);
		}
		P->SetIgnoreMoveInput(false);
		if (P->PlayerCameraManager)
		{
			P->PlayerCameraManager->StartCameraFade(1.f, 0.f, 1.2f, FLinearColor::Black, false, false);
		}
		if (!Line.IsEmpty())
		{
			if (UEWSubtitleSubsystem* Subs = UEWSubtitleSubsystem::Get(P))
			{
				Subs->ShowLine(FText::FromString(Speaker), FText::FromString(Line), 7.f, false);
			}
		}
		UE_LOG(LogExoworld, Display, TEXT("[EW] ophalen: speler neergezet op %s"), *Pn->GetActorLocation().ToCompactString());
	}), 1.0f, false);
}

void UEWQuestSubsystem::PlaceFetcher(UWorld* World, APawn* Player, FName Tag, const FVector& Where, float Yaw)
{
	AActor* Npc = nullptr;
	for (TActorIterator<AActor> It(World); It; ++It)
	{
		if (It->ActorHasTag(Tag)) { Npc = *It; break; }
	}
	if (!Npc)
	{
		UE_LOG(LogExoworld, Warning, TEXT("[EW] ophalen: geen actor met tag %s"), *Tag.ToString());
		return;
	}
	APlayerController* PC = Cast<APlayerController>(Player->GetController());
	if (FVector::Dist2D(Npc->GetActorLocation(), Where) < 1500.f)
	{
		// hij staat er al (stoep): speler kijkt hem aan
		const FVector To = Npc->GetActorLocation() - Player->GetActorLocation();
		if (PC) { PC->SetControlRotation(FRotator(-8.f, To.Rotation().Yaw, 0.f)); }
		UE_LOG(LogExoworld, Display, TEXT("[EW] ophalen: %s staat al bij de plek (%.0f m), speler kijkt hem aan"), *Tag.ToString(),
			FVector::Dist2D(Npc->GetActorLocation(), Where) / 100.f);
		return;
	}
	if (!FetchedNpc.IsValid())
	{
		FetchedNpc = Npc;
		FetchedNpcHome = Npc->GetActorTransform();
	}
	// 2,5 m voor de speler, op de grond, kijkt de speler aan
	const FVector Fwd = FRotator(0.f, Yaw, 0.f).Vector();
	FVector Spot = Where + Fwd * 250.f;
	float Half = 90.f;
	if (const ACharacter* C = Cast<ACharacter>(Npc)) { Half = C->GetCapsuleComponent()->GetScaledCapsuleHalfHeight(); }
	FHitResult Hit;
	FCollisionQueryParams Params(TEXT("EWFetchGround"), false, Npc);
	Params.AddIgnoredActor(Player);
	if (World->LineTraceSingleByChannel(Hit, Spot + FVector(0.f, 0.f, 400.f), Spot - FVector(0.f, 0.f, 1500.f), ECC_Visibility, Params))
	{
		Spot.Z = Hit.ImpactPoint.Z + Half + 2.f;
	}
	Npc->TeleportTo(Spot, FRotator(0.f, Yaw + 180.f, 0.f));
	UE_LOG(LogExoworld, Display, TEXT("[EW] ophalen: %s staat voor de speler op %s"), *Tag.ToString(), *Npc->GetActorLocation().ToCompactString());
}

void UEWQuestSubsystem::TickFetchedNpc(UWorld* World)
{
	AActor* Npc = FetchedNpc.Get();
	if (!Npc) { return; }
	const APlayerController* PC = World->GetFirstPlayerController();
	const APawn* Pawn = PC ? PC->GetPawn() : nullptr;
	if (!Pawn) { return; }
	const float D = FVector::Dist(Pawn->GetActorLocation(), Npc->GetActorLocation());
	// terug naar zijn plek zodra de speler hem niet meer ziet (of ver weg is)
	if ((D > 2500.f && !Npc->WasRecentlyRendered(1.f)) || D > 8000.f)
	{
		Npc->TeleportTo(FetchedNpcHome.GetLocation(), FetchedNpcHome.Rotator());
		UE_LOG(LogExoworld, Display, TEXT("[EW] ophalen: %s terug op zijn plek %s (speler %.0f m weg)"), *Npc->GetName(),
			*Npc->GetActorLocation().ToCompactString(), D / 100.f);
		FetchedNpc.Reset();
	}
}

void UEWQuestSubsystem::HandleFactChanged(FName Fact, int32 Value)
{
	if (!bRefreshing)
	{
		Refresh();
	}
}

bool UEWQuestSubsystem::Reload()
{
	FString Json;
	if (!FFileHelper::LoadFileToString(Json, *QuestFile()))
	{
		UE_LOG(LogExoworld, Warning, TEXT("[EW] quests: %s niet gevonden"), *QuestFile());
		return false;
	}
	FString Error;
	TArray<FEWQuestDef> Parsed;
	if (!ParseQuests(Json, Parsed, Error))
	{
		UE_LOG(LogExoworld, Error, TEXT("[EW] quests: %s"), *Error);
		return false;
	}
	Quests = MoveTemp(Parsed);
	UE_LOG(LogExoworld, Display, TEXT("[EW] quests: %d geladen"), Quests.Num());
	Refresh();
	return true;
}

static FAutoConsoleCommandWithWorldAndArgs GEWQuestCommand(
	TEXT("ew.Quest"), TEXT("ew.Quest [reload] - toont de stap en het doel van elke quest (reload: leest Config/EWQuests.json opnieuw)."),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		UEWQuestSubsystem* Quests = UEWQuestSubsystem::Get(World);
		if (!Quests) { return; }
		if (Args.Num() > 0 && Args[0] == TEXT("reload")) { Quests->Reload(); }
		for (const FEWQuestDef& Q : Quests->GetQuests())
		{
			UE_LOG(LogExoworld, Display, TEXT("[EW] quest %s '%s': stap %d/%d  doel: %s"), *Q.Id.ToString(), *Q.Title,
				Quests->GetStep(Q.Id), Q.Steps.Num(), *Quests->GetCurrentGoal(Q.Id));
		}
	}));
