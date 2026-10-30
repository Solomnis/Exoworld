#include "EWCharacter.h"

#include "Camera/CameraComponent.h"
#include "Components/CapsuleComponent.h"
#include "EnhancedInputComponent.h"
#include "EWAbilitySystemComponent.h"
#include "EWAttributeSet.h"
#include "EWCameraRigComponent.h"
#include "EWInteractorComponent.h"
#include "EWInventoryComponent.h"
#include "EWSaveSubsystem.h"
#include "ExoworldCore.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/Controller.h"
#include "GameFramework/SpringArmComponent.h"
#include "InputActionValue.h"

AEWCharacter::AEWCharacter()
{
	// Tick: sprinttempo en uithoudingsvermogen
	PrimaryActorTick.bCanEverTick = true;

	GetCapsuleComponent()->InitCapsuleSize(42.f, 96.f);

	// de controller draait alleen de camera; het personage draait naar de looprichting
	bUseControllerRotationPitch = false;
	bUseControllerRotationYaw = false;
	bUseControllerRotationRoll = false;

	UCharacterMovementComponent* Movement = GetCharacterMovement();
	Movement->bOrientRotationToMovement = true;
	Movement->RotationRate = FRotator(0.f, 500.f, 0.f);
	Movement->JumpZVelocity = 500.f;
	Movement->AirControl = 0.35f;
	Movement->MaxWalkSpeed = RunSpeed;
	Movement->MinAnalogWalkSpeed = 20.f;
	Movement->BrakingDecelerationWalking = 2000.f;
	Movement->BrakingDecelerationFalling = 1500.f;

	// dezelfde componentnamen als het template, zodat de Blueprint zijn instellingen houdt
	CameraBoom = CreateDefaultSubobject<USpringArmComponent>(TEXT("CameraBoom"));
	CameraBoom->SetupAttachment(RootComponent);
	CameraBoom->TargetArmLength = 400.f;
	CameraBoom->bUsePawnControlRotation = true;

	FollowCamera = CreateDefaultSubobject<UCameraComponent>(TEXT("FollowCamera"));
	FollowCamera->SetupAttachment(CameraBoom, USpringArmComponent::SocketName);
	FollowCamera->bUsePawnControlRotation = false;

	CameraRig = CreateDefaultSubobject<UEWCameraRigComponent>(TEXT("CameraRig"));
	Interactor = CreateDefaultSubobject<UEWInteractorComponent>(TEXT("Interactor"));
	Inventory = CreateDefaultSubobject<UEWInventoryComponent>(TEXT("Inventory"));

	AbilitySystem = CreateDefaultSubobject<UEWAbilitySystemComponent>(TEXT("AbilitySystem"));
	Attributes = CreateDefaultSubobject<UEWAttributeSet>(TEXT("Attributes"));
}

UAbilitySystemComponent* AEWCharacter::GetAbilitySystemComponent() const
{
	return AbilitySystem;
}

void AEWCharacter::PossessedBy(AController* NewController)
{
	Super::PossessedBy(NewController);
	AbilitySystem->InitAbilityActorInfo(this, this);
}

void AEWCharacter::SetupPlayerInputComponent(UInputComponent* PlayerInputComponent)
{
	UEnhancedInputComponent* Input = Cast<UEnhancedInputComponent>(PlayerInputComponent);
	if (!Input)
	{
		UE_LOG(LogExoworld, Error, TEXT("'%s' heeft geen Enhanced Input component"), *GetNameSafe(this));
		return;
	}

	Input->BindAction(JumpAction, ETriggerEvent::Started, this, &AEWCharacter::DoJumpStart);
	Input->BindAction(JumpAction, ETriggerEvent::Completed, this, &AEWCharacter::DoJumpEnd);
	Input->BindAction(MoveAction, ETriggerEvent::Triggered, this, &AEWCharacter::Move);
	Input->BindAction(LookAction, ETriggerEvent::Triggered, this, &AEWCharacter::Look);
	Input->BindAction(MouseLookAction, ETriggerEvent::Triggered, this, &AEWCharacter::Look);
	Input->BindAction(SprintAction, ETriggerEvent::Started, this, &AEWCharacter::DoSprintStart);
	Input->BindAction(SprintAction, ETriggerEvent::Completed, this, &AEWCharacter::DoSprintEnd);
	Input->BindAction(LockOnAction, ETriggerEvent::Started, this, &AEWCharacter::DoToggleLockOn);
	Input->BindAction(SwapShoulderAction, ETriggerEvent::Started, this, &AEWCharacter::DoSwapShoulder);
	Input->BindAction(InteractAction, ETriggerEvent::Started, this, &AEWCharacter::DoInteract);
	Input->BindAction(QuickSaveAction, ETriggerEvent::Started, this, &AEWCharacter::DoQuickSave);
	Input->BindAction(QuickLoadAction, ETriggerEvent::Started, this, &AEWCharacter::DoQuickLoad);
}

void AEWCharacter::Move(const FInputActionValue& Value)
{
	const FVector2D Axis = Value.Get<FVector2D>();
	DoMove(Axis.X, Axis.Y);
}

void AEWCharacter::Look(const FInputActionValue& Value)
{
	const FVector2D Axis = Value.Get<FVector2D>();
	DoLook(Axis.X, Axis.Y);
}

void AEWCharacter::DoMove(float Right, float Forward)
{
	if (!GetController())
	{
		return;
	}

	// bewegen ten opzichte van de kijkrichting van de camera, alleen in het horizontale vlak
	const FRotator YawRotation(0.f, GetController()->GetControlRotation().Yaw, 0.f);
	const FRotationMatrix YawMatrix(YawRotation);
	AddMovementInput(YawMatrix.GetUnitAxis(EAxis::X), Forward);
	AddMovementInput(YawMatrix.GetUnitAxis(EAxis::Y), Right);
}

void AEWCharacter::DoLook(float Yaw, float Pitch)
{
	// tijdens lock-on gebruikt de camera-rig de kijk-invoer om van doelwit te wisselen
	if (CameraRig->HandleLookInput(Yaw, Pitch) || !GetController())
	{
		return;
	}

	AddControllerYawInput(Yaw);
	AddControllerPitchInput(Pitch);
}

void AEWCharacter::DoJumpStart()
{
	Jump();
}

void AEWCharacter::DoJumpEnd()
{
	StopJumping();
}

void AEWCharacter::DoSprintStart()
{
	bWantsToSprint = true;
}

void AEWCharacter::DoSprintEnd()
{
	bWantsToSprint = false;
}

void AEWCharacter::DoToggleLockOn()
{
	CameraRig->ToggleLockOn();
}

void AEWCharacter::DoSwapShoulder()
{
	CameraRig->SwapShoulder();
}

void AEWCharacter::DoInteract()
{
	Interactor->Interact();
}

void AEWCharacter::DoQuickSave()
{
	if (UEWSaveSubsystem* Saves = UEWSaveSubsystem::Get(this))
	{
		Saves->SaveToSlot(UEWSaveSubsystem::QuickSlot);
	}
}

void AEWCharacter::DoQuickLoad()
{
	if (UEWSaveSubsystem* Saves = UEWSaveSubsystem::Get(this))
	{
		Saves->LoadFromSlot(UEWSaveSubsystem::QuickSlot);
	}
}

void AEWCharacter::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	UpdateSprintAndStamina(DeltaSeconds);
}

void AEWCharacter::UpdateSprintAndStamina(float DeltaSeconds)
{
	UCharacterMovementComponent* Movement = GetCharacterMovement();
	const float Stamina = Attributes->GetStamina();

	if (bExhausted && Stamina >= SprintRecoverStamina)
	{
		bExhausted = false;
	}

	const bool bMoving = GetVelocity().Size2D() > 10.f;
	// in de lucht blijft de toestand gelijk, zodat een sprintsprong zijn vaart houdt
	if (Movement->IsMovingOnGround())
	{
		const bool bOverburdened = Inventory->IsOverburdened();
		bIsSprinting = bWantsToSprint && !bExhausted && !bOverburdened && bMoving;
		const float TargetSpeed = bIsSprinting ? SprintSpeed : RunSpeed * (bOverburdened ? OverburdenedSpeedScale : 1.f);
		Movement->MaxWalkSpeed = FMath::FInterpConstantTo(Movement->MaxWalkSpeed, TargetSpeed, DeltaSeconds, SpeedBlendRate);
	}
	CameraRig->SetSprinting(bIsSprinting);

	float NewStamina = Stamina;
	if (bIsSprinting)
	{
		TimeSinceSprint = 0.f;
		NewStamina -= SprintStaminaCost * DeltaSeconds;
		if (NewStamina <= 0.f)
		{
			bExhausted = true;
		}
	}
	else
	{
		TimeSinceSprint += DeltaSeconds;
		if (TimeSinceSprint >= StaminaRegenDelay)
		{
			NewStamina += StaminaRegenRate * DeltaSeconds;
		}
	}

	if (NewStamina != Stamina)
	{
		// de attributenset begrenst de waarde tussen 0 en het maximum
		AbilitySystem->SetNumericAttributeBase(UEWAttributeSet::GetStaminaAttribute(), NewStamina);
	}
}
