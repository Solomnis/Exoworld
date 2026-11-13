#include "EWAppearanceComponent.h"

#include "Animation/AnimInstance.h"
#include "Components/SkeletalMeshComponent.h"
#include "EWDailyRoutineComponent.h"
#include "GroomComponent.h"
#include "Engine/AssetManager.h"
#include "Engine/StreamableManager.h"
#include "Engine/World.h"
#include "ExoworldCore.h"
#include "GameFramework/Character.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"

namespace
{
	/** Tick-interval van de mannequin (en het lichaam) per animatiedetail; 3 = niet in beeld. */
	constexpr float AnimDetailIntervals[] = { 0.f, 1.f / 30.f, 1.f / 15.f, 0.25f };
}

UEWAppearanceComponent::UEWAppearanceComponent()
{
	PrimaryComponentTick.bCanEverTick = false;
}

USkeletalMeshComponent* UEWAppearanceComponent::GetOwnerMesh() const
{
	const ACharacter* Character = Cast<ACharacter>(GetOwner());
	return Character ? Character->GetMesh() : GetOwner() ? GetOwner()->FindComponentByClass<USkeletalMeshComponent>() : nullptr;
}

int32 UEWAppearanceComponent::FindAppearance(FName Name) const
{
	return Appearances.IndexOfByPredicate([Name](const FEWAppearance& A) { return A.Name == Name; });
}

void UEWAppearanceComponent::BeginPlay()
{
	Super::BeginPlay();
	if (DefaultAppearance >= 0)
	{
		// NPC's asynchroon (een MetaHuman trekt tientallen MB mee: hapering bij het binnenstreamen van een cel);
		// de speler synchroon, zodat hij niet eerst als mannequin verschijnt
		const APawn* Pawn = Cast<APawn>(GetOwner());
		if (Pawn && !Pawn->IsPlayerControlled())
		{
			SetAppearanceAsync(DefaultAppearance);
		}
		else
		{
			SetAppearance(DefaultAppearance);
		}
	}
}

void UEWAppearanceComponent::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
	CancelPendingLoad();
	DestroySpawned();
	Super::EndPlay(EndPlayReason);
}

void UEWAppearanceComponent::CancelPendingLoad()
{
	if (PendingLoad.IsValid())
	{
		if (PendingLoad->HasLoadCompleted())
		{
			PendingLoad->ReleaseHandle();
		}
		else
		{
			PendingLoad->CancelHandle();
		}
		PendingLoad.Reset();
	}
}

void UEWAppearanceComponent::CaptureOriginals(USkeletalMeshComponent* Mesh)
{
	if (bCapturedOriginals || !Mesh)
	{
		return;
	}
	OriginalTickOption = Mesh->VisibilityBasedAnimTickOption;
	OriginalTickInterval = Mesh->GetComponentTickInterval();
	bCapturedOriginals = true;
}

void UEWAppearanceComponent::DestroySpawned()
{
	if (BodyComponent)
	{
		if (USkeletalMeshComponent* Mesh = GetOwnerMesh())
		{
			BodyComponent->RemoveTickPrerequisiteComponent(Mesh);
		}
		BodyComponent = nullptr;
	}
	if (SpawnedActor)
	{
		SpawnedActor->Destroy();
		SpawnedActor = nullptr;
	}
}

void UEWAppearanceComponent::RevertToMannequin()
{
	DestroySpawned();
	if (USkeletalMeshComponent* Mesh = GetOwnerMesh())
	{
		Mesh->SetVisibility(true, false);
		if (bCapturedOriginals)
		{
			Mesh->VisibilityBasedAnimTickOption = OriginalTickOption;
		}
	}
	Current = -1;
	ApplyAnimDetail();
}

void UEWAppearanceComponent::SetAppearanceAsync(int32 Index)
{
	CancelPendingLoad();
	if (!Appearances.IsValidIndex(Index))
	{
		SetAppearance(Index);
		return;
	}
	const FEWAppearance& Appearance = Appearances[Index];
	// al geladen, of niet ingevuld (dan logt SetAppearance de fout): meteen
	if (Appearance.ActorClass.IsNull() || Appearance.BodyAnimClass.IsNull() || (Appearance.ActorClass.Get() && Appearance.BodyAnimClass.Get()))
	{
		SetAppearance(Index);
		return;
	}
	FStreamableAsyncLoadParams Params;
	Params.TargetsToStream.Add(Appearance.ActorClass.ToSoftObjectPath());
	Params.TargetsToStream.Add(Appearance.BodyAnimClass.ToSoftObjectPath());
	Params.OnComplete = FStreamableDelegateWithHandle::CreateWeakLambda(this, [this, Index](TSharedPtr<FStreamableHandle>)
	{
		// eerst de handle uit PendingLoad halen, anders annuleert SetAppearance hem midden in zijn eigen callback
		const TSharedPtr<FStreamableHandle> Done = MoveTemp(PendingLoad);
		PendingLoad.Reset();
		SetAppearance(Index);
	});
	PendingLoad = UAssetManager::GetStreamableManager().RequestAsyncLoad(MoveTemp(Params), FString(TEXT("EWAppearance")));
	UE_LOG(LogExoworld, Verbose, TEXT("[EW] uiterlijk %s: laden op de achtergrond"), *Appearance.Name.ToString());
}

bool UEWAppearanceComponent::SetAppearance(int32 Index)
{
	CancelPendingLoad();
	USkeletalMeshComponent* Mesh = GetOwnerMesh();
	UWorld* World = GetWorld();
	if (!Mesh || !World)
	{
		return false;
	}
	CaptureOriginals(Mesh);
	if (!Appearances.IsValidIndex(Index))
	{
		RevertToMannequin();
		UE_LOG(LogExoworld, Display, TEXT("[EW] uiterlijk: mannequin"));
		return Index < 0;
	}

	// Eerst het nieuwe uiterlijk volledig opbouwen; pas als dat gelukt is het oude weghalen (geen flits, geen halve
	// toestand). Mislukt het, dan blijft het huidige uiterlijk (of de zichtbare mannequin) gewoon staan.
	const FEWAppearance& Appearance = Appearances[Index];
	UClass* ActorClass = Appearance.ActorClass.LoadSynchronous();
	UClass* AnimClass = Appearance.BodyAnimClass.LoadSynchronous();
	if (!ActorClass || !AnimClass)
	{
		UE_LOG(LogExoworld, Warning, TEXT("[EW] uiterlijk %s: blueprint of AnimBP niet gevonden; huidig uiterlijk (%d) blijft"),
			*Appearance.Name.ToString(), Current);
		return false;
	}

	FActorSpawnParameters Params;
	Params.Owner = GetOwner();
	Params.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
	AActor* NewActor = World->SpawnActor<AActor>(ActorClass, Mesh->GetComponentTransform(), Params);
	if (!NewActor)
	{
		UE_LOG(LogExoworld, Warning, TEXT("[EW] uiterlijk %s: spawnen mislukt; huidig uiterlijk (%d) blijft"), *Appearance.Name.ToString(), Current);
		return false;
	}

	USkeletalMeshComponent* Body = nullptr;
	TInlineComponentArray<USkeletalMeshComponent*> Meshes(NewActor);
	for (USkeletalMeshComponent* C : Meshes)
	{
		if (C->GetFName() == Appearance.BodyComponentName)
		{
			Body = C;
		}
	}
	if (!Body || !NewActor->GetRootComponent())
	{
		UE_LOG(LogExoworld, Warning, TEXT("[EW] uiterlijk %s: geen component %s; huidig uiterlijk (%d) blijft"),
			*Appearance.Name.ToString(), *Appearance.BodyComponentName.ToString(), Current);
		NewActor->Destroy();
		return false;
	}

	// Het hele uiterlijk volgt de mesh; het lichaam hangt er rechtstreeks onder, want de retarget-node leest de pose
	// van de skeletal mesh waaraan het lichaam vastzit.
	NewActor->GetRootComponent()->AttachToComponent(Mesh, FAttachmentTransformRules::SnapToTargetNotIncludingScale);
	if (Body != NewActor->GetRootComponent())
	{
		Body->AttachToComponent(Mesh, FAttachmentTransformRules::SnapToTargetNotIncludingScale);
	}
	Body->SetAnimInstanceClass(AnimClass);
	// het lichaam leest de pose van de mannequin: eerst de mannequin laten tikken, anders loopt het soms een frame achter (AP-3)
	Body->AddTickPrerequisiteComponent(Mesh);

	TInlineComponentArray<UPrimitiveComponent*> Prims(NewActor);
	for (UPrimitiveComponent* P : Prims)
	{
		P->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	}

	// nu pas het oude uiterlijk weg
	DestroySpawned();
	SpawnedActor = NewActor;
	BodyComponent = Body;

	// Mannequin onzichtbaar (alleen zichzelf, niet het uiterlijk eronder), maar de pose blijft altijd berekend.
	Mesh->SetVisibility(false, false);
	Mesh->VisibilityBasedAnimTickOption = EVisibilityBasedAnimTickOption::AlwaysTickPoseAndRefreshBones;
	// NPC's (met dagritme): haar als kaarten i.p.v. strands. Gemeten op de Markt (2026-11-13): strands uit = GPU en render
	// thread elk ~1 ms minder voor 13 NPC's. De speler houdt strands (close-ups).
	if (GetOwner()->FindComponentByClass<UEWDailyRoutineComponent>())
	{
		TInlineComponentArray<UGroomComponent*> Grooms(NewActor);
		for (UGroomComponent* Groom : Grooms)
		{
			Groom->SetUseCards(true);
		}
	}
	Current = Index;
	ApplyAnimDetail();
	UE_LOG(LogExoworld, Display, TEXT("[EW] uiterlijk: %s (%d)"), *Appearance.Name.ToString(), Index);
	return true;
}

void UEWAppearanceComponent::SetAnimDetail(int32 Level)
{
	const int32 Clamped = FMath::Clamp(Level, 0, static_cast<int32>(UE_ARRAY_COUNT(AnimDetailIntervals)) - 1);
	if (Clamped != AnimDetail)
	{
		AnimDetail = Clamped;
		ApplyAnimDetail();
	}
}

void UEWAppearanceComponent::ApplyAnimDetail()
{
	USkeletalMeshComponent* Mesh = GetOwnerMesh();
	if (!Mesh)
	{
		return;
	}
	CaptureOriginals(Mesh);
	const float Interval = AnimDetail == 0 ? OriginalTickInterval : FMath::Max(AnimDetailIntervals[AnimDetail], OriginalTickInterval);
	// met cooldown: bij terug naar 0 tikt hij meteen weer elke frame
	Mesh->SetComponentTickIntervalAndCooldown(Interval);
	if (BodyComponent)
	{
		BodyComponent->SetComponentTickIntervalAndCooldown(AnimDetailIntervals[AnimDetail]);
	}
}

bool UEWAppearanceComponent::WasRecentlyRendered(float Tolerance) const
{
	if (BodyComponent)
	{
		return BodyComponent->WasRecentlyRendered(Tolerance);
	}
	const USkeletalMeshComponent* Mesh = GetOwnerMesh();
	return Mesh && Mesh->WasRecentlyRendered(Tolerance);
}

static FAutoConsoleCommandWithWorldAndArgs GEWAppearanceCommand(
	TEXT("ew.Appearance"),
	TEXT("ew.Appearance [index|naam|-1] - wisselt het uiterlijk van de speler (zonder argument: het volgende; -1 = mannequin)."),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		APlayerController* PC = World ? World->GetFirstPlayerController() : nullptr;
		APawn* Pawn = PC ? PC->GetPawn() : nullptr;
		UEWAppearanceComponent* Comp = Pawn ? Pawn->FindComponentByClass<UEWAppearanceComponent>() : nullptr;
		if (!Comp)
		{
			UE_LOG(LogExoworld, Warning, TEXT("ew.Appearance: speler heeft geen uiterlijk-component"));
			return;
		}
		int32 Index = Comp->GetCurrentAppearance() + 1;
		if (Index >= Comp->Appearances.Num())
		{
			Index = Comp->Appearances.Num() > 0 ? 0 : -1;
		}
		if (Args.Num() > 0)
		{
			Index = Args[0].IsNumeric() ? FCString::Atoi(*Args[0]) : Comp->FindAppearance(FName(*Args[0]));
		}
		Comp->SetAppearance(Index);
		for (int32 i = 0; i < Comp->Appearances.Num(); ++i)
		{
			UE_LOG(LogExoworld, Display, TEXT("  %s%d %s"), i == Comp->GetCurrentAppearance() ? TEXT("*") : TEXT(" "), i, *Comp->Appearances[i].Name.ToString());
		}
	}));
