#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "EWCameraRigComponent.generated.h"

class USpringArmComponent;
class UCameraComponent;
class UEWLockOnTargetComponent;
class ACharacter;
class UEWTraversalComponent;

/**
 * Derdepersoonscamera van de speler. Stuurt de SpringArm en Camera van de eigenaar aan:
 * - schoudercamera met wisselen van schouder (vloeiend)
 * - verkennen: na een tijd zonder kijk-invoer draait de camera rustig achter de looprichting
 * - sprinten: iets verder weg en een iets bredere FOV
 * - lock-on: richt op het beste doelwit (UEWLockOnTargetComponent); het personage strafet eromheen
 *
 * De eigenaar moet een ACharacter zijn met een SpringArm- en een Camera-component, en geeft
 * kijk-invoer eerst aan HandleLookInput() door.
 */
UCLASS(ClassGroup = (Exoworld), meta = (BlueprintSpawnableComponent))
class EXOWORLDGAMEPLAY_API UEWCameraRigComponent : public UActorComponent
{
	GENERATED_BODY()

public:
	UEWCameraRigComponent();

	// --- Schouder ---

	/** Camera-offset t.o.v. het draaipunt: Y = naar de schouder, Z = omhoog (cm). */
	UPROPERTY(EditAnywhere, Category = "Camera|Shoulder")
	FVector ShoulderOffset = FVector(0.f, 55.f, 60.f);

	UPROPERTY(EditAnywhere, Category = "Camera|Shoulder", meta = (ClampMin = 0))
	float ShoulderSwapSpeed = 6.f;

	// --- Afstand en FOV ---

	UPROPERTY(EditAnywhere, Category = "Camera|Distance", meta = (ClampMin = 0, Units = "cm"))
	float ExploreArmLength = 320.f;

	UPROPERTY(EditAnywhere, Category = "Camera|Distance", meta = (ClampMin = 0, Units = "cm"))
	float SprintArmLength = 380.f;

	/** Binnen (dak boven het hoofd, 2026-11-28): kortere arm en lagere schouder, zodat de camera niet tegen balken en
	 *  de speler gedrukt wordt (een zwart lichaam vlak voor de lens zette de belichting op zwart). */
	UPROPERTY(EditAnywhere, Category = "Camera|Distance", meta = (ClampMin = 0, Units = "cm"))
	float IndoorArmLength = 200.f;

	UPROPERTY(EditAnywhere, Category = "Camera|Distance", meta = (Units = "cm"))
	float IndoorShoulderZ = 30.f;

	/** Komt de camera dichter bij het hoofd dan dit, dan wordt de speler (en zijn uiterlijk) verborgen. */
	UPROPERTY(EditAnywhere, Category = "Camera|Distance", meta = (ClampMin = 0, Units = "cm"))
	float HideOwnerDistance = 55.f;

	UPROPERTY(EditAnywhere, Category = "Camera|Distance", meta = (ClampMin = 0, Units = "cm"))
	float LockOnArmLength = 360.f;

	UPROPERTY(EditAnywhere, Category = "Camera|Distance", meta = (ClampMin = 5, ClampMax = 170))
	float BaseFOV = 75.f;

	UPROPERTY(EditAnywhere, Category = "Camera|Distance", meta = (ClampMin = 5, ClampMax = 170))
	float SprintFOV = 82.f;

	/** Hoe snel afstand, FOV en offset naar hun doelwaarde gaan (hoger = sneller). */
	UPROPERTY(EditAnywhere, Category = "Camera|Distance", meta = (ClampMin = 0))
	float BlendSpeed = 3.f;

	// --- Verkennen ---

	/** Seconden zonder kijk-invoer voordat de camera zelf achter de looprichting draait. 0 = uit. */
	UPROPERTY(EditAnywhere, Category = "Camera|Explore", meta = (ClampMin = 0, Units = "s"))
	float AutoCenterDelay = 2.5f;

	/** Maximale draaisnelheid van het automatisch centreren (graden per seconde). */
	UPROPERTY(EditAnywhere, Category = "Camera|Explore", meta = (ClampMin = 0))
	float AutoCenterRate = 70.f;

	/** Pitch waar het centreren naartoe gaat (licht omlaag kijkend). */
	UPROPERTY(EditAnywhere, Category = "Camera|Explore", meta = (ClampMin = -89, ClampMax = 89))
	float AutoCenterPitch = -10.f;

	/** Onder deze snelheid wordt niet gecentreerd (stilstaan = vrij rondkijken). */
	UPROPERTY(EditAnywhere, Category = "Camera|Explore", meta = (ClampMin = 0, Units = "cm/s"))
	float AutoCenterMinSpeed = 150.f;

	// --- Lock-on ---

	UPROPERTY(EditAnywhere, Category = "Camera|Lock-On", meta = (ClampMin = 0, Units = "cm"))
	float LockOnRange = 2000.f;

	/** Doelwit verliezen als het verder weg is dan LockOnRange * dit. */
	UPROPERTY(EditAnywhere, Category = "Camera|Lock-On", meta = (ClampMin = 1))
	float LockOnBreakRangeScale = 1.25f;

	/** Seconden zonder zicht op het doelwit voordat de lock-on vervalt. */
	UPROPERTY(EditAnywhere, Category = "Camera|Lock-On", meta = (ClampMin = 0, Units = "s"))
	float LockOnLostSightTime = 1.f;

	/** Alleen doelwitten binnen deze hoek van het kijkcentrum kiezen (graden). */
	UPROPERTY(EditAnywhere, Category = "Camera|Lock-On", meta = (ClampMin = 0, ClampMax = 180))
	float LockOnMaxAngle = 60.f;

	/** Hoe snel de camera naar het doelwit draait (hoger = strakker). */
	UPROPERTY(EditAnywhere, Category = "Camera|Lock-On", meta = (ClampMin = 0))
	float LockOnRotationSpeed = 8.f;

	/** Kijk een stukje onder het doelpunt, zodat speler en doelwit allebei in beeld zijn (graden). */
	UPROPERTY(EditAnywhere, Category = "Camera|Lock-On")
	float LockOnPitchOffset = -8.f;

	/** Kijk-invoer (horizontaal) boven deze waarde wisselt van doelwit. */
	UPROPERTY(EditAnywhere, Category = "Camera|Lock-On", meta = (ClampMin = 0))
	float SwitchTargetThreshold = 2.5f;

	UPROPERTY(EditAnywhere, Category = "Camera|Lock-On", meta = (ClampMin = 0, Units = "s"))
	float SwitchTargetCooldown = 0.35f;

	// --- Parkour ---

	/** Tijdens parkour: hoe ver de camera mag achterblijven en hoe snel hij volgt (rustiger, geen sprongen). */
	UPROPERTY(EditAnywhere, Category = "Camera|Traversal", meta = (ClampMin = 0, Units = "cm"))
	float TraversalLagMaxDistance = 200.f;

	UPROPERTY(EditAnywhere, Category = "Camera|Traversal", meta = (ClampMin = 0))
	float TraversalLagSpeed = 7.f;

	// --- Bediening ---

	/** Geeft true terug als de rig de invoer heeft verwerkt (de eigenaar moet hem dan niet toepassen). */
	bool HandleLookInput(float Yaw, float Pitch);

	UFUNCTION(BlueprintCallable, Category = "Camera")
	void SwapShoulder();

	UFUNCTION(BlueprintCallable, Category = "Camera")
	void ToggleLockOn();

	UFUNCTION(BlueprintCallable, Category = "Camera")
	void ClearLockOn();

	UFUNCTION(BlueprintCallable, Category = "Camera")
	void SetSprinting(bool bInSprinting) { bSprinting = bInSprinting; }

	UFUNCTION(BlueprintPure, Category = "Camera")
	bool IsLockedOn() const { return LockedTarget.IsValid(); }

	UFUNCTION(BlueprintPure, Category = "Camera")
	USceneComponent* GetLockedTarget() const;

protected:
	virtual void BeginPlay() override;
	virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;

private:
	UEWLockOnTargetComponent* FindBestTarget(float PreferredSide) const;
	bool HasLineOfSight(const UEWLockOnTargetComponent* Target) const;
	void SetStrafing(bool bStrafe);
	void UpdateLockOn(float DeltaTime);
	void UpdateAutoCenter(float DeltaTime);
	void UpdateFraming(float DeltaTime);
	void UpdateTraversalMode(float DeltaTime);

	UPROPERTY(Transient)
	TObjectPtr<ACharacter> OwnerCharacter;

	UPROPERTY(Transient)
	TObjectPtr<USpringArmComponent> SpringArm;

	UPROPERTY(Transient)
	TObjectPtr<UCameraComponent> Camera;

	UPROPERTY(Transient)
	TObjectPtr<UEWTraversalComponent> Traversal;

	bool bInTraversalMode = false;
	bool bIndoor = false;
	bool bOwnerHidden = false;
	float IndoorCheck = 0.f;
	float CurrentShoulderZ = -1.f;
	void SetOwnerHidden(bool bHide);
	float NormalLagSpeed = 12.f;
	float NormalLagMaxDistance = 60.f;

	TWeakObjectPtr<UEWLockOnTargetComponent> LockedTarget;

	/** +1 = rechterschouder, -1 = linker. */
	float ShoulderSide = 1.f;
	float CurrentShoulderSide = 1.f;
	float TimeSinceLookInput = 0.f;
	float TimeWithoutSight = 0.f;
	float TimeSinceTargetSwitch = 0.f;
	bool bSprinting = false;

	/** Oriëntatie-instellingen van de beweging van vóór de lock-on, om terug te zetten. */
	bool bSavedOrientToMovement = true;
	bool bSavedUseControllerDesiredRotation = false;
};
