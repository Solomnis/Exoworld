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
class UEWTraversalComponent;
class UEWClimbComponent;
class UEWSitComponent;
class UEWLadderComponent;
class UEWAppearanceComponent;
class UEWTorchComponent;
class UEWFeelingsComponent;
class UEWTalkComponent;
class UMotionWarpingComponent;
class UInputAction;
class USpringArmComponent;
struct FInputActionValue;

/** Looptempo; de waarden komen overeen met E_Gait van de Motion Matching-AnimBP (Walk/Run/Sprint). */
UENUM(BlueprintType)
enum class EEWGait : uint8
{
	Walk,
	Run,
	Sprint
};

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
	UEWTraversalComponent* GetTraversal() const { return Traversal; }
	UEWClimbComponent* GetClimb() const { return Climb; }
	UEWSitComponent* GetSit() const { return Sit; }
	UEWLadderComponent* GetLadder() const { return Ladder; }
	UEWTalkComponent* GetTalk() const { return Talk; }

	/** True als het personage op dit moment echt sprint (knop vast, genoeg uithoudingsvermogen, in beweging). */
	UFUNCTION(BlueprintPure, Category = "Movement")
	bool IsSprinting() const { return Gait == EEWGait::Sprint; }

	// --- Voor de AnimBP (Motion Matching) ---

	UFUNCTION(BlueprintPure, Category = "Movement")
	EEWGait GetGait() const { return Gait; }

	/** Gait als getal (0 = wandelen, 1 = rennen, 2 = sprinten), handig in Blueprint-selects. */
	UFUNCTION(BlueprintPure, Category = "Movement")
	int32 GetGaitIndex() const { return static_cast<int32>(Gait); }

	/** True als het personage naar de camera gericht blijft (lock-on) i.p.v. naar de looprichting. */
	UFUNCTION(BlueprintPure, Category = "Movement")
	bool IsStrafing() const;

	UFUNCTION(BlueprintPure, Category = "Movement")
	bool WantsToWalk() const { return bWantsToWalk; }
	void SetWantsToWalk(bool bWalk) { bWantsToWalk = bWalk; }

	/** Houding als getal (0 = staan, 1 = hurken), volgorde van E_Stance in de AnimBP. */
	UFUNCTION(BlueprintPure, Category = "Movement")
	int32 GetStanceIndex() const { return bIsCrouched ? 1 : 0; }

	UFUNCTION(BlueprintPure, Category = "Movement")
	bool WantsToSprint() const { return bWantsToSprint; }

	/** Kort na een landing (0,3 s) true; de AnimBP kiest dan een landingsanimatie. */
	UFUNCTION(BlueprintPure, Category = "Movement")
	bool WasJustLanded() const { return bJustLanded; }

	UFUNCTION(BlueprintPure, Category = "Movement")
	FVector GetLandVelocity() const { return LandVelocity; }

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
	void DoPutDown();

	UFUNCTION(BlueprintCallable, Category = "Input")
	virtual void DoQuickSave();

	UFUNCTION(BlueprintCallable, Category = "Input")
	virtual void DoQuickLoad();

	UFUNCTION(BlueprintCallable, Category = "Input")
	virtual void DoToggleWalk();

	UFUNCTION(BlueprintCallable, Category = "Input")
	virtual void DoToggleCrouch();
	void DoToggleTorch();

	/**
	 * Wacht (zonder te vallen) tot er grond onder het personage is en zet het er dan op. Nodig bij World
	 * Partition: bij het starten of na een teleport is het landschap daar soms nog niet geladen, en wie er
	 * eenmaal doorheen valt, komt er niet meer op. SearchAbove: zoek ook zoveel cm boven het personage
	 * (bij een teleport op een onbekende hoogte); dan telt alleen het landschap, niet daken of muren.
	 */
	void WaitForGround(float SearchAbove = 200.f);

	/**
	 * Is er (geladen) grond onder het personage? Zelfde zoekregels als WaitForGround: tot 200 cm erboven telt de eerste
	 * vaste grond, bij hoger zoeken alleen het landschap.
	 */
	bool FindGround(float SearchAbove, FHitResult& OutHit) const;
	/** Als FindGround, maar op een willekeurige plek (bv. een stuk verderop in de looprichting). */
	bool FindGroundAt(const FVector& Here, float SearchAbove, FHitResult& OutHit) const;

	/**
	 * Blijf hangen zonder te vallen en zonder zelf naar grond te zoeken (NPC buiten het geladen gebied: het dagritme
	 * verplaatst hem dan zelf en roept WaitForGround aan zodra er weer grond is).
	 */
	void HoldWithoutGround();

	/** De zwemanimatie die nu speelt (null = niet zwemmen); de AnimInstance neemt hier de benen uit over. */
	const UAnimSequenceBase* GetCurrentSwimAnimation() const { return bSwimming ? CurrentSwimAnimation.Get() : nullptr; }

	/** Bezig met een actie die de beweging zelf stuurt (zitten, ladder, richel, sprong/klim, interactie)? */
	UFUNCTION(BlueprintPure, Category = "Actions")
	bool IsBusyWithAction() const;

protected:
	virtual void PossessedBy(AController* NewController) override;
	virtual void SetupPlayerInputComponent(UInputComponent* PlayerInputComponent) override;
	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;
	virtual void Tick(float DeltaSeconds) override;
	virtual void Landed(const FHitResult& Hit) override;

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

	/** Neerleggen (G / D-pad omlaag): de laatst opgepakte stapel, een stuk tegelijk. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Input")
	TObjectPtr<UInputAction> PutDownAction;

	UPROPERTY(EditAnywhere, Category = "Input")
	TObjectPtr<UInputAction> QuickLoadAction;

	UPROPERTY(EditAnywhere, Category = "Input")
	TObjectPtr<UInputAction> WalkAction;

	UPROPERTY(EditAnywhere, Category = "Input")
	TObjectPtr<UInputAction> CrouchAction;

	/** Fakkel aan/uit (T / D-pad links; setup_torch_input.py). */
	UPROPERTY(EditAnywhere, Category = "Input")
	TObjectPtr<UInputAction> TorchAction;

	// --- Beweging ---

	// Snelheden per looptempo in cm/s: X = vooruit, Y = zijwaarts, Z = achteruit (zijwaarts/achteruit
	// alleen tijdens strafen). Afgestemd op de animaties van het Game Animation Sample; andere waarden
	// laten de voeten glijden.

	UPROPERTY(EditAnywhere, Category = "Movement")
	FVector WalkSpeeds = FVector(200.f, 180.f, 150.f);

	UPROPERTY(EditAnywhere, Category = "Movement")
	FVector RunSpeeds = FVector(500.f, 350.f, 300.f);

	UPROPERTY(EditAnywhere, Category = "Movement")
	FVector SprintSpeeds = FVector(700.f, 700.f, 700.f);

	/** Gehurkt sluipen. */
	UPROPERTY(EditAnywhere, Category = "Movement")
	FVector CrouchSpeeds = FVector(225.f, 200.f, 180.f);

	/** Snelheidsfactor als de inventaris te zwaar is (en dan niet sprinten). */
	UPROPERTY(EditAnywhere, Category = "Movement", meta = (ClampMin = 0, ClampMax = 1))
	float OverburdenedSpeedScale = 0.6f;

	/** Gevoelens van deze NPC (wandeltempo), één keer opgezocht. CalculateMaxSpeed is const. */
	mutable TWeakObjectPtr<UEWFeelingsComponent> FeelingsCache;
	mutable bool bFeelingsLooked = false;

	/** Duwen: snelheid = PushPower / gewicht (30 kg -> 120 cm/s), begrensd; zwaarder dan MaxPushMass gaat niet. */
	UPROPERTY(EditAnywhere, Category = "Movement|Push", meta = (ClampMin = 0))
	float PushPower = 3600.f;

	UPROPERTY(EditAnywhere, Category = "Movement|Push", meta = (ClampMin = 0, Units = "cm/s"))
	float MinPushSpeed = 20.f;

	UPROPERTY(EditAnywhere, Category = "Movement|Push", meta = (ClampMin = 0, Units = "cm/s"))
	float MaxPushSpeed = 150.f;

	UPROPERTY(EditAnywhere, Category = "Movement|Push", meta = (ClampMin = 0, Units = "kg"))
	float MaxPushMass = 150.f;

	/** Versnelling op de grond (cm/s²). */
	UPROPERTY(EditAnywhere, Category = "Movement", meta = (ClampMin = 0))
	float GroundAcceleration = 800.f;

	/** Afremmen met / zonder stuurinvoer (cm/s²). */
	UPROPERTY(EditAnywhere, Category = "Movement", meta = (ClampMin = 0))
	float BrakingWithInput = 500.f;

	UPROPERTY(EditAnywhere, Category = "Movement", meta = (ClampMin = 0))
	float BrakingWithoutInput = 2000.f;

	// --- Uithoudingsvermogen ---

	/** Verbruik tijdens sprinten (punten per seconde). */
	UPROPERTY(EditAnywhere, Category = "Stamina", meta = (ClampMin = 0))
	float SprintStaminaCost = 12.f;

	/** Herstel als je niet sprint (punten per seconde). */
	UPROPERTY(EditAnywhere, Category = "Stamina", meta = (ClampMin = 0))
	float StaminaRegenRate = 10.f;

	/** Wachttijd na het sprinten voordat het herstel begint. */
	UPROPERTY(EditAnywhere, Category = "Stamina", meta = (ClampMin = 0, Units = "s"))
	float StaminaRegenDelay = 1.5f;

	/** Na uitputting pas weer sprinten vanaf deze waarde. */
	UPROPERTY(EditAnywhere, Category = "Stamina", meta = (ClampMin = 0))
	float SprintRecoverStamina = 50.f;

	/** True zolang de sprintknop is ingedrukt. */
	UPROPERTY(VisibleInstanceOnly, BlueprintReadOnly, Category = "Movement")
	bool bWantsToSprint = false;

	/** Wandelen in plaats van rennen (aan/uit). */
	UPROPERTY(VisibleInstanceOnly, BlueprintReadOnly, Category = "Movement")
	bool bWantsToWalk = false;

	/** Waden: waterdiepte (cm) waarbij je het traagst gaat, en de snelheidsfactor daar. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Movement|Water")
	float WadeFullDepth = 120.f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Movement|Water")
	float WadeMinSpeedScale = 0.35f;
	/** Dieper dan dit (cm) kun je niet sprinten. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Movement|Water")
	float WadeNoSprintDepth = 40.f;

	/** Zwemmen: dieper dan Start (cm) begint het, ondieper dan Stop houdt het op. Start ligt boven de diepte waarop de voeten
	 *  van een zwemmer hangen (~130 cm bij SwimCenterOffset -40), zodat 'voeten raken de bodem' niet meteen weer zwemmen wordt. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Movement|Water")
	float SwimStartDepth = 150.f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Movement|Water")
	float SwimStopDepth = 115.f;
	/** Zwemmen houdt ook op als de voeten de bodem raken (grond hoogstens zoveel cm onder de capsule): anders schuurt de
	 *  zwemmer bij een oplopende oever over de bodem op ~120 cm diepte en komt hij er nooit uit (2026-11-21). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Movement|Water")
	float SwimGroundContact = 10.f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Movement|Water")
	float SwimSpeed = 160.f;
	/** Snel zwemmen (sprintknop vast), cm/s. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Movement|Water")
	float SwimSprintSpeed = 260.f;
	/** Slagtempo t.o.v. de animatie bij SwimSpeed; de slag volgt de echte snelheid tussen deze grenzen. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Movement|Water")
	FVector2D SwimStrokeRateRange = FVector2D(0.6f, 1.6f);
	/** Op en neer deinen met de slag (cm, halve slag); stil drijven deint rustiger. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Movement|Water")
	float SwimBobAmplitude = 2.5f;
	/** Hoogte van het capsulemidden t.o.v. het wateroppervlak tijdens het zwemmen (cm; negatief = eronder). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Movement|Water")
	float SwimCenterOffset = -40.f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Movement|Water")
	TObjectPtr<UAnimSequenceBase> SwimIdleAnimation;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Movement|Water")
	TObjectPtr<UAnimSequenceBase> SwimForwardAnimation;

	UPROPERTY(VisibleInstanceOnly, BlueprintReadOnly, Category = "Movement|Water")
	bool bSwimming = false;


	/** Waterdiepte bij de voeten (cm), 0 = droog. Uit de watervlakken met tag EWWater. */
	UPROPERTY(VisibleInstanceOnly, BlueprintReadOnly, Category = "Movement|Water")
	float WaterDepth = 0.f;
	/** Afstand van de voeten tot de grond eronder (cm), voor het uitstappen uit het zwemmen. */
	float WaterGroundGap = 1e6f;

private:
	/** Speler of NPC: speler-onderdelen (interactie, camera, klimmen) aan of uit; zie PossessedBy en BeginPlay. */
	void ApplyControllerRole(bool bPlayer);

	void TryPlaceOnGround(float SearchAbove, int32 Attempt);
	FTimerHandle GroundWaitTimer;

	/** Looptempo, snelheid, remmen en draaien bijwerken; draait vóór de CharacterMovement-tick. */
	void UpdateMovement(float DeltaSeconds);
	void UpdateStamina(float DeltaSeconds);
	/** Honger en kou van de speler (EWPlayerNeeds.cpp, 2026-11-28). */
	void UpdateNeeds(float DeltaSeconds);
	float NeedsCheck = 0.f;
	float NeedsLastSay = -1000.f;
	bool bUnderRoof = false;
	float CalculateMaxSpeed() const;

	/** Duwt een los voorwerp waar je tegenaan loopt met een snelheid die past bij het gewicht. */
	void UpdatePushing();

	/** Waterdiepte meten (elke 0,15 s): object-trace op WorldStatic naar een actor met tag EWWater. */
	void UpdateWater(float DeltaSeconds);
	float WaterCheckTimer = 0.f;
	/** Wateroppervlak (cm) van het water waarin je staat. */
	float WaterLevel = 0.f;
	/** Zwemmen starten/stoppen en drijven op het oppervlak (elke frame). */
	void UpdateSwimming(float DeltaSeconds);
	UPROPERTY(Transient)
	TObjectPtr<UAnimSequenceBase> CurrentSwimAnimation;
	/** De dynamische montage van de huidige zwemanimatie (voor tempo en fase). */
	UPROPERTY(Transient)
	TObjectPtr<class UAnimMontage> CurrentSwimMontage;
	float SwimStrokeRate = 1.f;
	float SwimBobTime = 0.f;
public:
	/** Positie (s) in de zwemanimatie die de armen nu spelen; de benen lezen dezelfde tijd (één ritme). < 0 = onbekend. */
	float GetSwimAnimationTime() const;
private:

	/**
	 * NPC's (niet door een speler bestuurd): animatiedetail naar afstand tot de camera en zichtbaarheid (review top-2).
	 * 0 = alles, 1 = 30 Hz (middelver), 2 = 15 Hz (ver), 3 = niet in beeld (4 Hz). Zie UEWAppearanceComponent::SetAnimDetail.
	 * Console: ew.NPCLOD, ew.NPCLODNear, ew.NPCLODFar.
	 */
	void UpdateNPCDetail();
	int32 NPCDetail = -1;

	/** Duwsnelheid van dit frame (0 = niet aan het duwen). */
	float PushSpeed = 0.f;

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
	TObjectPtr<UEWTraversalComponent> Traversal;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Components", meta = (AllowPrivateAccess = "true"))
	TObjectPtr<UEWClimbComponent> Climb;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Components", meta = (AllowPrivateAccess = "true"))
	TObjectPtr<UEWSitComponent> Sit;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Components", meta = (AllowPrivateAccess = "true"))
	TObjectPtr<UEWLadderComponent> Ladder;

	/** Fakkel in de hand (fase 2, 2026-11-25); zie UEWTorchComponent. */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Components", meta = (AllowPrivateAccess = "true"))
	TObjectPtr<UEWTorchComponent> Torch;

	/** Zichtbaar uiterlijk (MetaHumans) bovenop het spelskelet; zie UEWAppearanceComponent. */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Components", meta = (AllowPrivateAccess = "true"))
	TObjectPtr<UEWAppearanceComponent> Appearance;

	/** Praten (dialoog-v0): alleen actief met een TalkProfile (NPC's); bij de speler leeg. Zie UEWTalkComponent. */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Components", meta = (AllowPrivateAccess = "true"))
	TObjectPtr<UEWTalkComponent> Talk;

	/** Zelfde naam als in het Game Animation Sample; de traversal-montages warpen hiermee naar de randen. */
	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Components", meta = (AllowPrivateAccess = "true"))
	TObjectPtr<UMotionWarpingComponent> MotionWarping;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Components", meta = (AllowPrivateAccess = "true"))
	TObjectPtr<UEWAbilitySystemComponent> AbilitySystem;

	/** Subobject van het personage; de ASC vindt hem daardoor zelf. */
	UPROPERTY()
	TObjectPtr<UEWAttributeSet> Attributes;

	EEWGait Gait = EEWGait::Run;
	bool bJustLanded = false;
	FVector LandVelocity = FVector::ZeroVector;
	FTimerHandle JustLandedTimer;
	bool bExhausted = false;
	float TimeSinceSprint = 0.f;

	/** startbeurs al gegeven (ApplyControllerRole wordt meerdere keren aangeroepen) */
	bool bGotStartPurse = false;
};
