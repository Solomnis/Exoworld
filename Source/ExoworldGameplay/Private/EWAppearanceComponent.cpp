#include "EWAppearanceComponent.h"

#include "Animation/AnimInstance.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/World.h"
#include "ExoworldCore.h"
#include "GameFramework/Character.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"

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
		SetAppearance(DefaultAppearance);
	}
}

void UEWAppearanceComponent::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
	if (SpawnedActor)
	{
		SpawnedActor->Destroy();
		SpawnedActor = nullptr;
	}
	Super::EndPlay(EndPlayReason);
}

bool UEWAppearanceComponent::SetAppearance(int32 Index)
{
	USkeletalMeshComponent* Mesh = GetOwnerMesh();
	UWorld* World = GetWorld();
	if (!Mesh || !World)
	{
		return false;
	}
	if (SpawnedActor)
	{
		SpawnedActor->Destroy();
		SpawnedActor = nullptr;
	}
	if (!Appearances.IsValidIndex(Index))
	{
		Mesh->SetVisibility(true, false);
		Current = -1;
		UE_LOG(LogExoworld, Display, TEXT("[EW] uiterlijk: mannequin"));
		return Index < 0;
	}

	const FEWAppearance& Appearance = Appearances[Index];
	UClass* ActorClass = Appearance.ActorClass.LoadSynchronous();
	UClass* AnimClass = Appearance.BodyAnimClass.LoadSynchronous();
	if (!ActorClass || !AnimClass)
	{
		UE_LOG(LogExoworld, Warning, TEXT("[EW] uiterlijk %s: blueprint of AnimBP niet gevonden"), *Appearance.Name.ToString());
		Mesh->SetVisibility(true, false);
		Current = -1;
		return false;
	}

	FActorSpawnParameters Params;
	Params.Owner = GetOwner();
	Params.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
	SpawnedActor = World->SpawnActor<AActor>(ActorClass, Mesh->GetComponentTransform(), Params);
	if (!SpawnedActor)
	{
		return false;
	}

	USkeletalMeshComponent* Body = nullptr;
	TInlineComponentArray<USkeletalMeshComponent*> Meshes(SpawnedActor);
	for (USkeletalMeshComponent* C : Meshes)
	{
		if (C->GetFName() == Appearance.BodyComponentName)
		{
			Body = C;
		}
	}
	if (!Body)
	{
		UE_LOG(LogExoworld, Warning, TEXT("[EW] uiterlijk %s: geen component %s"), *Appearance.Name.ToString(), *Appearance.BodyComponentName.ToString());
		SpawnedActor->Destroy();
		SpawnedActor = nullptr;
		Mesh->SetVisibility(true, false);
		return false;
	}

	// Het hele uiterlijk volgt de mesh; het lichaam hangt er rechtstreeks onder, want de retarget-node leest de pose
	// van de skeletal mesh waaraan het lichaam vastzit.
	SpawnedActor->GetRootComponent()->AttachToComponent(Mesh, FAttachmentTransformRules::SnapToTargetNotIncludingScale);
	if (Body != SpawnedActor->GetRootComponent())
	{
		Body->AttachToComponent(Mesh, FAttachmentTransformRules::SnapToTargetNotIncludingScale);
	}
	Body->SetAnimInstanceClass(AnimClass);

	TInlineComponentArray<UPrimitiveComponent*> Prims(SpawnedActor);
	for (UPrimitiveComponent* P : Prims)
	{
		P->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	}
	// Mannequin onzichtbaar (alleen zichzelf, niet het uiterlijk eronder), maar de pose blijft altijd berekend.
	Mesh->SetVisibility(false, false);
	Mesh->VisibilityBasedAnimTickOption = EVisibilityBasedAnimTickOption::AlwaysTickPoseAndRefreshBones;
	Current = Index;
	UE_LOG(LogExoworld, Display, TEXT("[EW] uiterlijk: %s (%d)"), *Appearance.Name.ToString(), Index);
	return true;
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
