// Copyright Epic Games, Inc. All Rights Reserved.

#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Character.h"
#include "Logging/LogMacros.h"
#include "ExoWorldCharacter.generated.h"

class USpringArmComponent;
class UCameraComponent;
class UEWCameraRigComponent;
class UInputAction;
struct FInputActionValue;

DECLARE_LOG_CATEGORY_EXTERN(LogTemplateCharacter, Log, All);

/**
 *  A simple player-controllable third person character
 *  Implements a controllable orbiting camera
 */
UCLASS(abstract)
class AExoWorldCharacter : public ACharacter
{
	GENERATED_BODY()

	/** Camera boom positioning the camera behind the character */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Components", meta = (AllowPrivateAccess = "true"))
	USpringArmComponent* CameraBoom;

	/** Follow camera */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Components", meta = (AllowPrivateAccess = "true"))
	UCameraComponent* FollowCamera;

	/** Drives the boom and camera: shoulder, exploration auto-center, sprint framing, lock-on */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category="Components", meta = (AllowPrivateAccess = "true"))
	UEWCameraRigComponent* CameraRig;

protected:

	/** Jump Input Action */
	UPROPERTY(EditAnywhere, Category="Input")
	UInputAction* JumpAction;

	/** Move Input Action */
	UPROPERTY(EditAnywhere, Category="Input")
	UInputAction* MoveAction;

	/** Look Input Action */
	UPROPERTY(EditAnywhere, Category="Input")
	UInputAction* LookAction;

	/** Mouse Look Input Action */
	UPROPERTY(EditAnywhere, Category="Input")
	UInputAction* MouseLookAction;

	/** Sprint Input Action (hold) */
	UPROPERTY(EditAnywhere, Category="Input")
	UInputAction* SprintAction;

	/** Lock-On Input Action (toggle) */
	UPROPERTY(EditAnywhere, Category="Input")
	UInputAction* LockOnAction;

	/** Swap Shoulder Input Action */
	UPROPERTY(EditAnywhere, Category="Input")
	UInputAction* SwapShoulderAction;

	/** Normal running speed in cm/s (~3.5 m/s, a relaxed run) */
	UPROPERTY(EditAnywhere, Category="Movement", meta = (ClampMin = 0, Units = "cm/s"))
	float RunSpeed = 350.f;

	/** Sprint speed in cm/s (~6.5 m/s, a fast but not Olympic sprint) */
	UPROPERTY(EditAnywhere, Category="Movement", meta = (ClampMin = 0, Units = "cm/s"))
	float SprintSpeed = 650.f;

	/** How fast the max speed blends between run and sprint, in cm/s per second */
	UPROPERTY(EditAnywhere, Category="Movement", meta = (ClampMin = 0))
	float SpeedBlendRate = 900.f;

	/** True while the sprint input is held */
	UPROPERTY(VisibleInstanceOnly, BlueprintReadOnly, Category="Movement")
	bool bWantsToSprint = false;

public:

	/** Constructor */
	AExoWorldCharacter();	

protected:

	/** Initialize input action bindings */
	virtual void SetupPlayerInputComponent(class UInputComponent* PlayerInputComponent) override;

	/** Blends the max walk speed towards the run or sprint speed */
	virtual void Tick(float DeltaSeconds) override;

protected:

	/** Called for movement input */
	void Move(const FInputActionValue& Value);

	/** Called for looking input */
	void Look(const FInputActionValue& Value);

public:

	/** Handles move inputs from either controls or UI interfaces */
	UFUNCTION(BlueprintCallable, Category="Input")
	virtual void DoMove(float Right, float Forward);

	/** Handles look inputs from either controls or UI interfaces */
	UFUNCTION(BlueprintCallable, Category="Input")
	virtual void DoLook(float Yaw, float Pitch);

	/** Handles jump pressed inputs from either controls or UI interfaces */
	UFUNCTION(BlueprintCallable, Category="Input")
	virtual void DoJumpStart();

	/** Handles jump pressed inputs from either controls or UI interfaces */
	UFUNCTION(BlueprintCallable, Category="Input")
	virtual void DoJumpEnd();

	/** Handles sprint pressed inputs from either controls or UI interfaces */
	UFUNCTION(BlueprintCallable, Category="Input")
	virtual void DoSprintStart();

	/** Handles sprint released inputs from either controls or UI interfaces */
	UFUNCTION(BlueprintCallable, Category="Input")
	virtual void DoSprintEnd();

	/** Handles lock-on toggle inputs from either controls or UI interfaces */
	UFUNCTION(BlueprintCallable, Category="Input")
	virtual void DoToggleLockOn();

	/** Handles shoulder swap inputs from either controls or UI interfaces */
	UFUNCTION(BlueprintCallable, Category="Input")
	virtual void DoSwapShoulder();

public:

	/** Returns CameraBoom subobject **/
	FORCEINLINE class USpringArmComponent* GetCameraBoom() const { return CameraBoom; }

	/** Returns FollowCamera subobject **/
	FORCEINLINE class UCameraComponent* GetFollowCamera() const { return FollowCamera; }

	/** Returns CameraRig subobject **/
	FORCEINLINE UEWCameraRigComponent* GetCameraRig() const { return CameraRig; }
};

