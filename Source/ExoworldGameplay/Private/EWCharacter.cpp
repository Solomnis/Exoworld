#include "EWCharacter.h"
#include "EWItemDefinition.h"

#include "Camera/CameraComponent.h"
#include "Components/CapsuleComponent.h"
#include "EnhancedInputComponent.h"
#include "EWAbilitySystemComponent.h"
#include "EWAttributeSet.h"
#include "EWCameraRigComponent.h"
#include "EWInteractableComponent.h"
#include "EWInteractorComponent.h"
#include "EWInventoryComponent.h"
#include "EWSaveSubsystem.h"
#include "EWClimbComponent.h"
#include "EWSitComponent.h"
#include "EWLadderComponent.h"
#include "EWAppearanceComponent.h"
#include "EWReadable.h"
#include "EWTalkComponent.h"
#include "EWPushable.h"
#include "EWWaterSubsystem.h"
#include "Camera/PlayerCameraManager.h"
#include "EngineUtils.h"
#include "GameFramework/PlayerController.h"
#include "EWTraversalComponent.h"
#include "MotionWarpingComponent.h"
#include "ExoworldCore.h"
#include "EWTorchComponent.h"
#include "EWFeelingsComponent.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/Controller.h"
#include "GameFramework/SpringArmComponent.h"
#include "InputActionValue.h"
#include "KismetAnimationLibrary.h"
#include "TimerManager.h"
#include "Animation/AnimInstance.h"
#include "Animation/AnimMontage.h"
#include "Animation/AnimSequenceBase.h"
#include "UObject/ConstructorHelpers.h"
#include "Engine/Engine.h"
#include "Engine/World.h"
#include "HAL/IConsoleManager.h"

static TAutoConsoleVariable<bool> CVarEWWaterDebug(TEXT("ew.WaterDebug"), false, TEXT("Waterdiepte en waadsnelheid in beeld tonen."));
// Wandeltempo NPC's (2026-11-21, roadmap "NPC-loopanimatie", gemeten met ew.NPCGait): 200 cm/s = 7,2 km/u met passen van 1 m
// (stevig doorstappen); 140 = 1,6 stappen/s, passen 86 cm, standvoet glijdt het minst. Onder ~120 worden de passen weer
// korter en sneller (begin van trippelen). Per NPC +-7 % (vast per naam).
static TAutoConsoleVariable<float> CVarEWNPCWalkScale(TEXT("ew.NPCWalkScale"), 0.7f,
	TEXT("Wandeltempo van NPC's t.o.v. de speler (WalkSpeeds, 200 cm/s); 0,7 = ~140 cm/s, per NPC +-7 %."));
static TAutoConsoleVariable<bool> CVarEWNPCLOD(TEXT("ew.NPCLOD"), true,
	TEXT("Animatiedetail van NPC's naar afstand en zichtbaarheid (1) of altijd volledig (0)."));
// 2026-11-13: 2500/6000 -> 1200/3000 (Markt: game thread -1,3 ms; 30 Hz vanaf 12 m valt op loopafstand niet op)
static TAutoConsoleVariable<float> CVarEWNPCLODNear(TEXT("ew.NPCLODNear"), 1200.f,
	TEXT("NPC-LOD: tot deze afstand (cm) tot de camera volledig animatiedetail, daarna 30 Hz."));
static TAutoConsoleVariable<float> CVarEWNPCLODFar(TEXT("ew.NPCLODFar"), 3000.f,
	TEXT("NPC-LOD: vanaf deze afstand (cm) tot de camera 15 Hz. Niet in beeld: 4 Hz."));

AEWCharacter::AEWCharacter()
{
	// Tick: looptempo, beweging en uithoudingsvermogen (vóór de CharacterMovement, zie BeginPlay)
	PrimaryActorTick.bCanEverTick = true;

	GetCapsuleComponent()->InitCapsuleSize(42.f, 96.f);

	// zwemmen: animaties uit de FreeAnimationLibrary (compatibel skelet, net als ladder en zitten)
	static ConstructorHelpers::FObjectFinder<UAnimSequenceBase> SwimIdle(TEXT("/Game/FreeAnimationLibrary/Animations/Swim/anim_SwimIdle.anim_SwimIdle"));
	static ConstructorHelpers::FObjectFinder<UAnimSequenceBase> SwimFwd(TEXT("/Game/FreeAnimationLibrary/Animations/Swim/anim_Swim_Surface_Fwd.anim_Swim_Surface_Fwd"));
	SwimIdleAnimation = SwimIdle.Object;
	SwimForwardAnimation = SwimFwd.Object;

	// de controller draait alleen de camera; het personage draait naar de looprichting
	bUseControllerRotationPitch = false;
	bUseControllerRotationYaw = false;
	bUseControllerRotationRoll = false;

	UCharacterMovementComponent* Movement = GetCharacterMovement();
	Movement->bOrientRotationToMovement = true;
	// negatieve draaisnelheid = direct; de Motion Matching-animaties laten het draaien zien
	Movement->RotationRate = FRotator(0.f, -1.f, 0.f);
	Movement->JumpZVelocity = 500.f;
	Movement->AirControl = 0.35f;
	Movement->MaxWalkSpeed = RunSpeeds.X;
	Movement->MaxAcceleration = GroundAcceleration;
	Movement->MinAnalogWalkSpeed = 20.f;
	Movement->GroundFriction = 5.f;
	Movement->BrakingDecelerationWalking = BrakingWithoutInput;
	Movement->BrakingDecelerationFalling = 1500.f;
	Movement->bUseSeparateBrakingFriction = true;
	Movement->GetNavAgentPropertiesRef().bCanCrouch = true;
	Movement->SetCrouchedHalfHeight(60.f);
	// losse voorwerpen duwen doet UpdatePushing zelf: de duw van de engine hangt af van de framerate (een duwtje per
	// frame met contact) en kreeg een stilstaande kist in het spel nauwelijks in beweging
	Movement->bEnablePhysicsInteraction = false;
	// Tickvolgorde: dit personage (looptempo, maximale snelheid) vóór de beweging (BeginPlay). Standaard laat de engine
	// de eigenaar juist NA de beweging tikken (bTickBeforeOwner, UMovementComponent::RegisterComponentTickFunctions);
	// beide tegelijk is een cyclus -> elke frame 'LogTick: ... CharMoveComp ... would form a cycle' (bij elk personage).
	Movement->bTickBeforeOwner = false;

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
	Traversal = CreateDefaultSubobject<UEWTraversalComponent>(TEXT("Traversal"));
	Climb = CreateDefaultSubobject<UEWClimbComponent>(TEXT("Climb"));
	Sit = CreateDefaultSubobject<UEWSitComponent>(TEXT("Sit"));
	Ladder = CreateDefaultSubobject<UEWLadderComponent>(TEXT("Ladder"));
	Appearance = CreateDefaultSubobject<UEWAppearanceComponent>(TEXT("Appearance"));
	Talk = CreateDefaultSubobject<UEWTalkComponent>(TEXT("Talk"));
	Torch = CreateDefaultSubobject<UEWTorchComponent>(TEXT("Torch"));
	MotionWarping = CreateDefaultSubobject<UMotionWarpingComponent>(TEXT("MotionWarping"));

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
	ApplyControllerRole(NewController && NewController->IsPlayerController());
}

void AEWCharacter::ApplyControllerRole(bool bPlayer)
{
	// Let op: geplaatste NPC's worden al in PostInitializeComponents bezeten, vóórdat de tickfuncties in BeginPlay
	// geregistreerd worden; die registratie zet de tick weer aan (bStartWithTickEnabled). Daarom roept BeginPlay dit nog eens aan.
	// NPC (AI-controller): geen interactie zoeken en geen camera-rig; dat is werk voor de speler
	Interactor->SetComponentTickEnabled(bPlayer);
	CameraRig->SetComponentTickEnabled(bPlayer);
	// review 2026-11-06 (NPC-1 stap 1, NPC-6): een NPC heeft geen camera nodig (de SpringArm deed elke frame een sweep)
	// en grijpt niet vanzelf richels (de AI kan niet optrekken of loslaten -> bleef hangen)
	CameraBoom->SetComponentTickEnabled(bPlayer);
	CameraBoom->bDoCollisionTest = bPlayer;   // speler: zoals UEWCameraRigComponent::BeginPlay
	Climb->SetComponentTickEnabled(bPlayer);
	if (bPlayer)
	{
		// startbeurs (2026-11-27, kopen op de markt): eenmalig 10 stuivers als de beurs leeg is ❓ later verdienen/vinden
		static const FSoftObjectPath CoinPath(TEXT("/Game/Exoworld/Shared/Data/Items/DA_Item_Stuiver.DA_Item_Stuiver"));
		if (UEWItemDefinition* Coin = Cast<UEWItemDefinition>(CoinPath.TryLoad()); Coin && Inventory && !bGotStartPurse && GetWorld() && GetWorld()->IsGameWorld())
		{
			bGotStartPurse = true;
			if (Inventory->CountItem(Coin) == 0)
			{
				Inventory->AddItem(Coin, 10);
			}
		}
		// (weer) een speler: volledig animatiedetail (de NPC-LOD in UpdateNPCDetail geldt alleen voor AI)
		NPCDetail = -1;
		Appearance->SetAnimDetail(0);
		Appearance->SetFarCulled(false);
	}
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
	Input->BindAction(PutDownAction, ETriggerEvent::Started, this, &AEWCharacter::DoPutDown);
	Input->BindAction(QuickSaveAction, ETriggerEvent::Started, this, &AEWCharacter::DoQuickSave);
	Input->BindAction(QuickLoadAction, ETriggerEvent::Started, this, &AEWCharacter::DoQuickLoad);
	Input->BindAction(WalkAction, ETriggerEvent::Started, this, &AEWCharacter::DoToggleWalk);
	Input->BindAction(CrouchAction, ETriggerEvent::Started, this, &AEWCharacter::DoToggleCrouch);
	if (TorchAction)
	{
		Input->BindAction(TorchAction, ETriggerEvent::Started, this, &AEWCharacter::DoToggleTorch);
	}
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
	// zittend: vooruit = opstaan
	if (Sit->IsSeated())
	{
		if (Forward > 0.5f)
		{
			Sit->StandUp();
		}
		return;
	}
	// op een ladder: vooruit = omhoog, achteruit = omlaag
	if (Ladder->IsOnLadder())
	{
		Ladder->HandleMoveInput(Right, Forward, bWantsToSprint);
		return;
	}
	// aan een richel: links/rechts schuiven, vooruit optrekken
	if (Climb->IsClimbing())
	{
		Climb->HandleMoveInput(Right, Forward);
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
	// zittend: opstaan
	if (Sit->IsSeated())
	{
		Sit->StandUp();
		return;
	}
	// op een ladder: springen doet niets (omhoog klimmen gaat met vooruit)
	if (Ladder->IsOnLadder())
	{
		return;
	}
	// aan een richel: optrekken; kan dat niet (schuin dak, te weinig ruimte), dan loslaten zodat je nooit vastzit
	if (Climb->IsClimbing())
	{
		if (!Climb->TryClimbUp() && Climb->IsHanging())
		{
			Climb->Drop();
		}
		return;
	}
	// tijdens het uitlijnen of een oppak-animatie: niet springen (vecht met de uitlijning)
	if (Interactor->IsBusy())
	{
		return;
	}
	// eerst kijken of er iets is om over te springen of op te klimmen, dan of er een hoge richel te grijpen is
	if (Traversal->IsTraversing() || Traversal->TryTraversal() || Climb->TryGrabLedge(true))
	{
		return;
	}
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
	// leespaneel open: de interactietoets sluit het (en doet verder niets)
	if (AEWReadable::CloseOpenReadable(GetWorld()))
	{
		return;
	}
	// zittend: E = opstaan
	if (Sit->IsSeated())
	{
		Sit->StandUp();
		return;
	}
	// op een ladder, aan een richel of midden in een sprong/klim: geen interactie
	if (Ladder->IsOnLadder() || Climb->IsClimbing() || Traversal->IsTraversing())
	{
		return;
	}
	Interactor->Interact();
}

static FAutoConsoleCommandWithWorldAndArgs GEWTestECommand(
	TEXT("ew.TestE"),
	TEXT("ew.TestE - precies wat de interactietoets (E) doet, vanaf waar de speler staat en kijkt; logt wat er in beeld is."),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		APlayerController* PC = World ? World->GetFirstPlayerController() : nullptr;
		AEWCharacter* Character = PC ? Cast<AEWCharacter>(PC->GetPawn()) : nullptr;
		const UEWInteractorComponent* Interactor = Character ? Character->FindComponentByClass<UEWInteractorComponent>() : nullptr;
		if (!Interactor)
		{
			return;
		}
		const UEWInteractableComponent* Target = Interactor->GetFocus();
		UE_LOG(LogExoworld, Display, TEXT("[EW] ew.TestE: %s (%s)"), Target ? *Target->GetPromptText().ToString() : TEXT("niets in beeld"),
			Target ? *GetNameSafe(Target->GetOwner()) : TEXT("-"));
		Character->DoInteract();
	}));

void AEWCharacter::DoPutDown()
{
	if (Sit->IsSeated() || Ladder->IsOnLadder() || Climb->IsClimbing())
	{
		return;
	}
	Interactor->PutDown();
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

void AEWCharacter::DoToggleWalk()
{
	bWantsToWalk = !bWantsToWalk;
}

void AEWCharacter::DoToggleTorch()
{
	if (Torch)
	{
		Torch->Toggle();
	}
}

void AEWCharacter::DoToggleCrouch()
{
	// op een ladder: loslaten
	if (Ladder->IsOnLadder())
	{
		Ladder->Dismount();
		return;
	}
	// aan een richel: loslaten
	if (Climb->IsClimbing())
	{
		Climb->Drop();
		return;
	}
	// zittend, tijdens een interactie of sprong/klim, of zwemmend: niet hurken
	if (Sit->IsSeated() || Interactor->IsBusy() || Traversal->IsTraversing() || bSwimming)
	{
		return;
	}
	if (bIsCrouched)
	{
		UnCrouch();
	}
	else
	{
		Crouch();
	}
}

bool AEWCharacter::IsStrafing() const
{
	return GetCharacterMovement()->bUseControllerDesiredRotation;
}

void AEWCharacter::BeginPlay()
{
	Super::BeginPlay();
	// eerst dit personage (looptempo, maximale snelheid), dan de beweging, dan de animatie. De omgekeerde afhankelijkheid
	// van de engine (bTickBeforeOwner) eerst weghalen: geplaatste instanties/blueprints kunnen die nog aan hebben staan.
	UCharacterMovementComponent* Movement = GetCharacterMovement();
	Movement->bTickBeforeOwner = false;
	PrimaryActorTick.RemovePrerequisite(Movement, Movement->PrimaryComponentTick);
	Movement->AddTickPrerequisiteActor(this);
	GetMesh()->AddTickPrerequisiteActor(this);
	// al bezeten (zie ApplyControllerRole): de rol opnieuw toepassen nu de tickfuncties geregistreerd zijn
	if (GetController())
	{
		ApplyControllerRole(IsPlayerControlled());
	}
	WaitForGround();
	// water: UEWWaterSubsystem houdt de watervlakken bij (ook bij World Partition-cellen), zie UpdateWater
	// NPC's niet allemaal in dezelfde frame hun water meten
	WaterCheckTimer = FMath::FRandRange(0.f, 0.15f);
}

void AEWCharacter::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
	Super::EndPlay(EndPlayReason);
}

void AEWCharacter::WaitForGround(float SearchAbove)
{
	GetWorldTimerManager().ClearTimer(GroundWaitTimer);
	TryPlaceOnGround(SearchAbove, 0);
}

void AEWCharacter::HoldWithoutGround()
{
	GetWorldTimerManager().ClearTimer(GroundWaitTimer);
	UCharacterMovementComponent* Movement = GetCharacterMovement();
	Movement->StopMovementImmediately();
	Movement->DisableMovement();
}

bool AEWCharacter::FindGround(float SearchAbove, FHitResult& OutHit) const
{
	return FindGroundAt(GetActorLocation(), SearchAbove, OutHit);
}

bool AEWCharacter::FindGroundAt(const FVector& Here, float SearchAbove, FHitResult& OutHit) const
{
	const FVector From = Here + FVector(0.f, 0.f, SearchAbove);
	const FVector To = Here - FVector(0.f, 0.f, 20000.f);
	FCollisionQueryParams Params(SCENE_QUERY_STAT(EWWaitForGround), false, this);

	// bij zoeken van boven: alleen het landschap (anders landt hij op een dak); anders de eerste vaste grond.
	// Een multi-trace stopt bij de eerste blokkerende hit (dak, boom), dus herhaald tracen en die negeren.
	for (int32 Step = 0; Step < 16; ++Step)
	{
		if (!GetWorld()->LineTraceSingleByChannel(OutHit, From, To, ECC_Visibility, Params))
		{
			break;
		}
		const bool bLandscape = OutHit.GetComponent() && OutHit.GetComponent()->GetClass()->GetName().Contains(TEXT("Landscape"));
		if (SearchAbove <= 200.f || bLandscape)
		{
			return true;
		}
		Params.AddIgnoredComponent(OutHit.GetComponent());
	}
	return false;
}

void AEWCharacter::TryPlaceOnGround(float SearchAbove, int32 Attempt)
{
	UCharacterMovementComponent* Movement = GetCharacterMovement();
	const float HalfHeight = GetCapsuleComponent()->GetScaledCapsuleHalfHeight();
	const FVector Here = GetActorLocation();
	FHitResult Hit;
	const FHitResult* Ground = FindGround(SearchAbove, Hit) ? &Hit : nullptr;

	if (Ground)
	{
		if (Ground->ImpactPoint.Z > Here.Z - HalfHeight - 1.f || SearchAbove > 200.f)
		{
			SetActorLocation(Ground->ImpactPoint + FVector(0.f, 0.f, HalfHeight + 2.f), false, nullptr, ETeleportType::TeleportPhysics);
		}
		if (Movement->MovementMode == MOVE_None)
		{
			Movement->SetMovementMode(MOVE_Falling);
		}
		if (Attempt > 0)
		{
			UE_LOG(LogExoworld, Display, TEXT("Grond geladen na %.1f s, speler op %s"), Attempt * 0.1f, *GetActorLocation().ToCompactString());
		}
		return;
	}

	// nog geen grond: stil blijven hangen en het zo opnieuw proberen (max. 30 s)
	if (Attempt == 0)
	{
		Movement->StopMovementImmediately();
		Movement->DisableMovement();
	}
	if (Attempt < 300)
	{
		GetWorldTimerManager().SetTimer(GroundWaitTimer, FTimerDelegate::CreateWeakLambda(this, [this, SearchAbove, Attempt]
		{
			TryPlaceOnGround(SearchAbove, Attempt + 1);
		}), 0.1f, false);
	}
	else
	{
		UE_LOG(LogExoworld, Warning, TEXT("Na 30 s nog geen grond onder %s; beweging weer aan"), *Here.ToCompactString());
		Movement->SetMovementMode(MOVE_Falling);
	}
}

void AEWCharacter::Landed(const FHitResult& Hit)
{
	Super::Landed(Hit);
	LandVelocity = GetCharacterMovement()->Velocity;
	bJustLanded = true;
	GetWorldTimerManager().SetTimer(JustLandedTimer, FTimerDelegate::CreateWeakLambda(this, [this] { bJustLanded = false; }), 0.3f, false);
}

void AEWCharacter::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	const bool bPlayer = IsPlayerControlled();
	if (bPlayer)
	{
		UpdatePushing();   // NPC's duwen geen kisten (scheelt een trace per frame per NPC)
	}
	else
	{
		PushSpeed = 0.f;
		UpdateNPCDetail();
		Appearance->TickAnimRate(DeltaSeconds);
	}
	UpdateWater(DeltaSeconds);
	UpdateSwimming(DeltaSeconds);
	// lock-on loslaten bij acties die zelf de draairichting bepalen (anders draait hij naar het doelwit op de bank e.d.)
	if (CameraRig->IsLockedOn() && IsBusyWithAction())
	{
		CameraRig->ClearLockOn();
	}
	UpdateMovement(DeltaSeconds);
	UpdateStamina(DeltaSeconds);
	UpdateNeeds(DeltaSeconds);
}

void AEWCharacter::UpdateMovement(float DeltaSeconds)
{
	UCharacterMovementComponent* Movement = GetCharacterMovement();
	const bool bHasInput = !Movement->GetCurrentAcceleration().IsNearlyZero();

	if (bExhausted && Attributes->GetStamina() >= SprintRecoverStamina)
	{
		bExhausted = false;
	}

	// in de lucht blijft het tempo gelijk, zodat een sprintsprong zijn vaart houdt
	if (Movement->IsMovingOnGround())
	{
		// sprinten kan alleen ongeveer in de kijkrichting (zoals het Game Animation Sample)
		const float TurnAngle = bHasInput ? FMath::Abs(FMath::FindDeltaAngleDegrees(GetActorRotation().Yaw, Movement->GetCurrentAcceleration().Rotation().Yaw)) : 180.f;
		const bool bCanSprint = bWantsToSprint && WaterDepth < WadeNoSprintDepth && !bExhausted && !Inventory->IsOverburdened() && bHasInput && (!IsStrafing() || TurnAngle < 50.f);
		Gait = bCanSprint ? EEWGait::Sprint : (bWantsToWalk ? EEWGait::Walk : EEWGait::Run);
		// wie gaat sprinten, staat op
		if (bCanSprint && bIsCrouched)
		{
			UnCrouch();
		}
	}
	CameraRig->SetSprinting(Gait == EEWGait::Sprint);

	Movement->MaxAcceleration = GroundAcceleration;
	Movement->BrakingDecelerationWalking = bHasInput ? BrakingWithInput : BrakingWithoutInput;
	Movement->BrakingFriction = bHasInput ? 0.f : 3.f;
	Movement->MaxWalkSpeed = CalculateMaxSpeed();
	Movement->MaxWalkSpeedCrouched = CalculateMaxSpeed();
	// in de lucht langzaam draaien, op de grond direct (de animatie toont de draai)
	Movement->RotationRate = FRotator(0.f, Movement->IsFalling() ? 200.f : -1.f, 0.f);
}

float AEWCharacter::CalculateMaxSpeed() const
{
	const FVector& Speeds = bIsCrouched ? CrouchSpeeds
		: Gait == EEWGait::Sprint ? SprintSpeeds : (Gait == EEWGait::Walk ? WalkSpeeds : RunSpeeds);
	float Speed = Speeds.X;

	// tijdens strafen: vooruit -> zijwaarts -> achteruit naar gelang de hoek tussen looprichting en lichaam
	if (IsStrafing())
	{
		const float Angle = FMath::Abs(UKismetAnimationLibrary::CalculateDirection(GetVelocity(), GetActorRotation()));
		Speed = Angle <= 90.f ? FMath::GetMappedRangeValueClamped(FVector2D(0.f, 90.f), FVector2D(Speeds.X, Speeds.Y), Angle)
		                      : FMath::GetMappedRangeValueClamped(FVector2D(90.f, 180.f), FVector2D(Speeds.Y, Speeds.Z), Angle);
	}
	Speed *= Inventory->IsOverburdened() ? OverburdenedSpeedScale : 1.f;
	if (Gait == EEWGait::Walk && !IsPlayerControlled())
	{
		const float Personal = 0.93f + 0.14f * static_cast<float>(GetTypeHash(GetName()) % 1000u) / 999.f;
		Speed *= CVarEWNPCWalkScale.GetValueOnGameThread() * Personal;
		if (!FeelingsCache.IsValid() && !bFeelingsLooked)
		{
			bFeelingsLooked = true;
			FeelingsCache = FindComponentByClass<UEWFeelingsComponent>();
		}
		if (const UEWFeelingsComponent* Feelings = FeelingsCache.Get())
		{
			Speed *= Feelings->GetWalkSpeedScale();   // gevoelens stap 4: energy/stemming in het tempo
		}
	}
	// waden: hoe dieper, hoe trager (zwemmen bestaat nog niet)
	Speed *= FMath::Lerp(1.f, WadeMinSpeedScale, FMath::Clamp(WaterDepth / WadeFullDepth, 0.f, 1.f));
	// tijdens het duwen loop je mee met het voorwerp
	return PushSpeed > 0.f ? FMath::Min(Speed, PushSpeed + 10.f) : Speed;
}

void AEWCharacter::UpdateWater(float DeltaSeconds)
{
	WaterCheckTimer -= DeltaSeconds;
	if (WaterCheckTimer > 0.f)
	{
		return;
	}
	WaterCheckTimer = 0.15f;
	// Water (setup_hattem_water.py): actors met tag EWWater, vlak op peil = actor-Z, zonder botsing. Diepte = peil min
	// grond, als de voeten binnen de omtrek van het vlak staan en de grond lager ligt dan het peil.
	// De lijst met watervlakken houdt UEWWaterSubsystem bij (één zoektocht bij de start, daarna per WP-cel).
	const UEWWaterSubsystem* Water = GetWorld()->GetSubsystem<UEWWaterSubsystem>();
	float Depth = 0.f;
	WaterGroundGap = 1e6f;
	if (Water && Water->GetNumSurfaces() > 0)
	{
		const FVector Feet = GetActorLocation() - FVector(0.f, 0.f, GetCapsuleComponent()->GetScaledCapsuleHalfHeight());
		FHitResult Ground;
		FCollisionQueryParams Params(SCENE_QUERY_STAT(EWWater), false, this);
		if (GetWorld()->LineTraceSingleByChannel(Ground, Feet + FVector(0.f, 0.f, 50.f), Feet - FVector(0.f, 0.f, 400.f), ECC_Visibility, Params))
		{
			Depth = Water->GetWaterDepth(Feet, Ground.ImpactPoint.Z, WaterLevel);
			WaterGroundGap = Feet.Z - Ground.ImpactPoint.Z;
		}
	}
	WaterDepth = Depth;
	if (CVarEWWaterDebug.GetValueOnGameThread() && GEngine)
	{
		UE_LOG(LogExoworld, Display, TEXT("[EW] waden: diepte %.0f cm, snelheid %.0f cm/s"), WaterDepth, GetVelocity().Size2D());
		GEngine->AddOnScreenDebugMessage(0x45570002, 0.3f, FColor::Cyan,
			FString::Printf(TEXT("water %.0f cm, snelheid x%.2f"), WaterDepth, FMath::Lerp(1.f, WadeMinSpeedScale, FMath::Clamp(WaterDepth / WadeFullDepth, 0.f, 1.f))));
	}
}

void AEWCharacter::UpdateSwimming(float DeltaSeconds)
{
	UCharacterMovementComponent* Movement = GetCharacterMovement();
	UAnimInstance* Anim = GetMesh() ? GetMesh()->GetAnimInstance() : nullptr;
	// aan een richel of op een ladder: niet (meer) zwemmen; Climb/Ladder bepalen de beweging
	if (Climb->IsClimbing() || Ladder->IsOnLadder())
	{
		if (bSwimming)
		{
			bSwimming = false;
			if (Anim)
			{
				Anim->StopSlotAnimation(0.2f, TEXT("DefaultSlot"));
			}
			CurrentSwimAnimation = nullptr;
			CurrentSwimMontage = nullptr;
		}
		return;
	}
	if (!bSwimming)
	{
		if (WaterDepth > SwimStartDepth && (Movement->IsMovingOnGround() || Movement->IsFalling()))
		{
			bSwimming = true;
			if (bIsCrouched)
			{
				UnCrouch();
			}
			// Geen water-volume: vliegen zonder zwaartekracht en zelf op het oppervlak houden (zie hieronder)
			Movement->SetMovementMode(MOVE_Flying);
			CurrentSwimAnimation = nullptr;
			CurrentSwimMontage = nullptr;
			UE_LOG(LogExoworld, Display, TEXT("[EW] zwemmen: begint (diepte %.0f cm)"), WaterDepth);
		}
		return;
	}
	// uitstappen: ondiep genoeg, of de voeten raken de (oplopende) bodem; dan lopen/waden, de oever op. Alleen waar je ook
	// staand niet weer zou gaan zwemmen (< SwimStartDepth): in diep water op de bodem (sprong, teleport) eerst opdrijven.
	const bool bFeetOnBottom = WaterGroundGap < SwimGroundContact && WaterDepth < SwimStartDepth;
	if (WaterDepth < SwimStopDepth || bFeetOnBottom || Movement->MovementMode != MOVE_Flying)
	{
		bSwimming = false;
		if (Movement->MovementMode == MOVE_Flying)
		{
			Movement->SetMovementMode(MOVE_Walking);
		}
		if (Anim)
		{
			Anim->StopSlotAnimation(0.3f, TEXT("DefaultSlot"));
		}
		CurrentSwimAnimation = nullptr;
		CurrentSwimMontage = nullptr;
		UE_LOG(LogExoworld, Display, TEXT("[EW] zwemmen: stopt (diepte %.0f cm%s)"), WaterDepth, bFeetOnBottom ? TEXT(", voeten op de bodem") : TEXT(""));
		return;
	}
	// drijven: verticaal naar het oppervlak veren, horizontaal volgt de invoer (MaxFlySpeed); sprintknop = snel zwemmen
	Movement->MaxFlySpeed = WantsToSprint() ? SwimSprintSpeed : SwimSpeed;
	Movement->BrakingDecelerationFlying = 300.f;
	const float Speed2D = GetVelocity().Size2D();
	// animatie: stil drijven of vooruit zwemmen
	UAnimSequenceBase* Wanted = Speed2D > 40.f ? SwimForwardAnimation.Get() : SwimIdleAnimation.Get();
	if (Anim && Wanted && Wanted != CurrentSwimAnimation)
	{
		CurrentSwimMontage = Anim->PlaySlotAnimationAsDynamicMontage(Wanted, TEXT("DefaultSlot"), 0.3f, 0.3f, 1.f, 1000);
		CurrentSwimAnimation = Wanted;
	}
	// slagtempo volgt de snelheid (rustig zwemmen = trage slag, snel = vlugge slag); stil drijven op eigen tempo
	const bool bStroking = Wanted == SwimForwardAnimation.Get();
	const float WantedRate = bStroking ? FMath::Clamp(Speed2D / FMath::Max(SwimSpeed, 1.f), SwimStrokeRateRange.X, SwimStrokeRateRange.Y) : 1.f;
	SwimStrokeRate = FMath::FInterpTo(SwimStrokeRate, WantedRate, DeltaSeconds, 3.f);
	if (Anim && CurrentSwimMontage)
	{
		Anim->Montage_SetPlayRate(CurrentSwimMontage, SwimStrokeRate);
	}
	// deinen in de fase van de slag: twee keer per animatiecyclus (elke arm een keer), stil drijven half zo sterk
	const float AnimTime = GetSwimAnimationTime();
	const float Length = CurrentSwimAnimation ? FMath::Max(CurrentSwimAnimation->GetPlayLength(), 0.1f) : 1.f;
	SwimBobTime += DeltaSeconds;
	const float Phase = AnimTime >= 0.f ? AnimTime / Length : SwimBobTime / 2.5f;
	const float Bob = SwimBobAmplitude * (bStroking ? 1.f : 0.5f) * FMath::Sin(2.f * UE_TWO_PI * Phase);
	const float TargetZ = WaterLevel + SwimCenterOffset + Bob;
	FVector Velocity = Movement->Velocity;
	Velocity.Z = FMath::Clamp((TargetZ - GetActorLocation().Z) * 4.f, -150.f, 150.f);
	Movement->Velocity = Velocity;
}

float AEWCharacter::GetSwimAnimationTime() const
{
	const UAnimInstance* Anim = GetMesh() ? GetMesh()->GetAnimInstance() : nullptr;
	if (!bSwimming || !Anim || !CurrentSwimMontage || !CurrentSwimAnimation || !Anim->Montage_IsPlaying(CurrentSwimMontage))
	{
		return -1.f;
	}
	// de dynamische montage herhaalt het stuk 1000 keer achter elkaar: positie modulo de lengte = tijd in de animatie
	return FMath::Fmod(Anim->Montage_GetPosition(CurrentSwimMontage), FMath::Max(CurrentSwimAnimation->GetPlayLength(), 0.01f));
}

void AEWCharacter::UpdatePushing()
{
	PushSpeed = 0.f;
	const UCharacterMovementComponent* Movement = GetCharacterMovement();
	const FVector Direction = Movement->GetCurrentAcceleration().GetSafeNormal2D();
	if (!Movement->IsMovingOnGround() || Direction.IsNearlyZero())
	{
		return;
	}

	// iets los en verschuifbaars vlak voor je, op heuphoogte, waar je op af loopt
	const FVector Hip = GetActorLocation() - FVector(0.f, 0.f, 35.f);
	FCollisionQueryParams Params(SCENE_QUERY_STAT(EWPushGameplay), false, this);
	FHitResult Hit;
	if (!GetWorld()->LineTraceSingleByChannel(Hit, Hip, Hip + Direction * (GetCapsuleComponent()->GetScaledCapsuleRadius() + 15.f), ECC_Visibility, Params))
	{
		return;
	}
	UPrimitiveComponent* Pushed = Hit.GetComponent();
	const FVector PushDirection = -Hit.ImpactNormal.GetSafeNormal2D();
	if (!Pushed || !Pushed->IsSimulatingPhysics() || FMath::Abs(Hit.ImpactNormal.Z) > 0.5f || FVector::DotProduct(Direction, PushDirection) < 0.6f)
	{
		return;
	}
	const float Mass = Pushed->GetMass();
	if (Mass > MaxPushMass)
	{
		return;
	}

	// vaste duwsnelheid op gewicht (30 kg ~ 1,2 m/s), onafhankelijk van de framerate; wrijving remt hem zelf af
	// zodra je loslaat
	PushSpeed = FMath::Clamp(PushPower / FMath::Max(Mass, 1.f), MinPushSpeed, MaxPushSpeed);
	FVector Velocity = Pushed->GetPhysicsLinearVelocity();
	const float Along = FVector::DotProduct(Velocity, PushDirection);
	if (Along < PushSpeed)
	{
		Velocity += PushDirection * (PushSpeed - Along);
		Pushed->SetPhysicsLinearVelocity(Velocity);
	}
}

void AEWCharacter::UpdateStamina(float DeltaSeconds)
{
	const float Stamina = Attributes->GetStamina();
	const bool bSprintingNow = Gait == EEWGait::Sprint && GetVelocity().Size2D() > 10.f;

	float NewStamina = Stamina;
	if (bSprintingNow)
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
			// honger/kou boven 60 maken het herstel trager (tot de helft bij 100; EWPlayerNeeds.cpp)
			const float Need = FMath::Max(Attributes->GetHunger(), Attributes->GetCold());
			const float Slow = 1.f - 0.5f * FMath::Clamp((Need - 60.f) / 40.f, 0.f, 1.f);
			NewStamina += StaminaRegenRate * Slow * DeltaSeconds;
		}
	}

	// eerst begrenzen: anders is een volle balk elke frame 'anders' en vuurt elke luisteraar 60x per seconde
	NewStamina = FMath::Clamp(NewStamina, 0.f, Attributes->GetMaxStamina());
	if (NewStamina != Stamina)
	{
		// de attributenset begrenst de waarde tussen 0 en het maximum
		AbilitySystem->SetNumericAttributeBase(UEWAttributeSet::GetStaminaAttribute(), NewStamina);
	}
}

static FAutoConsoleCommandWithWorldAndArgs GEWTestWalkCommand(
	TEXT("ew.TestWalk"),
	TEXT("ew.TestWalk <x> <y> <yaw> <seconden> [walk|run] [noshot] - zet de speler neer en laat hem zo lang rechtdoor lopen; logt waar hij en de duwbare voorwerpen eindigen."),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		APlayerController* PC = World ? World->GetFirstPlayerController() : nullptr;
		AEWCharacter* Character = PC ? Cast<AEWCharacter>(PC->GetPawn()) : nullptr;
		if (!Character || Args.Num() < 4)
		{
			UE_LOG(LogExoworld, Warning, TEXT("ew.TestWalk: geen speler of te weinig argumenten"));
			return;
		}
		const FRotator Facing(0.f, FCString::Atof(*Args[2]), 0.f);
		const float Duration = FCString::Atof(*Args[3]);
		Character->SetWantsToWalk(Args.Num() > 4 && Args[4] == TEXT("walk"));
		// hoog boven de plek neerzetten (vrij van alles) en dan op het landschap laten zakken
		Character->SetActorLocationAndRotation(FVector(FCString::Atof(*Args[0]), FCString::Atof(*Args[1]), Character->GetActorLocation().Z + 10000.f),
			Facing, false, nullptr, ETeleportType::TeleportPhysics);
		Character->WaitForGround(20000.f);
		PC->SetControlRotation(FRotator(-20.f, Facing.Yaw, 0.f));

		// begin-posities van duwbare voorwerpen
		TSharedRef<TMap<TWeakObjectPtr<AActor>, FVector>> Start = MakeShared<TMap<TWeakObjectPtr<AActor>, FVector>>();
		for (TActorIterator<AEWPushable> It(World); It; ++It)
		{
			Start->Add(*It, It->GetActorLocation());
		}

		TWeakObjectPtr<AEWCharacter> WeakCharacter = Character;
		TWeakObjectPtr<APlayerController> WeakPC = PC;
		TSharedRef<float> Elapsed = MakeShared<float>(0.f);
		TSharedRef<FTimerHandle> Timer = MakeShared<FTimerHandle>();
		// "noshot": geen opnames halverwege en aan het eind (een HighResShot bevriest het beeld ~2 s; storend bij prestatiemetingen)
		const bool bNoShot = Args.Contains(TEXT("noshot"));
		World->GetTimerManager().SetTimer(*Timer, FTimerDelegate::CreateLambda([WeakCharacter, WeakPC, Elapsed, Timer, World, Duration, Start, Facing, bNoShot]()
		{
			const float Before = *Elapsed;
			*Elapsed += 0.005f;
			AEWCharacter* Walker = WeakCharacter.Get();
			if (!Walker)
			{
				World->GetTimerManager().ClearTimer(*Timer);
				return;
			}
			if (*Elapsed < Duration)
			{
				Walker->AddMovementInput(Facing.Vector(), 1.f);
			}
			for (const float ShotTime : { Duration * 0.5f, Duration })
			{
				if (!bNoShot && Before < ShotTime && *Elapsed >= ShotTime && WeakPC.IsValid())
				{
					WeakPC->ConsoleCommand(TEXT("HighResShot 1"));
				}
			}
			if (*Elapsed > Duration + 1.f)
			{
				UE_LOG(LogExoworld, Display, TEXT("ew.TestWalk klaar: speler op %s"), *Walker->GetActorLocation().ToCompactString());
				for (const TPair<TWeakObjectPtr<AActor>, FVector>& Pair : *Start)
				{
					if (const AActor* Pushed = Pair.Key.Get())
					{
						UE_LOG(LogExoworld, Display, TEXT("ew.TestWalk: %s %.0f cm verplaatst"), *Pushed->GetName(), FVector::Dist2D(Pushed->GetActorLocation(), Pair.Value));
					}
				}
				Walker->SetWantsToWalk(false);
				World->GetTimerManager().ClearTimer(*Timer);
			}
		}), 0.005f, true);
	}));

static FAutoConsoleCommandWithWorldAndArgs GEWTestRouteCommand(
	TEXT("ew.TestRoute"),
	TEXT("ew.TestRoute <x0> <y0> <x1> <y1> ... [walk] [shots] [hier] - zet de speler op het eerste punt (op de grond) en laat hem langs de volgende punten lopen (bv. een wenteltrap op); logt per punt de hoogte en waar hij vastloopt."),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		APlayerController* PC = World ? World->GetFirstPlayerController() : nullptr;
		AEWCharacter* Character = PC ? Cast<AEWCharacter>(PC->GetPawn()) : nullptr;
		TSharedRef<TArray<FVector2D>> Points = MakeShared<TArray<FVector2D>>();
		for (int32 i = 0; i + 1 < Args.Num() && Args[i].IsNumeric() && Args[i + 1].IsNumeric(); i += 2)
		{
			Points->Add(FVector2D(FCString::Atof(*Args[i]), FCString::Atof(*Args[i + 1])));
		}
		if (!Character || Points->Num() < 2)
		{
			UE_LOG(LogExoworld, Warning, TEXT("ew.TestRoute: geen speler of minder dan twee punten"));
			return;
		}
		const bool bShots = Args.Contains(TEXT("shots"));
		Character->SetWantsToWalk(Args.Contains(TEXT("walk")));
		const FVector2D P0 = (*Points)[0];
		const FVector2D D0 = (*Points)[1] - P0;
		const float Yaw0 = FMath::RadiansToDegrees(FMath::Atan2(D0.Y, D0.X));
		// "hier": niet verplaatsen maar lopen vanaf waar hij staat (het eerste punt telt dan niet mee). Nodig op kaarten zonder
		// landschap (L_Test_Kerk): van bovenaf zoekt WaitForGround alleen landschap, dan blijft hij 100 m hoog hangen (2026-12-01)
		if (!Args.Contains(TEXT("hier")))
		{
			// hoog boven de plek neerzetten en op de grond laten zakken (het eerste punt moet dus onder de open lucht liggen)
			Character->SetActorLocationAndRotation(FVector(P0.X, P0.Y, Character->GetActorLocation().Z + 10000.f), FRotator(0.f, Yaw0, 0.f),
				false, nullptr, ETeleportType::TeleportPhysics);
			Character->WaitForGround(20000.f);
		}
		PC->SetControlRotation(FRotator(-15.f, Yaw0, 0.f));

		struct FState { int32 Next = 1; float Elapsed = 0.f; float SinceProgress = 0.f; float Best = 1e9f; float MaxZ = -1e9f; float StartZ = 0.f; bool bStarted = false; };
		TSharedRef<FState> State = MakeShared<FState>();
		TWeakObjectPtr<AEWCharacter> WeakCharacter = Character;
		TWeakObjectPtr<APlayerController> WeakPC = PC;
		TSharedRef<FTimerHandle> Timer = MakeShared<FTimerHandle>();
		constexpr float Step = 0.01f;
		World->GetTimerManager().SetTimer(*Timer, FTimerDelegate::CreateLambda([WeakCharacter, WeakPC, State, Points, Timer, World, bShots]()
		{
			AEWCharacter* Walker = WeakCharacter.Get();
			if (!Walker)
			{
				World->GetTimerManager().ClearTimer(*Timer);
				return;
			}
			const float HalfHeight = Walker->GetCapsuleComponent()->GetScaledCapsuleHalfHeight();
			const FVector Loc = Walker->GetActorLocation();
			const float FeetZ = Loc.Z - HalfHeight;
			State->Elapsed += Step;
			if (State->Elapsed < 1.5f)                      // eerst neerkomen
			{
				return;
			}
			if (!State->bStarted)
			{
				State->bStarted = true;
				State->StartZ = FeetZ;
				UE_LOG(LogExoworld, Display, TEXT("ew.TestRoute start: voeten op %.0f cm (%s)"), FeetZ, *Loc.ToCompactString());
			}
			State->MaxZ = FMath::Max(State->MaxZ, FeetZ);
			auto Finish = [&](const TCHAR* Why)
			{
				UE_LOG(LogExoworld, Display, TEXT("ew.TestRoute %s: punt %d van %d, speler op %s, voeten %.0f cm boven de start (hoogste %.0f), %.1f s"),
					Why, State->Next, Points->Num() - 1, *Loc.ToCompactString(), FeetZ - State->StartZ, State->MaxZ - State->StartZ, State->Elapsed - 1.5f);
				if (WeakPC.IsValid())
				{
					WeakPC->ConsoleCommand(TEXT("HighResShot 1"));
				}
				Walker->SetWantsToWalk(false);
				World->GetTimerManager().ClearTimer(*Timer);
			};
			const FVector2D Target = (*Points)[State->Next];
			const FVector2D Delta = Target - FVector2D(Loc);
			const float Dist = Delta.Size();
			if (Dist < 35.f)
			{
				UE_LOG(LogExoworld, Display, TEXT("ew.TestRoute punt %d bereikt: voeten %.0f cm boven de start, %.1f s"), State->Next,
					FeetZ - State->StartZ, State->Elapsed - 1.5f);
				if (bShots && WeakPC.IsValid())
				{
					WeakPC->ConsoleCommand(TEXT("HighResShot 1"));
				}
				if (++State->Next >= Points->Num())
				{
					Finish(TEXT("klaar"));
					return;
				}
				State->Best = 1e9f;
				State->SinceProgress = 0.f;
				return;
			}
			if (Dist < State->Best - 10.f)
			{
				State->Best = Dist;
				State->SinceProgress = 0.f;
			}
			else if ((State->SinceProgress += Step) > 4.f)
			{
				Finish(TEXT("VAST"));
				return;
			}
			const FVector Dir(Delta.GetSafeNormal(), 0.f);
			Walker->AddMovementInput(Dir, 1.f);
			if (WeakPC.IsValid())
			{
				WeakPC->SetControlRotation(FRotator(-15.f, Dir.Rotation().Yaw, 0.f));
			}
		}), Step, true);
	}));

static TAutoConsoleVariable<float> CVarEWNPCCullDist(TEXT("ew.NPCCullDist"), 15000.f,
	TEXT("NPC's verder dan dit (cm) van de camera: uiterlijk verborgen, geen pose (0 = nooit). Terug onder 90 %. T10, 2026-12-09."));

void AEWCharacter::UpdateNPCDetail()
{
	// Goedkoop (een afstand en een tijdstempel), daarom elke frame: een NPC die in beeld komt, krijgt meteen weer volledige
	// detail. Alleen bij een wissel wordt er iets aan de componenten veranderd.
	int32 Wanted = 0;
	if (CVarEWNPCLOD.GetValueOnGameThread())
	{
		const APlayerController* PC = GetWorld()->GetFirstPlayerController();
		const FVector Camera = (PC && PC->PlayerCameraManager) ? PC->PlayerCameraManager->GetCameraLocation() : GetActorLocation();
		const double DistSq = FVector::DistSquared(Camera, GetActorLocation());
		const double Near = CVarEWNPCLODNear.GetValueOnGameThread();
		const double Far = CVarEWNPCLODFar.GetValueOnGameThread();
		const double Cull = CVarEWNPCCullDist.GetValueOnGameThread();
		const bool bCull = Cull > 0.0 && DistSq > FMath::Square(Appearance->IsFarCulled() ? Cull * 0.9 : Cull);
		Appearance->SetFarCulled(bCull);
		if (bCull || !Appearance->WasRecentlyRendered(0.25f))
		{
			Wanted = 3;
		}
		else if (DistSq > Far * Far)
		{
			Wanted = 2;
		}
		else if (DistSq > Near * Near)
		{
			Wanted = 1;
		}
	}
	if (Wanted != NPCDetail)
	{
		NPCDetail = Wanted;
		Appearance->SetAnimDetail(Wanted);
	}
}

bool AEWCharacter::IsBusyWithAction() const
{
	return Sit->IsSeated() || Ladder->IsOnLadder() || Climb->IsClimbing() || Traversal->IsTraversing() || Interactor->IsBusy();
}
