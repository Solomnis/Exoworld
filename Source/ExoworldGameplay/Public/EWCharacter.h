#pragma once

#include "CoreMinimal.h"
#include "AbilitySystemInterface.h"
#include "GameFramework/Character.h"
#include "EWCharacter.generated.h"

class UCameraComponent;
class UEWAbilitySystemComponent;
class UEWAttributeSet;
class UEWCameraRigComponent;
class UEWInteractorComponent;
class UEWInventoryComponent;
class UInputAction;
class USpringArmComponent;
struct FInputActionValue;

/**
 * Het speelbare personage van Exoworld (derde persoon).
 * - Enhanced Input: lopen, kijken, springen, sprinten, lock-on, schouder wisselen
 * - Camera via UEWCameraRigComponent
 * - Gameplay Ability System: UEWAbilitySystemComponent + UEWAttributeSet
 *   (gezondheid, uithoudingsvermogen, honger, kou, angst)
 * - Sprinten kost uithoudingsvermogen; leeg = uitgeput tot er weer genoeg is
 *
 * Mesh en animatie komen uit de Blueprint (BP_ThirdPersonCharacter), niet uit C++.
 */
UCLASS(Abstract)
class EXOWORLDGAMEPLAY_API AEWCharacter : public ACharacter, public IAbilitySystemInterface
{
	GENERATED_BODY()

public:
	AEWCharacter();

	virtual UAbilitySystemComponent* GetAbilitySystemComponent() const override;

	UEWAttributeSet* GetAttributes() const { return Attributes; }
	USpringArmComponent* GetCameraBoom() const { return CameraBoom; }
	UCameraComponent* GetFollowCamera() const { return FollowCamera; }
	UEWCameraRigComponent* GetCameraRig() const { return CameraRig; }
	UEWInteractorComponent* GetInteractor() const { return Interactor; }
	UEWInventoryComponent* GetInventory() const { return Inventory; }

	/** True als het personage op dit moment echt sprint (knop vast, genoeg uithoudingsvermogen, in beweging). */
	UFUNCTION(BlueprintPure, Category = "Movement")
	bool IsSprinting() const { return bIsSprinting; }

	// --- Invoer, ook aan te roepen vanuit UI of Blueprints ---

	UFUNCTION(BlueprintCallable, Category = "Input")
	virtual void DoMove(float Right, float Forward);

	UFUNCTION(BlueprintCallable, Category = "Input")
	virtual void DoLook(float Yaw, float Pitch);

	UFUNCTION(BlueprintCallable, Category = "Input")
	virtual void DoJumpStart();

	UFUNCTION(BlueprintCallable, Category = "Input")
	virtual void DoJumpEnd();

	UFUNCTION(BlueprintCallable, Category = "Input")
	virtual void DoSprintStart();

	UFUNCTION(BlueprintCallable, Category = "Input")
	virtual void DoSprintEnd();

	UFUNCTION(BlueprintCallable, Category = "Input")
	virtual void DoToggleLockOn();

	UFUNCTION(BlueprintCallable, Category = "Input")
	virtual void DoSwapShoulder();

	UFUNCTION(BlueprintCallable, Category = "Input")
	virtual void DoInteract();

	UFUNCTION(BlueprintCallable, Category = "Input")
	virtual void DoQuickSave();

	UFUNCTION(BlueprintCallable, Category = "Input")
	virtual void DoQuickLoad();

protected:
	virtual void PossessedBy(AController* NewController) override;
	virtual void SetupPlayerInputComponent(UInputComponent* PlayerInputComponent) override;
	virtual void Tick(float DeltaSeconds) override;

	void Move(const FInputActionValue& Value);
	void Look(const FInputActionValue& Value);

	// --- Invoeracties (in de Blueprint ingesteld) ---

	UPROPERTY(EditAnywhere, Category = "Input")
	TObjectPtr<UInputAction> JumpAction;

	UPROPERTY(EditAnywhere, Category = "Input")
	TObjectPtr<UInputAction> MoveAction;

	UPROPERTY(EditAnywhere, Category = "Input")
	TObjectPtr<UInputAction> LookAction;

	UPROPERTY(EditAnywhere, Category = "Input")
	TObjectPtr<UInputAction> MouseLookAction;

	UPROPERTY(EditAnywhere, Category = "Input")
	TObjectPtr<UInputAction> SprintAction;

	UPROPERTY(EditAnywhere, Category = "Input")
	TObjectPtr<UInputAction> LockOnAction;

	UPROPERTY(EditAnywhere, Category = "Input")
	TObjectPtr<UInputAction> SwapShoulderAction;

	UPROPERTY(EditAnywhere, Category = "Input")
	TObjectPtr<UInputAction> InteractAction;

	UPROPERTY(EditAnywhere, Category = "Input")
	TObjectPtr<UInputAction> QuickSaveAction;

	UPROPERTY(EditAnywhere, Category = "Input")
	TObjectPtr<UInputAction> QuickLoadAction;

	// --- Beweging ---

	/** Normaal looptempo (~3,5 m/s, rustig rennen). */
	UPROPERTY(EditAnywhere, Category = "Movement", meta = (ClampMin = 0, Units = "cm/s"))
	float RunSpeed = 350.f;

	/** Sprinttempo (~6,5 m/s). */
	UPROPERTY(EditAnywhere, Category = "Movement", meta = (ClampMin = 0, Units = "cm/s"))
	float SprintSpeed = 650.f;

	/** Snelheidsfactor als de inventaris te zwaar is (en dan niet sprinten). */
	UPROPERTY(EditAnywhere, Category = "Movement", meta = (ClampMin = 0, ClampMax = 1))
	float OverburdenedSpeedScale = 0.6f;

	/** Hoe snel de maximale snelheid tussen lopen en sprinten overgaat (cm/s per seconde). */
	UPROPERTY(EditAnywhere, Category = "Movement", meta = (ClampMin = 0))
	float SpeedBlendRate = 900.f;

	// --- Uithoudingsvermogen ---

	/** Verbruik tijdens sprinten (punten per seconde). */
	UPROPERTY(EditAnywhere, Category = "Stamina", meta = (ClampMin = 0))
	float SprintStaminaCost = 12.f;

	/** Herstel als je niet sprint (punten per seconde). */
	UPROPERTY(EditAnywhere, Category = "Stamina", meta = (ClampMin = 0))
	float StaminaRegenRate = 15.f;

	/** Wachttijd na het sprinten voordat het herstel begint. */
	UPROPERTY(EditAnywhere, Category = "Stamina", meta = (ClampMin = 0, Units = "s"))
	float StaminaRegenDelay = 1.f;

	/** Na uitputting pas weer sprinten vanaf deze waarde. */
	UPROPERTY(EditAnywhere, Category = "Stamina", meta = (ClampMin = 0))
	float SprintRecoverStamina = 25.f;

	/** True zolang de sprintknop is ingedrukt. */
	UPROPERTY(VisibleInstanceOnly, BlueprintReadOnly, Category = "Movement")
	bool bWantsToSprint = false;

private:
	void UpdateSprintAndStamina(float DeltaSeconds);

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Components", meta = (AllowPrivateAccess = "true"))
	TObjectPtr<USpringArmComponent> CameraBoom;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Components", meta = (AllowPrivateAccess = "true"))
	TObjectPtr<UCameraComponent> FollowCamera;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Components", meta = (AllowPrivateAccess = "true"))
	TObjectPtr<UEWCameraRigComponent> CameraRig;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Components", meta = (AllowPrivateAccess = "true"))
	TObjectPtr<UEWInteractorComponent> Interactor;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Components", meta = (AllowPrivateAccess = "true"))
	TObjectPtr<UEWInventoryComponent> Inventory;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Components", meta = (AllowPrivateAccess = "true"))
	TObjectPtr<UEWAbilitySystemComponent> AbilitySystem;

	/** Subobject van het personage; de ASC vindt hem daardoor zelf. */
	UPROPERTY()
	TObjectPtr<UEWAttributeSet> Attributes;

	bool bIsSprinting = false;
	bool bExhausted = false;
	float TimeSinceSprint = 0.f;
};
