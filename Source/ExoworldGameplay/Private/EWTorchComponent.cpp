#include "EWTorchComponent.h"

#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "EWAnimInstance.h"
#include "EWFlickerLightComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "ExoworldCore.h"
#include "GameFramework/Character.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"

UEWTorchComponent::UEWTorchComponent()
{
	PrimaryComponentTick.bCanEverTick = true;
	PrimaryComponentTick.bStartWithTickEnabled = false;
	// na de animatie: dan volgt de fakkel de hand van dit beeld
	PrimaryComponentTick.TickGroup = TG_PostUpdateWork;
	TorchMesh = TSoftObjectPtr<UStaticMesh>(FSoftObjectPath(TEXT("/Game/Exoworld/Era1500/Props/SM_Prop_Fakkel_Hand.SM_Prop_Fakkel_Hand")));
}

void UEWTorchComponent::EnsureComponents()
{
	ACharacter* Owner = Cast<ACharacter>(GetOwner());
	if (Mesh || !Owner)
	{
		return;
	}
	UStaticMesh* StaticMesh = TorchMesh.LoadSynchronous();
	if (!StaticMesh)
	{
		UE_LOG(LogExoworld, Warning, TEXT("[EW] fakkel: %s niet gevonden"), *TorchMesh.ToString());
		return;
	}
	Mesh = NewObject<UStaticMeshComponent>(Owner, TEXT("FakkelMesh"));
	Mesh->SetStaticMesh(StaticMesh);
	Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Mesh->SetCastShadow(false);          // eigen licht zit erin: geen schaduw van de fakkel zelf op het gezicht
	Mesh->SetupAttachment(Owner->GetRootComponent());
	Mesh->SetUsingAbsoluteLocation(true);
	Mesh->SetUsingAbsoluteRotation(true);
	Mesh->SetVisibility(false);
	Mesh->RegisterComponent();

	Light = NewObject<UEWFlickerLightComponent>(Owner, TEXT("FakkelLicht"));
	Light->BaseIntensity = LightIntensity;
	Light->FlickerAmount = 0.18f;
	Light->JitterCm = 1.5f;
	Light->bOnlyWhenDark = false;
	Light->SetAttenuationRadius(LightRadius);
	Light->SetCastShadows(bLightShadows);
	Light->SetSourceRadius(4.f);
	Light->SetLightColor(FColor(255, 142, 40));   // ~2100 K, zelfde als de vuurlichten (setup_hattem_lights.py)
	Light->SetupAttachment(Mesh);
	Light->SetRelativeLocation(FVector(0.f, 0.f, FlameHeight));
	Light->SetVisibility(false);
	Light->RegisterComponent();
	Light->SetComponentTickEnabled(false);   // UEWFlickerLightComponent zet zichzelf in zijn tick weer zichtbaar
}

void UEWTorchComponent::SetLit(bool bOn)
{
	if (bOn == bLit)
	{
		return;
	}
	ACharacter* Owner = Cast<ACharacter>(GetOwner());
	if (!Owner)
	{
		return;
	}
	if (bOn)
	{
		EnsureComponents();
		if (!Mesh)
		{
			return;
		}
	}
	bLit = bOn;
	if (Mesh)
	{
		Mesh->SetVisibility(bOn);
	}
	if (Light)
	{
		Light->SetVisibility(bOn);
		Light->SetComponentTickEnabled(bOn);
	}
	SetComponentTickEnabled(bOn);
	if (bOn)
	{
		UpdatePose();
	}
	else if (const USkeletalMeshComponent* Body = Owner->GetMesh())
	{
		if (UEWAnimInstance* Anim = Cast<UEWAnimInstance>(Body->GetAnimInstance()))
		{
			Anim->SetHandHoldIK(false, FVector::ZeroVector, 0.f);
			Anim->SetHandGrip(false, 0.f);
		}
	}
	UE_LOG(LogExoworld, Display, TEXT("[EW] fakkel %s (%s)"), bOn ? TEXT("aan") : TEXT("uit"), *Owner->GetName());
}

void UEWTorchComponent::UpdatePose()
{
	ACharacter* Owner = Cast<ACharacter>(GetOwner());
	USkeletalMeshComponent* Body = Owner ? Owner->GetMesh() : nullptr;
	if (!Body || !Mesh || !bLit)
	{
		return;
	}
	// greep: in de handpalm (tussen pols en middelvinger)
	const FVector Wrist = Body->GetSocketLocation(HandBone);
	const FVector Finger = Body->DoesSocketExist(FingerBone) ? Body->GetSocketLocation(FingerBone) : Wrist;
	FVector Grip = FMath::Lerp(Wrist, Finger, GripAlpha);
	// de steel loopt vóór de handpalm (waar de gekromde vingers omheen sluiten), niet door de handrug
	if (Body->DoesSocketExist(TEXT("index_01_l")) && Body->DoesSocketExist(TEXT("pinky_01_l")))
	{
		const FVector Palm = FEWAnimInstanceProxy::PalmDirection(Finger - Wrist,
			Body->GetSocketLocation(TEXT("index_01_l")) - Body->GetSocketLocation(TEXT("pinky_01_l")), false);
		Grip += Palm * PalmOffset;
	}
	// rechtop, iets naar voren (in de kijkrichting van het lichaam)
	const FRotator Upright(-ForwardTilt, Owner->GetActorRotation().Yaw, 0.f);
	Mesh->SetWorldLocationAndRotation(Grip, Upright);

	// de arm: linkerhand voor de borst, iets opzij en omhoog
	if (UEWAnimInstance* Anim = Cast<UEWAnimInstance>(Body->GetAnimInstance()))
	{
		const FTransform& T = Owner->GetActorTransform();
		Anim->SetHandHoldIK(false, T.TransformPosition(HandTarget), 1.f);
		Anim->SetHandGrip(false, 1.f);   // vingers om de steel (0,8 liet de steel langs de vingertoppen lopen)
	}
}

void UEWTorchComponent::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
	Super::TickComponent(DeltaTime, TickType, ThisTickFunction);
	UpdatePose();
}

void UEWTorchComponent::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
	SetLit(false);
	Super::EndPlay(EndPlayReason);
}

static FAutoConsoleCommandWithWorldAndArgs GEWTorchCommand(
	TEXT("ew.Torch"),
	TEXT("ew.Torch [0|1] - fakkel van de speler aan/uit (zonder getal: wisselen)."),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		const APlayerController* PC = World ? World->GetFirstPlayerController() : nullptr;
		UEWTorchComponent* Torch = PC && PC->GetPawn() ? PC->GetPawn()->FindComponentByClass<UEWTorchComponent>() : nullptr;
		if (!Torch)
		{
			UE_LOG(LogExoworld, Warning, TEXT("[EW] fakkel: speler heeft geen UEWTorchComponent"));
			return;
		}
		if (Args.Num() > 0)
		{
			Torch->SetLit(Args[0] != TEXT("0"));
		}
		else
		{
			Torch->Toggle();
		}
	}));
