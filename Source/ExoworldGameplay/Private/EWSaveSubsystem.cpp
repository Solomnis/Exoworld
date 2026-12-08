#include "EWSaveSubsystem.h"

#include "AbilitySystemComponent.h"
#include "AbilitySystemInterface.h"
#include "Engine/GameInstance.h"
#include "Engine/World.h"
#include "EWAttributeSet.h"
#include "EWInventoryComponent.h"
#include "EWItemDefinition.h"
#include "EWPopulationSubsystem.h"
#include "EWEconomySubsystem.h"
#include "EWSaveable.h"
#include "EWTimeWeatherSubsystem.h"
#include "ExoworldCore.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "Kismet/GameplayStatics.h"
#include "Serialization/MemoryReader.h"
#include "Serialization/MemoryWriter.h"
#include "Serialization/ObjectAndNameAsStringProxyArchive.h"
#include "TimerManager.h"

const FString UEWSaveSubsystem::QuickSlot = TEXT("Quick");

UEWSaveSubsystem* UEWSaveSubsystem::Get(const UObject* WorldContext)
{
	const UWorld* World = GEngine ? GEngine->GetWorldFromContextObject(WorldContext, EGetWorldErrorMode::ReturnNull) : nullptr;
	const UGameInstance* GameInstance = World ? World->GetGameInstance() : nullptr;
	return GameInstance ? GameInstance->GetSubsystem<UEWSaveSubsystem>() : nullptr;
}

void UEWSaveSubsystem::Initialize(FSubsystemCollectionBase& Collection)
{
	Super::Initialize(Collection);
	PostLoadMapHandle = FCoreUObjectDelegates::PostLoadMapWithWorld.AddUObject(this, &UEWSaveSubsystem::HandlePostLoadMap);
}

void UEWSaveSubsystem::Deinitialize()
{
	FCoreUObjectDelegates::PostLoadMapWithWorld.Remove(PostLoadMapHandle);
	Super::Deinitialize();
}

// --- Opslaan / laden ---

bool UEWSaveSubsystem::SaveToSlot(const FString& Slot)
{
	UWorld* World = GetGameInstance()->GetWorld();
	if (!World)
	{
		return false;
	}

	// eerst de toestand van alle geladen actors bijwerken
	for (const TWeakObjectPtr<AActor>& Actor : Saveables)
	{
		if (Actor.IsValid())
		{
			WriteActor(Actor.Get(), ActorStates.FindOrAdd(ActorKey(Actor.Get())));
		}
	}

	UEWSaveGame* Save = Cast<UEWSaveGame>(UGameplayStatics::CreateSaveGameObject(UEWSaveGame::StaticClass()));
	Save->SavedAt = FDateTime::Now();
	Save->MapPackage = UWorld::RemovePIEPrefix(World->GetOutermost()->GetName());
	CapturePlayer(Save->Player);
	Save->Actors = ActorStates;
	Save->RemovedActors = RemovedActors;
	Save->Facts = Facts;
	if (const UEWTimeWeatherSubsystem* Clock = World->GetSubsystem<UEWTimeWeatherSubsystem>())
	{
		Save->Clock.bValid = true;
		Save->Clock.TimeOfDay = Clock->GetTimeOfDay();
		Save->Clock.DayOfYear = Clock->GetDayOfYear();
		Save->Clock.TimeScale = Clock->GetTimeScale();
		Save->Clock.Weather = static_cast<uint8>(Clock->GetWeather());
		Save->Clock.bAutoWeather = Clock->IsAutoWeather();
	}
	// NPC's: waar ze nu zijn (geladen) of waren (cel uitgeladen)
	if (UEWPopulationSubsystem* Population = GetGameInstance()->GetSubsystem<UEWPopulationSubsystem>())
	{
		Save->NPCs = Population->CaptureRecords();
	}
	for (const TWeakObjectPtr<AActor>& Actor : DynamicActors)
	{
		if (Actor.IsValid() && !Actor->IsActorBeingDestroyed())
		{
			FEWSavedDynamicActor& Entry = Save->DynamicActors.AddDefaulted_GetRef();
			Entry.Class = FSoftClassPath(Actor->GetClass());
			Entry.Transform = Actor->GetActorTransform();
			FEWSavedActor State;
			WriteActor(Actor.Get(), State);
			Entry.Data = MoveTemp(State.Data);
		}
	}

	const bool bOk = UGameplayStatics::SaveGameToSlot(Save, Slot, 0);
	UE_LOG(LogExoworld, Display, TEXT("Opslaan in '%s' %s (%d actors, %d verwijderd, %d gespawnd, %d feiten, %d NPC's)"), *Slot,
		bOk ? TEXT("gelukt") : TEXT("MISLUKT"), Save->Actors.Num(), Save->RemovedActors.Num(), Save->DynamicActors.Num(), Save->Facts.Num(),
		Save->NPCs.Num());
	return bOk;
}

bool UEWSaveSubsystem::LoadFromSlot(const FString& Slot)
{
	const UEWSaveGame* Save = Cast<UEWSaveGame>(UGameplayStatics::LoadGameFromSlot(Slot, 0));
	if (!Save)
	{
		UE_LOG(LogExoworld, Warning, TEXT("Geen save in '%s'"), *Slot);
		return false;
	}
	if (Save->Version > UEWSaveGame::CurrentVersion)
	{
		UE_LOG(LogExoworld, Warning, TEXT("Save '%s' is nieuwer (versie %d) dan dit spel (%d)"), *Slot, Save->Version, UEWSaveGame::CurrentVersion);
		return false;
	}

	// de toestand staat klaar vóór de kaart opnieuw opent; actors halen hem op in BeginPlay
	LoadingFromWorld = GetGameInstance()->GetWorld();
	ActorStates = Save->Actors;
	RemovedActors = Save->RemovedActors;
	Facts = Save->Facts;
	Saveables.Reset();
	DynamicActors.Reset();
	PendingDynamicActors = Save->DynamicActors;
	PendingPlayer = Save->Player;
	PlayerApplyAttempts = 0;
	PendingClock = Save->Clock;
	if (UEWEconomySubsystem* Eco = UEWEconomySubsystem::Get(GetGameInstance() ? GetGameInstance()->GetWorld() : nullptr))
	{
		Eco->Reload();                                          // voorraad uit de geladen feiten (2026-11-26)
	}
	bLegacyKeys = Save->Version < 4;   // versie < 3: bValid = false, de kaart houdt zijn begintijd
	// versie < 5: geen NPC's in de save -> lege lijst, ze beginnen op hun spawnplek (zoals vroeger)
	if (UEWPopulationSubsystem* Population = GetGameInstance()->GetSubsystem<UEWPopulationSubsystem>())
	{
		Population->SetRecords(Save->NPCs);
	}

	UE_LOG(LogExoworld, Display, TEXT("Laden van '%s' (opgeslagen %s): %s"), *Slot, *Save->SavedAt.ToString(), *Save->MapPackage);
	UGameplayStatics::OpenLevel(GetGameInstance()->GetWorld(), FName(*Save->MapPackage));
	return true;
}

// --- Actors ---

FName UEWSaveSubsystem::ActorKey(const AActor* Actor)
{
	// kaart + naam: anders haalt een opgepakt EWPickup_2 in kaart A ook EWPickup_2 in kaart B weg
	const UWorld* World = Actor ? Actor->GetWorld() : nullptr;
	const FString Map = World ? UWorld::RemovePIEPrefix(World->GetMapName()) : FString();
	return FName(*FString::Printf(TEXT("%s.%s"), *Map, *Actor->GetName()));
}

void UEWSaveSubsystem::RegisterSaveable(AActor* Actor)
{
	if (!Actor || !Actor->Implements<UEWSaveable>() || IsDynamic(Actor))
	{
		return;
	}

	// saves van vóór versie 4 gebruikten de kale actornaam (zonder kaart)
	const FName Key = ActorKey(Actor);
	const FName LegacyKey = bLegacyKeys ? Actor->GetFName() : Key;
	if (RemovedActors.Contains(Key) || RemovedActors.Contains(LegacyKey))
	{
		Actor->Destroy();
		return;
	}

	Saveables.AddUnique(Actor);
	const FEWSavedActor* State = ActorStates.Find(Key);
	State = State ? State : ActorStates.Find(LegacyKey);
	if (State)
	{
		ReadActor(Actor, *State);
	}
}

void UEWSaveSubsystem::UnregisterSaveable(AActor* Actor, EEndPlayReason::Type Reason)
{
	Saveables.Remove(Actor);
	if (IsDynamic(Actor))
	{
		// blijft in DynamicActors staan zolang hij bestaat; bij het wisselen van kaart is hij weg
		return;
	}
	// Alleen bij uitladen door streaming bewaren. Bij ew.Load breekt de oude wereld af, ook met RemovedFromWorld: niet
	// bewaren, anders krijgt bv. een slagboom of deur weer de stand van vlak voor het laden (2026-12-01).
	const bool bOldWorldAfterLoad = Actor && LoadingFromWorld.IsValid() && Actor->GetWorld() == LoadingFromWorld.Get();
	if (Actor && Reason == EEndPlayReason::RemovedFromWorld && !bOldWorldAfterLoad)
	{
		WriteActor(Actor, ActorStates.FindOrAdd(ActorKey(Actor)));
	}
}

void UEWSaveSubsystem::MarkActorRemoved(AActor* Actor)
{
	if (Actor && IsDynamic(Actor))
	{
		DynamicActors.Remove(Actor);
	}
	else if (Actor)
	{
		RemovedActors.Add(ActorKey(Actor));
		ActorStates.Remove(ActorKey(Actor));
	}
}

void UEWSaveSubsystem::RegisterDynamic(AActor* Actor)
{
	if (Actor && Actor->Implements<UEWSaveable>())
	{
		DynamicActors.AddUnique(Actor);
	}
}

bool UEWSaveSubsystem::IsDynamic(const AActor* Actor) const
{
	return Actor && DynamicActors.ContainsByPredicate([Actor](const TWeakObjectPtr<AActor>& Entry) { return Entry.Get() == Actor; });
}

void UEWSaveSubsystem::SpawnPendingDynamicActors()
{
	UWorld* World = GetGameInstance()->GetWorld();
	if (!World)
	{
		return;
	}
	const TArray<FEWSavedDynamicActor> Pending = MoveTemp(PendingDynamicActors);
	PendingDynamicActors.Reset();
	int32 Spawned = 0;
	for (const FEWSavedDynamicActor& Entry : Pending)
	{
		UClass* Class = Entry.Class.TryLoadClass<AActor>();
		if (!Class || !Class->ImplementsInterface(UEWSaveable::StaticClass()))
		{
			UE_LOG(LogExoworld, Warning, TEXT("Gespawnde actor niet teruggezet: klasse %s onbekend"), *Entry.Class.ToString());
			continue;
		}
		FActorSpawnParameters Params;
		Params.bDeferConstruction = true;
		Params.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
		AActor* Actor = World->SpawnActor<AActor>(Class, Entry.Transform, Params);
		if (!Actor)
		{
			continue;
		}
		// toestand vóór BeginPlay, zodat de actor zich meteen goed opzet (bijv. de vorm van een voorwerp)
		RegisterDynamic(Actor);
		FEWSavedActor State;
		State.Data = Entry.Data;
		ReadActor(Actor, State);
		Actor->FinishSpawning(Entry.Transform);
		++Spawned;
		UE_LOG(LogExoworld, Display, TEXT("Teruggezet: %s op %s"), *Actor->GetName(), *Actor->GetActorLocation().ToCompactString());
	}
	UE_LOG(LogExoworld, Display, TEXT("%d van %d gespawnde actors teruggezet"), Spawned, Pending.Num());
}

void UEWSaveSubsystem::WriteActor(AActor* Actor, FEWSavedActor& Out)
{
	Out.Data.Reset();
	FMemoryWriter Writer(Out.Data);
	FObjectAndNameAsStringProxyArchive Ar(Writer, true);
	// alleen UPROPERTY's met de vlag SaveGame
	Ar.ArIsSaveGame = true;
	Actor->Serialize(Ar);
}

void UEWSaveSubsystem::ReadActor(AActor* Actor, const FEWSavedActor& In)
{
	FMemoryReader Reader(In.Data);
	FObjectAndNameAsStringProxyArchive Ar(Reader, true);
	Ar.ArIsSaveGame = true;
	Actor->Serialize(Ar);
	// native implementatie: een Blueprint die de interface toevoegt, heeft geen native cast (zou crashen)
	if (IEWSaveable* Saveable = Cast<IEWSaveable>(Actor))
	{
		Saveable->OnStateLoaded();
	}
}

// --- Speler ---

void UEWSaveSubsystem::CapturePlayer(FEWSavedPlayer& Out) const
{
	const APlayerController* PC = GetGameInstance()->GetFirstLocalPlayerController();
	const APawn* Pawn = PC ? PC->GetPawn() : nullptr;
	if (!Pawn)
	{
		return;
	}

	Out.Transform = Pawn->GetActorTransform();
	Out.ControlRotation = PC->GetControlRotation();

	if (const IAbilitySystemInterface* AbilityOwner = Cast<IAbilitySystemInterface>(Pawn))
	{
		const UAbilitySystemComponent* ASC = AbilityOwner->GetAbilitySystemComponent();
		for (TFieldIterator<FStructProperty> It(UEWAttributeSet::StaticClass()); It; ++It)
		{
			if (It->Struct == FGameplayAttributeData::StaticStruct())
			{
				Out.Attributes.Add(It->GetFName(), ASC->GetNumericAttributeBase(FGameplayAttribute(*It)));
			}
		}
	}

	if (const UEWInventoryComponent* Inventory = Pawn->FindComponentByClass<UEWInventoryComponent>())
	{
		for (const FEWInventoryEntry& Entry : Inventory->GetEntries())
		{
			Out.Inventory.Add({ FSoftObjectPath(Entry.Item), Entry.Count, Entry.Slot });
		}
	}
}

void UEWSaveSubsystem::HandlePostLoadMap(UWorld* World)
{
	if (!World || World->GetGameInstance() != GetGameInstance())
	{
		return;
	}
	LoadingFromWorld.Reset();
	if (PendingDynamicActors.Num() > 0)
	{
		World->GetTimerManager().SetTimerForNextTick(FTimerDelegate::CreateUObject(this, &UEWSaveSubsystem::SpawnPendingDynamicActors));
	}
	if (PendingClock.bValid)
	{
		World->GetTimerManager().SetTimerForNextTick(FTimerDelegate::CreateUObject(this, &UEWSaveSubsystem::ApplyPendingClock));
	}
	if (PendingPlayer.IsSet())
	{
		// het personage wordt pas na het laden van de kaart gespawnd; volgende frame toepassen
		World->GetTimerManager().SetTimerForNextTick(FTimerDelegate::CreateUObject(this, &UEWSaveSubsystem::ApplyPendingPlayer));
	}
}

void UEWSaveSubsystem::ApplyPendingClock()
{
	UWorld* World = GetGameInstance()->GetWorld();
	UEWTimeWeatherSubsystem* Clock = World ? World->GetSubsystem<UEWTimeWeatherSubsystem>() : nullptr;
	if (Clock && PendingClock.bValid)
	{
		Clock->SetTimeOfDay(PendingClock.TimeOfDay);
		Clock->SetDayOfYear(PendingClock.DayOfYear);
		Clock->SetTimeScale(PendingClock.TimeScale);
		Clock->SetWeather(static_cast<EEWWeather>(FMath::Min<uint8>(PendingClock.Weather, static_cast<uint8>(EEWWeather::Storm))), 0.01f);
		Clock->SetAutoWeather(PendingClock.bAutoWeather);
		UE_LOG(LogExoworld, Display, TEXT("Tijd/weer hersteld: dag %d, %.2f uur, weer %d"), PendingClock.DayOfYear, PendingClock.TimeOfDay, PendingClock.Weather);
	}
	PendingClock = FEWSavedClock();
}

void UEWSaveSubsystem::ApplyPendingPlayer()
{
	UWorld* World = GetGameInstance()->GetWorld();
	APlayerController* PC = GetGameInstance()->GetFirstLocalPlayerController();
	APawn* Pawn = PC ? PC->GetPawn() : nullptr;
	if (!Pawn)
	{
		if (World && ++PlayerApplyAttempts < 60)
		{
			World->GetTimerManager().SetTimerForNextTick(FTimerDelegate::CreateUObject(this, &UEWSaveSubsystem::ApplyPendingPlayer));
		}
		return;
	}

	const FEWSavedPlayer Saved = PendingPlayer.GetValue();
	PendingPlayer.Reset();

	Pawn->SetActorTransform(Saved.Transform, false, nullptr, ETeleportType::TeleportPhysics);
	PC->SetControlRotation(Saved.ControlRotation);

	if (IAbilitySystemInterface* AbilityOwner = Cast<IAbilitySystemInterface>(Pawn))
	{
		UAbilitySystemComponent* ASC = AbilityOwner->GetAbilitySystemComponent();
		// maxima eerst, anders begrenst het oude maximum de huidige waarde
		TArray<FName> Names;
		Saved.Attributes.GetKeys(Names);
		Names.Sort([](const FName& A, const FName& B) { return A.ToString().StartsWith(TEXT("Max")) && !B.ToString().StartsWith(TEXT("Max")); });
		for (const FName& Name : Names)
		{
			if (FStructProperty* Property = FindFProperty<FStructProperty>(UEWAttributeSet::StaticClass(), Name))
			{
				ASC->SetNumericAttributeBase(FGameplayAttribute(Property), Saved.Attributes[Name]);
			}
		}
	}

	if (UEWInventoryComponent* Inventory = Pawn->FindComponentByClass<UEWInventoryComponent>())
	{
		TArray<FEWInventoryEntry> Entries;
		for (const FEWSavedInventoryEntry& Entry : Saved.Inventory)
		{
			if (UEWItemDefinition* Item = Cast<UEWItemDefinition>(Entry.Item.TryLoad()))
			{
				Entries.Add({ Item, Entry.Count, Entry.Slot });
			}
		}
		Inventory->SetEntries(Entries);
	}
	UE_LOG(LogExoworld, Display, TEXT("Speler hersteld"));
}

// --- Wereldfeiten ---

void UEWSaveSubsystem::SetFact(FName Fact, int32 Value)
{
	const int32* Old = Facts.Find(Fact);
	const bool bChanged = !Old || *Old != Value;
	Facts.Add(Fact, Value);
	if (bChanged)
	{
		OnFactChanged.Broadcast(Fact, Value);
	}
}

int32 UEWSaveSubsystem::GetFact(FName Fact, int32 Default) const
{
	const int32* Value = Facts.Find(Fact);
	return Value ? *Value : Default;
}

// --- Console ---

namespace
{
	UEWSaveSubsystem* FindSaveSubsystem(UWorld* World)
	{
		return World && World->GetGameInstance() ? World->GetGameInstance()->GetSubsystem<UEWSaveSubsystem>() : nullptr;
	}
}

static FAutoConsoleCommandWithWorldAndArgs GEWSaveCommand(
	TEXT("ew.Save"), TEXT("ew.Save [slot] - slaat het spel op (standaard 'Quick')."),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		if (UEWSaveSubsystem* Saves = FindSaveSubsystem(World))
		{
			Saves->SaveToSlot(Args.Num() > 0 ? Args[0] : UEWSaveSubsystem::QuickSlot);
		}
	}));

static FAutoConsoleCommandWithWorldAndArgs GEWLoadCommand(
	TEXT("ew.Load"), TEXT("ew.Load [slot] - laadt een save (standaard 'Quick')."),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		if (UEWSaveSubsystem* Saves = FindSaveSubsystem(World))
		{
			Saves->LoadFromSlot(Args.Num() > 0 ? Args[0] : UEWSaveSubsystem::QuickSlot);
		}
	}));

static FAutoConsoleCommandWithWorldAndArgs GEWFactCommand(
	TEXT("ew.Fact"), TEXT("ew.Fact <naam> [waarde] - toont of zet een wereldfeit."),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		UEWSaveSubsystem* Saves = FindSaveSubsystem(World);
		if (!Saves || Args.Num() == 0)
		{
			return;
		}
		if (Args.Num() > 1)
		{
			Saves->SetFact(FName(*Args[0]), FCString::Atoi(*Args[1]));
		}
		UE_LOG(LogExoworld, Display, TEXT("Feit %s = %d"), *Args[0], Saves->GetFact(FName(*Args[0])));
	}));
