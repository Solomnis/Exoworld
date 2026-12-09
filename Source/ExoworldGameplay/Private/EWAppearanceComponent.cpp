#include "EWAppearanceComponent.h"

#include "Animation/AnimInstance.h"
#include "Components/SkeletalMeshComponent.h"
#include "EWDailyRoutineComponent.h"
#include "EWFaceAnimInstance.h"
#include "GroomComponent.h"
#include "Engine/AssetManager.h"
#include "Engine/StreamableManager.h"
#include "Engine/World.h"
#include "ExoworldCore.h"
#include "GameFramework/Character.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "EngineUtils.h"
#include "UObject/UObjectIterator.h"
#include "NiagaraComponent.h"

namespace
{
	/** Tick-interval van de mannequin (en het lichaam) per animatiedetail; 3 = niet in beeld. */
	constexpr float AnimDetailIntervals[] = { 0.f, 1.f / 30.f, 1.f / 15.f, 0.25f };
	/** Met ew.NPCAnimInterp: één animatie-update per zoveel frames per animatiedetail (bij 60 fps: 30 / 15 Hz). */
	constexpr int32 AnimDetailFrames[] = { 1, 2, 4, 1 };

	/** Zet de dikte (cm) van de haartjes van één groom ("Eyebrows" of "Hair"); geeft het aantal aangepaste grooms terug. */
	int32 EWSetGroomWidth(const AActor* Look, const FName GroomName, float Width)
	{
		int32 Count = 0;
		TInlineComponentArray<UGroomComponent*> LookGrooms(Look);
		for (UGroomComponent* Groom : LookGrooms)
		{
			if (Groom->GroomAsset && Groom->GetFName() == GroomName)
			{
				Groom->SetHairWidth(Width);
				++Count;
			}
		}
		return Count;
	}

	TAutoConsoleVariable<bool> CVarEWNPCBodyLOD(TEXT("ew.NPCBodyLOD"), true,
		TEXT("NPC's vanaf animatiedetail 1 (> ew.NPCLODNear): gezicht in het ritme van het lichaam zonder nabewerking, kleding ")
		TEXT("volgt het lichaam, geen haarsimulatie; uit beeld ook geen haar. 0 = alles elke frame (oud). Geldt bij de volgende detailwissel."));

	TAutoConsoleVariable<bool> CVarEWNPCFarSimple(TEXT("ew.NPCFarSimple"), true,
		TEXT("NPC's voorbij ew.NPCLODFar: alleen het lichaam werpt schaduw (kleding, gezicht en haar niet) en wenkbrauwen, ")
		TEXT("wimpers en dons zijn weg. Geldt bij de volgende detailwissel."));

	TAutoConsoleVariable<bool> CVarEWNPCAnimInterp(TEXT("ew.NPCAnimInterp"), true,
		TEXT("NPC-animatiedetail 1-2: 1 = elke N frames een update en daartussen interpoleren (voeten glijden niet mee), ")
		TEXT("0 = oude manier (tick-interval, pose staat stil tussen updates). Geldt bij de volgende detailwissel."));

	/**
	 * Externe animatie-aansturing (2026-11-22, roadmap "NPC-animatie op afstand vloeiender"). Met een tick-interval bleef de
	 * pose tussen twee updates staan terwijl de capsule doorliep: de standvoet schoof mee en sprong terug. De URO van de
	 * engine interpoleert wel, maar behandelt de onzichtbare mannequin als 'niet gerenderd' (1 op 4 frames, zonder
	 * interpolatie). Daarom sturen we zelf: elke N frames een update met de opgetelde tijd, daartussen schuift de pose met
	 * alfa 1/(N-p) naar de laatste uitkomst (zelfde schema als URO in trail mode: na N frames precies op de nieuwe pose).
	 */
	void SetExternalRate(USkeletalMeshComponent* Mesh, bool bEnable)
	{
		if (!Mesh)
		{
			return;
		}
		Mesh->EnableExternalTickRateControl(bEnable);
		Mesh->EnableExternalEvaluationRateLimiting(bEnable);
		Mesh->EnableExternalInterpolation(bEnable);
		if (!bEnable)
		{
			Mesh->EnableExternalUpdate(false);
		}
	}

	void DriveExternalRate(USkeletalMeshComponent* Mesh, bool bUpdate, float Delta, float Alpha)
	{
		if (Mesh && Mesh->IsUsingExternalTickRateControl())
		{
			Mesh->EnableExternalUpdate(bUpdate);
			Mesh->SetExternalDeltaTime(Delta);
			Mesh->SetExternalInterpolationAlpha(Alpha);
		}
	}
}

UEWAppearanceComponent::UEWAppearanceComponent()
{
	// alleen tikken tijdens praten (Talk)
	PrimaryComponentTick.bCanEverTick = true;
	PrimaryComponentTick.bStartWithTickEnabled = false;
}

static TAutoConsoleVariable<float> CVarEWTalkMouth(TEXT("ew.TalkMouth"), 1.f,
	TEXT("Sterkte van de mondbeweging bij praten (morphs jaw_open / lowerLipDepress, of RigLogic); 0 = uit."));
static TAutoConsoleVariable<float> CVarEWTalkMouthHold(TEXT("ew.TalkMouthHold"), -1.f,
	TEXT("Test: vaste mondopening 0..1 tijdens het praten (voor vergelijkbare opnames); -1 = normale beweging."));

namespace EWTalkFace
{
	static const FName JawOpen(TEXT("head_lod0_mesh__jaw_open"));
	// alleen een morph (het kaakbot blijft staan, dat zet RigLogic): de onderlip extra omlaag maakt de opening zichtbaar
	static const FName LipL(TEXT("head_lod0_mesh__mouth_lowerLipDepress_left"));
	static const FName LipR(TEXT("head_lod0_mesh__mouth_lowerLipDepress_right"));
	// stuurwaarden van RigLogic (kaakbot en onderlip)
	static const FName CtrlJaw(TEXT("CTRL_expressions_jawOpen"));
	static const FName CtrlLipL(TEXT("CTRL_expressions_mouthLowerLipDepressL"));
	static const FName CtrlLipR(TEXT("CTRL_expressions_mouthLowerLipDepressR"));
	// glimlach: mondhoeken, wangen (ogen lachen mee) en een beetje samenknijpen
	static const FName CtrlCornerL(TEXT("CTRL_expressions_mouthCornerPullL"));
	static const FName CtrlCornerR(TEXT("CTRL_expressions_mouthCornerPullR"));
	static const FName CtrlCheekL(TEXT("CTRL_expressions_eyeCheekRaiseL"));
	static const FName CtrlCheekR(TEXT("CTRL_expressions_eyeCheekRaiseR"));
	static const FName CtrlSquintL(TEXT("CTRL_expressions_eyeSquintInnerL"));
	static const FName CtrlSquintR(TEXT("CTRL_expressions_eyeSquintInnerR"));
}

void UEWAppearanceComponent::SetupFace()
{
	FaceMode = EFaceMode::None;
	USkeletalMeshComponent* Face = FaceMesh.Get();
	const USkeletalMesh* Asset = Face ? Face->GetSkeletalMeshAsset() : nullptr;
	if (!Asset)
	{
		return;
	}
	if (Asset->FindMorphTarget(EWTalkFace::JawOpen))
	{
		FaceMode = EFaceMode::Morphs;
		return;
	}
	// Alleen ABP_Face vervangen: die doet niets anders dan de pose van het lichaam kopiëren (nagekeken 2026-11-30), net
	// als UEWFaceAnimInstance. Een andere AnimBP kan meer doen. RigLogic zit in de nabewerking en blijft staan.
	const UAnimInstance* Anim = Face->GetAnimInstance();
	const bool bSimpleFace = Anim && Anim->GetClass()->GetName() == TEXT("ABP_Face_C");
	const bool bOnBody = Cast<USkeletalMeshComponent>(Face->GetAttachParent()) != nullptr;
	if (bSimpleFace && bOnBody && Face->GetPostProcessInstance())
	{
		Face->SetAnimInstanceClass(UEWFaceAnimInstance::StaticClass());
		if (Cast<UEWFaceAnimInstance>(Face->GetAnimInstance()))
		{
			FaceMode = EFaceMode::RigLogic;
			return;
		}
	}
	UE_LOG(LogExoworld, Warning, TEXT("[EW] %s: de mond kan niet bewegen (%s: geen morph %s; AnimBP %s, aan lichaam %d, nabewerking %d)"),
		*GetOwner()->GetName(), *Asset->GetName(), *EWTalkFace::JawOpen.ToString(), Anim ? *Anim->GetClass()->GetName() : TEXT("-"),
		bOnBody ? 1 : 0, Face->GetPostProcessInstance() ? 1 : 0);
}

void UEWAppearanceComponent::ApplyMouth(float Open)
{
	USkeletalMeshComponent* Face = FaceMesh.Get();
	if (!Face)
	{
		return;
	}
	const float K = CVarEWTalkMouth.GetValueOnGameThread() * Open;
	if (FaceMode == EFaceMode::Morphs)
	{
		// gewichten boven 1 (de morph alleen is klein zonder het kaakbot; nagemeten met ew.Praat cam): ew.TalkMouth
		Face->SetMorphTarget(EWTalkFace::JawOpen, 1.6f * K);
		Face->SetMorphTarget(EWTalkFace::LipL, 1.2f * K);
		Face->SetMorphTarget(EWTalkFace::LipR, 1.2f * K);
	}
	else if (FaceMode == EFaceMode::RigLogic)
	{
		if (UEWFaceAnimInstance* Anim = Cast<UEWFaceAnimInstance>(Face->GetAnimInstance()))
		{
			// hier beweegt het kaakbot zelf mee: veel kleinere waarden
			Anim->SetControl(EWTalkFace::CtrlJaw, 0.4f * K);
			Anim->SetControl(EWTalkFace::CtrlLipL, 0.3f * K);
			Anim->SetControl(EWTalkFace::CtrlLipR, 0.3f * K);
		}
	}
}

void UEWAppearanceComponent::ApplySmile()
{
	USkeletalMeshComponent* Face = FaceMesh.Get();
	UEWFaceAnimInstance* Anim = Face ? Cast<UEWFaceAnimInstance>(Face->GetAnimInstance()) : nullptr;
	if (!Anim)
	{
		return;
	}
	Anim->SetControl(EWTalkFace::CtrlCornerL, 0.6f * SmileLeft);
	Anim->SetControl(EWTalkFace::CtrlCornerR, 0.55f * SmileRight);
	Anim->SetControl(EWTalkFace::CtrlCheekL, 0.4f * SmileLeft);
	Anim->SetControl(EWTalkFace::CtrlCheekR, 0.4f * SmileRight);
	Anim->SetControl(EWTalkFace::CtrlSquintL, 0.15f * SmileLeft);
	Anim->SetControl(EWTalkFace::CtrlSquintR, 0.15f * SmileRight);
}

bool UEWAppearanceComponent::SetSmile(float Amount)
{
	if (!EnsureFace() || FaceMode != EFaceMode::RigLogic)
	{
		return false;
	}
	SmileTarget = FMath::Clamp(Amount, 0.f, 1.f);
	SetComponentTickEnabled(true);
	return true;
}

bool UEWAppearanceComponent::EnsureFace()
{
	if (!SpawnedActor)
	{
		return false;
	}
	if (!FaceMesh.IsValid())
	{
		TInlineComponentArray<USkeletalMeshComponent*> Meshes(SpawnedActor);
		for (USkeletalMeshComponent* M : Meshes)
		{
			if (M && M->GetFName() == TEXT("Face"))
			{
				FaceMesh = M;
				SetupFace();
				break;
			}
		}
	}
	return FaceMesh.IsValid() && FaceMode != EFaceMode::None;   // anders heeft SetupFace al gewaarschuwd
}

void UEWAppearanceComponent::Talk(float Seconds)
{
	if (!EnsureFace())
	{
		return;
	}
	TalkLeft = FMath::Max(TalkLeft, Seconds);
	SetComponentTickEnabled(true);
	UE_LOG(LogExoworld, Display, TEXT("[EW] %s praat %.1f s (mond via %s)"), *GetOwner()->GetName(), Seconds,
		FaceMode == EFaceMode::RigLogic ? *EWTalkFace::CtrlJaw.ToString() : *EWTalkFace::JawOpen.ToString());
}

void UEWAppearanceComponent::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
	Super::TickComponent(DeltaTime, TickType, ThisTickFunction);
	if (!FaceMesh.IsValid())
	{
		TalkLeft = 0.f;
		SetComponentTickEnabled(false);
		return;
	}
	// glimlach: links loopt voorop, rechts volgt links
	if (SmileLeft != SmileTarget || SmileRight != SmileTarget)
	{
		SmileLeft = FMath::FInterpTo(SmileLeft, SmileTarget, DeltaTime, 5.f);
		SmileRight = FMath::FInterpTo(SmileRight, SmileLeft, DeltaTime, 6.f);
		ApplySmile();
	}
	TalkLeft -= DeltaTime;
	TalkTime += DeltaTime;
	if (TalkLeft <= 0.f)
	{
		ApplyMouth(0.f);
		TalkLeft = 0.f;
		// klaar met praten én de glimlach staat stil: niet meer tikken
		SetComponentTickEnabled(SmileLeft != SmileTarget || SmileRight != SmileTarget);
		return;
	}
	// lettergrepen (~4,5 per seconde) onder een langzamere woord-omhullende; korte stiltes tussen woorden
	const float Syll = 0.5f + 0.5f * FMath::Sin(TalkTime * 2.f * PI * 4.5f);
	const float Word = FMath::Clamp(0.55f + 0.6f * FMath::Sin(TalkTime * 2.f * PI * 0.8f + 1.3f), 0.f, 1.f);
	const float Fade = FMath::Clamp(TalkLeft / 0.3f, 0.f, 1.f);
	const float Hold = CVarEWTalkMouthHold.GetValueOnGameThread();
	ApplyMouth(Hold >= 0.f ? FMath::Min(Hold, 1.f) : Syll * Word * Fade);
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
		if (Pawn && !Pawn->IsPlayerControlled() && !bLoadImmediately)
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
	bFarCulled = false;
	ExtraMeshes.Reset();
	Grooms.Reset();
	bGroomsReduced = bGroomsHidden = false;
	bFarSimple = false;
	FarShadowOrig.Reset();
	FarHidden.Reset();
	// het gezicht hoort bij het oude uiterlijk: niets meenemen naar het volgende
	FaceMesh = nullptr;
	FaceMode = EFaceMode::None;
	TalkLeft = SmileTarget = SmileLeft = SmileRight = 0.f;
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
		TInlineComponentArray<UGroomComponent*> NewGrooms(NewActor);
		for (UGroomComponent* Groom : NewGrooms)
		{
			Groom->SetUseCards(true);
		}
	}
	if (Appearance.EyebrowWidth > 0.f)
	{
		EWSetGroomWidth(NewActor, TEXT("Eyebrows"), Appearance.EyebrowWidth);
	}
	if (Appearance.HairWidth > 0.f)
	{
		EWSetGroomWidth(NewActor, TEXT("Hair"), Appearance.HairWidth);
	}
	Current = Index;
	// meteen het gezicht kiezen (niet pas bij het praten): een RigLogic-gezicht knippert dan vanaf het begin
	EnsureFace();
	CollectExtras();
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

void UEWAppearanceComponent::SetFarCulled(bool bCulled)
{
	if (bCulled == bFarCulled || !SpawnedActor)
	{
		bFarCulled = bCulled && SpawnedActor;
		return;
	}
	bFarCulled = bCulled;
	// Meting stoep HQ01 (weekbuild 2026-12-09): de stad op ~500 m met al haar NPC's kostte game thread ~9 ms en de helft
	// van de draw calls (skeletal uit: 30 -> 47 fps). Op die afstand ziet niemand een mens: niet tekenen, geen pose.
	SpawnedActor->SetActorHiddenInGame(bCulled);
	if (USkeletalMeshComponent* Mesh = GetOwnerMesh())
	{
		Mesh->VisibilityBasedAnimTickOption = bCulled ? EVisibilityBasedAnimTickOption::OnlyTickMontagesWhenNotRendered
		                                              : EVisibilityBasedAnimTickOption::AlwaysTickPoseAndRefreshBones;
	}
	TInlineComponentArray<USkeletalMeshComponent*> Meshes(SpawnedActor);
	for (USkeletalMeshComponent* SK : Meshes)
	{
		SK->SetComponentTickEnabled(!bCulled);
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
	// detail 1-2 met interpolatie: elke frame tikken, TickAnimRate kiest update of interpolatie; detail 3 (niet in beeld)
	// houdt het goedkope tick-interval
	const bool bInterp = CVarEWNPCAnimInterp.GetValueOnGameThread() && (AnimDetail == 1 || AnimDetail == 2);
	InterpFrames = bInterp ? AnimDetailFrames[AnimDetail] : 1;
	InterpPhase = 0;
	InterpDelta = 0.f;
	const float Wanted = bInterp ? 0.f : AnimDetailIntervals[AnimDetail];
	const float Interval = AnimDetail == 0 ? OriginalTickInterval : FMath::Max(Wanted, OriginalTickInterval);
	// met cooldown: bij terug naar 0 tikt hij meteen weer elke frame
	Mesh->SetComponentTickIntervalAndCooldown(Interval);
	SetExternalRate(Mesh, bInterp);
	if (BodyComponent)
	{
		BodyComponent->SetComponentTickIntervalAndCooldown(Wanted);
		SetExternalRate(BodyComponent, bInterp);
	}
	ApplyBodyDetail(bInterp, Wanted);
}

void UEWAppearanceComponent::CollectExtras()
{
	ExtraMeshes.Reset();
	Grooms.Reset();
	bGroomsReduced = bGroomsHidden = false;
	bFarSimple = false;
	FarShadowOrig.Reset();
	FarHidden.Reset();
	// alleen NPC's (met dagritme): de speler houdt altijd alles
	if (!SpawnedActor || !BodyComponent || !GetOwner()->FindComponentByClass<UEWDailyRoutineComponent>())
	{
		return;
	}
	TInlineComponentArray<UActorComponent*> Comps(SpawnedActor);
	for (UActorComponent* C : Comps)
	{
		if (USkeletalMeshComponent* SK = Cast<USkeletalMeshComponent>(C))
		{
			// het lichaam zelf en de meshes die het lichaam al als leader volgen (goedkoop) niet
			if (SK == BodyComponent || SK->LeaderPoseComponent.IsValid())
			{
				continue;
			}
			FEWExtraMesh E;
			E.Mesh = SK;
			E.bOrigPostProcessOff = SK->GetDisablePostProcessBlueprint();
			E.bOwnAnim = SK->GetAnimInstance() != nullptr;
			E.OrigInterval = SK->GetComponentTickInterval();
			if (E.bOwnAnim)
			{
				SK->AddTickPrerequisiteComponent(BodyComponent);    // gezicht kopieert de pose van het lichaam
			}
			ExtraMeshes.Add(E);
		}
		else if (UGroomComponent* G = Cast<UGroomComponent>(C))
		{
			Grooms.Add(G);
		}
	}
}

void UEWAppearanceComponent::ApplyBodyDetail(bool bInterp, float Wanted)
{
	const int32 Level = CVarEWNPCBodyLOD.GetValueOnGameThread() ? AnimDetail : 0;
	for (FEWExtraMesh& E : ExtraMeshes)
	{
		USkeletalMeshComponent* SK = E.Mesh.Get();
		if (!SK)
		{
			continue;
		}
		if (Level == 0)
		{
			if (E.bChanged)                                     // terug zoals het uiterlijk het had
			{
				if (!E.bOwnAnim)
				{
					SK->SetLeaderPoseComponent(nullptr);
				}
				SK->SetDisablePostProcessBlueprint(E.bOrigPostProcessOff);
				SetExternalRate(SK, false);
				SK->SetComponentTickIntervalAndCooldown(E.OrigInterval);
				E.bChanged = false;
			}
			continue;
		}
		if (E.bOwnAnim)
		{
			// gezicht: zelfde ritme (en interpolatie) als het lichaam, zonder de dure nabewerking (RigLogic)
			SK->SetDisablePostProcessBlueprint(true);
			SK->SetComponentTickIntervalAndCooldown(Wanted);
			SetExternalRate(SK, bInterp);
		}
		else if (!E.bChanged)
		{
			// kleding zonder eigen animatie (nabewerking kopieert de pose + correcties): het lichaam als leader volgen
			SK->SetDisablePostProcessBlueprint(true);
			SK->SetLeaderPoseComponent(BodyComponent);
		}
		E.bChanged = true;
	}
	// haar: simulatie (Niagara) uit vanaf detail 1, helemaal stil en onzichtbaar als de NPC niet in beeld is
	const bool bReduce = Level >= 1, bHide = Level >= 3;
	if (bReduce != bGroomsReduced || bHide != bGroomsHidden)
	{
		for (const TWeakObjectPtr<UGroomComponent>& W : Grooms)
		{
			UGroomComponent* G = W.Get();
			if (!G)
			{
				continue;
			}
			for (int32 i = 0; UNiagaraComponent* N = G->GetNiagaraComponent(i); ++i)
			{
				// alleen (de)activeren: zelf de tick schakelen geeft een ensure in Niagara (IsSolo == tick aan)
				if (bReduce) { N->Deactivate(); }
				else { N->Activate(false); }
			}
			G->SetVisibility(!bHide, false);
			G->SetComponentTickEnabled(!bHide);
		}
		bGroomsReduced = bReduce;
		bGroomsHidden = bHide;
	}
	const bool bFar = Level >= 2 && CVarEWNPCFarSimple.GetValueOnGameThread();
	if (bFar != bFarSimple)
	{
		bFarSimple = bFar;
		if (bFar)
		{
			FarShadowOrig.Reset();
			FarHidden.Reset();
			auto Simplify = [this](UPrimitiveComponent* P, bool bHideSmall)
			{
				if (!P) return;
				FarShadowOrig.Emplace(P, (bool)P->CastShadow);
				P->SetCastShadow(false);
				if (bHideSmall && !P->bHiddenInGame)
				{
					FarHidden.Add(P);
					P->SetHiddenInGame(true);
				}
			};
			for (const FEWExtraMesh& E : ExtraMeshes)
			{
				Simplify(E.Mesh.Get(), false);
			}
			for (const TWeakObjectPtr<UGroomComponent>& W : Grooms)
			{
				UGroomComponent* G = W.Get();
				const FString N = G ? G->GetName() : FString();
				Simplify(G, N.Contains(TEXT("Eyebrow")) || N.Contains(TEXT("Eyelash")) || N.Contains(TEXT("Fuzz")));
			}
		}
		else
		{
			for (const TPair<TWeakObjectPtr<UPrimitiveComponent>, bool>& P : FarShadowOrig)
			{
				if (UPrimitiveComponent* C = P.Key.Get())
				{
					C->SetCastShadow(P.Value);
				}
			}
			for (const TWeakObjectPtr<UPrimitiveComponent>& W : FarHidden)
			{
				if (UPrimitiveComponent* C = W.Get())
				{
					C->SetHiddenInGame(false);
				}
			}
			FarShadowOrig.Reset();
			FarHidden.Reset();
		}
	}
}

void UEWAppearanceComponent::TickAnimRate(float DeltaSeconds)
{
	if (InterpFrames <= 1)
	{
		return;
	}
	// p = 0: update met de tijd sinds de vorige update; daarna p = 1..N-1 interpoleren met alfa 1/(N-p)
	InterpDelta += DeltaSeconds;
	const bool bUpdate = InterpPhase == 0;
	const float Alpha = 1.f / static_cast<float>(InterpFrames - InterpPhase);
	DriveExternalRate(GetOwnerMesh(), bUpdate, InterpDelta, Alpha);
	DriveExternalRate(BodyComponent, bUpdate, InterpDelta, Alpha);
	for (const FEWExtraMesh& E : ExtraMeshes)
	{
		if (E.bOwnAnim)
		{
			DriveExternalRate(E.Mesh.Get(), bUpdate, InterpDelta, Alpha);
		}
	}
	if (bUpdate)
	{
		InterpDelta = 0.f;
	}
	InterpPhase = (InterpPhase + 1) % InterpFrames;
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

static FAutoConsoleCommandWithWorldAndArgs GEWSmileCommand(
	TEXT("ew.Glimlach"),
	TEXT("ew.Glimlach [0..1=1] - glimlach van de speler (alleen RigLogic-gezichten, bv. Talora); 0 = neutraal."),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		APlayerController* PC = World ? World->GetFirstPlayerController() : nullptr;
		APawn* P = PC ? PC->GetPawn() : nullptr;
		UEWAppearanceComponent* App = P ? P->FindComponentByClass<UEWAppearanceComponent>() : nullptr;
		const float Amount = Args.Num() ? FCString::Atof(*Args[0]) : 1.f;
		const bool bOk = App && App->SetSmile(Amount);
		UE_LOG(LogExoworld, Display, TEXT("[EW] glimlach %.2f: %s"), Amount, bOk ? TEXT("gezet") : TEXT("kan niet (geen RigLogic-gezicht)"));
	}));

static FAutoConsoleCommandWithWorldAndArgs GEWEyebrowWidthCommand(
	TEXT("ew.WenkbrauwDikte"),
	TEXT("ew.WenkbrauwDikte <cm> - dikte van de wenkbrauwhaartjes van de speler (strands; bv. 0.011 of 0.02). Tijdelijk, voor tests."),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		APlayerController* PC = World ? World->GetFirstPlayerController() : nullptr;
		APawn* P = PC ? PC->GetPawn() : nullptr;
		const UEWAppearanceComponent* App = P ? P->FindComponentByClass<UEWAppearanceComponent>() : nullptr;
		const AActor* Look = App ? App->GetSpawnedActor() : nullptr;
		const float Width = Args.Num() ? FCString::Atof(*Args[0]) : 0.f;
		const int32 Count = Look && Width > 0.f ? EWSetGroomWidth(Look, TEXT("Eyebrows"), Width) : 0;
		UE_LOG(LogExoworld, Display, TEXT("[EW] wenkbrauwdikte %.4f: %d groom(s)"), Width, Count);
	}));

static FAutoConsoleCommandWithWorldAndArgs GEWHairWidthCommand(
	TEXT("ew.HaarDikte"),
	TEXT("ew.HaarDikte <cm|kaarten|los> - hoofdhaar van de speler: dikte van de losse haartjes (bv. 0.01 of 0.03), of haarkaarten ")
	TEXT("aan/uit. Zonder argument: alleen loggen. Tijdelijk, voor tests (2026-12-01, hoofdhuid zichtbaar bij Jeremy)."),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		APlayerController* PC = World ? World->GetFirstPlayerController() : nullptr;
		APawn* P = PC ? PC->GetPawn() : nullptr;
		const UEWAppearanceComponent* App = P ? P->FindComponentByClass<UEWAppearanceComponent>() : nullptr;
		const AActor* Look = App ? App->GetSpawnedActor() : nullptr;
		if (!Look)
		{
			UE_LOG(LogExoworld, Warning, TEXT("[EW] haardikte: geen uiterlijk"));
			return;
		}
		TInlineComponentArray<UGroomComponent*> LookGrooms(Look);
		for (UGroomComponent* Groom : LookGrooms)
		{
			if (Groom->GroomAsset && Groom->GetFName() == TEXT("Hair") && Args.Num())
			{
				if (Args[0] == TEXT("kaarten") || Args[0] == TEXT("los"))
				{
					Groom->SetUseCards(Args[0] == TEXT("kaarten"));
				}
				else if (FCString::Atof(*Args[0]) > 0.f)
				{
					Groom->SetHairWidth(FCString::Atof(*Args[0]));
				}
			}
			UE_LOG(LogExoworld, Display, TEXT("[EW] haardikte: %s (%s), zichtbaar %s, opdracht '%s'"), *Groom->GetName(),
				Groom->GroomAsset ? *Groom->GroomAsset->GetName() : TEXT("geen asset"), Groom->IsVisible() ? TEXT("ja") : TEXT("nee"),
				Args.Num() ? *Args[0] : TEXT(""));
		}
	}));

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

/**
 * Meetcommando (roadmap "NPC's goedkoper op de game thread", 2026-11-23): zet per onderdeel kosten van alle NPC's (met
 * dagritme) uit, voor een A/B-meting met Run-ABTest.ps1. Masker (optellen):
 *   1 = haarsimulatie uit (Niagara-componenten van de grooms gedeactiveerd + niet tikken), haar blijft zichtbaar
 *   2 = alle grooms verborgen en niet tikken
 *   4 = post-process-AnimBP uit op de andere skeletal meshes (gezicht: RigLogic e.d.)
 *   8 = de andere skeletal meshes (gezicht, kleding) tikken niet (pose bevroren)
 *  16 = overige componenten van het uiterlijk (LODSync, enz.) tikken niet
 *  32 = de onzichtbare mannequin (GASP-AnimBP) tikt niet;  64 = het lichaam (retarget) tikt niet
 * 128 = CharacterMovement tikt niet;  256 = de NPC-actor zelf (AEWCharacter::Tick) tikt niet
 * 0 = alles terug zoals het was. "ew.NPCCost list" logt de componenten van de eerste NPC (tick aan/uit, interval).
 */
namespace
{
	struct FEWCostOrig { bool bTick = true; bool bVisible = true; bool bPostProcessOff = false; bool bActive = true; };
	TMap<TWeakObjectPtr<UActorComponent>, FEWCostOrig> GEWCostOrig;

	void EWCostApply(UActorComponent* C, bool bTickOff, bool bHide, int32 PPOff, bool bDeactivate)
	{
		FEWCostOrig* O = GEWCostOrig.Find(C);
		if (!O)
		{
			FEWCostOrig N;
			N.bTick = C->IsComponentTickEnabled();
			N.bActive = C->IsActive();
			if (const USceneComponent* SC = Cast<USceneComponent>(C)) { N.bVisible = SC->IsVisible(); }
			if (const USkeletalMeshComponent* SK = Cast<USkeletalMeshComponent>(C)) { N.bPostProcessOff = SK->GetDisablePostProcessBlueprint(); }
			O = &GEWCostOrig.Add(C, N);
		}
		C->SetComponentTickEnabled(bTickOff ? false : O->bTick);
		if (USceneComponent* SC = Cast<USceneComponent>(C)) { SC->SetVisibility(bHide ? false : O->bVisible, false); }
		if (USkeletalMeshComponent* SK = Cast<USkeletalMeshComponent>(C))
		{
			if (PPOff >= 0) { SK->SetDisablePostProcessBlueprint(PPOff ? true : O->bPostProcessOff); }
		}
		if (bDeactivate) { C->Deactivate(); }
		else if (O->bActive && !C->IsActive()) { C->Activate(false); }
	}
}

static FAutoConsoleCommandWithWorldAndArgs GEWNPCCostCommand(
	TEXT("ew.NPCCost"),
	TEXT("ew.NPCCost <masker>|list - meetcommando: kosten van NPC-onderdelen uitzetten (1 haarsimulatie, 2 haar weg, 4 gezicht-")
	TEXT("postprocess, 8 andere meshes niet tikken, 16 overige componenten niet tikken; 0 = terug)."),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		if (!World) { return; }
		const bool bList = Args.Num() > 0 && Args[0] == TEXT("list");
		const int32 Mask = (!bList && Args.Num() > 0) ? FCString::Atoi(*Args[0]) : 0;
		int32 NPCs = 0, Grooms = 0, Niagara = 0, Meshes = 0, Others = 0;
		for (TActorIterator<ACharacter> It(World); It; ++It)
		{
			if (!It->FindComponentByClass<UEWDailyRoutineComponent>()) { continue; }
			const UEWAppearanceComponent* App = It->FindComponentByClass<UEWAppearanceComponent>();
			AActor* Spawned = App ? App->GetSpawnedActor() : nullptr;
			if (!Spawned) { continue; }
			++NPCs;
			if (!bList)
			{
				if (USkeletalMeshComponent* M = It->GetMesh()) { EWCostApply(M, (Mask & 32) != 0, false, -1, false); }
				if (USkeletalMeshComponent* B = App->GetBodyComponent()) { EWCostApply(B, (Mask & 64) != 0, false, -1, false); }
				if (UActorComponent* CM = It->FindComponentByClass<UCharacterMovementComponent>()) { EWCostApply(CM, (Mask & 128) != 0, false, -1, false); }
				const bool bActorTick = !(Mask & 256);
				if (It->IsActorTickEnabled() != bActorTick) { It->SetActorTickEnabled(bActorTick); }
			}
			TInlineComponentArray<UActorComponent*> Comps(Spawned);
			for (UActorComponent* C : Comps)
			{
				if (bList && NPCs == 1)
				{
					UE_LOG(LogExoworld, Display, TEXT("[EW] NPCCost %s: %s (%s) tick %d interval %.3f actief %d"), *It->GetName(),
						*C->GetName(), *C->GetClass()->GetName(), C->IsComponentTickEnabled() ? 1 : 0, C->GetComponentTickInterval(),
						C->IsActive() ? 1 : 0);
					if (const USkeletalMeshComponent* SK = Cast<USkeletalMeshComponent>(C))
					{
						const USkinnedMeshComponent* Leader = SK->LeaderPoseComponent.Get();
						const UAnimInstance* AI = SK->GetAnimInstance();
						const UAnimInstance* PP = SK->GetPostProcessInstance();
						UE_LOG(LogExoworld, Display, TEXT("[EW] NPCCost    leader %s, anim %s, postprocess %s, modus %d, URO %d"),
							Leader ? *Leader->GetName() : TEXT("-"), AI ? *AI->GetClass()->GetName() : TEXT("-"),
							PP ? *PP->GetClass()->GetName() : TEXT("-"), static_cast<int32>(SK->GetAnimationMode()),
							SK->bEnableUpdateRateOptimizations ? 1 : 0);
					}
				}
				if (bList) { continue; }
				if (UGroomComponent* G = Cast<UGroomComponent>(C))
				{
					++Grooms;
					EWCostApply(G, (Mask & 3) != 0, (Mask & 2) != 0, -1, false);
					for (int32 i = 0; UNiagaraComponent* N = G->GetNiagaraComponent(i); ++i)
					{
						++Niagara;
						if (Mask & 3) { N->Deactivate(); } else { N->Activate(false); }   // geen tick schakelen (Niagara-ensure)
					}
				}
				else if (C->IsA<UNiagaraComponent>())
				{
					continue;                                       // hoort bij een groom (hierboven)
				}
				else if (USkeletalMeshComponent* SK = Cast<USkeletalMeshComponent>(C))
				{
					if (SK == App->GetBodyComponent()) { continue; }
					++Meshes;
					EWCostApply(SK, (Mask & 8) != 0, false, (Mask & 4) ? 1 : 0, false);
				}
				else
				{
					++Others;
					EWCostApply(C, (Mask & 16) != 0, false, -1, false);
				}
			}
		}
		UE_LOG(LogExoworld, Display, TEXT("[EW] ew.NPCCost %s: %d NPC's, %d grooms (%d Niagara), %d andere meshes, %d overige"),
			bList ? TEXT("list") : *FString::FromInt(Mask), NPCs, Grooms, Niagara, Meshes, Others);
	}));

// ew.NPCBodyLOD meteen laten gelden (A/B in één run), niet pas bij de volgende detailwissel
static void EWOnBodyLODChanged(IConsoleVariable*)
{
	for (TObjectIterator<UEWAppearanceComponent> It; It; ++It)
	{
		if (It->GetWorld() && It->GetWorld()->IsGameWorld())
		{
			It->ReapplyAnimDetail();
		}
	}
}
static struct FEWBodyLODHook
{
	FEWBodyLODHook()
	{
		CVarEWNPCBodyLOD->SetOnChangedCallback(FConsoleVariableDelegate::CreateStatic(&EWOnBodyLODChanged));
	}
} GEWBodyLODHook;

// ew.Praat [seconden=4]: laat de speler "praten" (mondbeweging, zonder ondertitel) - om de mond te testen
static FAutoConsoleCommandWithWorldAndArgs GEWPraatCommand(
	TEXT("ew.Praat"),
	TEXT("ew.Praat [seconden=4] [cam] - mondbeweging van de speler (zoals bij een ondertitel van een NPC); cam: camera voor het gezicht."),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		APlayerController* PC = World ? World->GetFirstPlayerController() : nullptr;
		APawn* P = PC ? PC->GetPawn() : nullptr;
		UEWAppearanceComponent* App = P ? P->FindComponentByClass<UEWAppearanceComponent>() : nullptr;
		if (App)
		{
			App->Talk(Args.Num() && Args[0].IsNumeric() ? FCString::Atof(*Args[0]) : 4.f);
		}
		if (P && Args.Contains(TEXT("cam")))
		{
			// losse camera 85 cm recht voor het gezicht (speler zichtbaar; een eerdere ew.Cam verborg hem)
			P->SetActorHiddenInGame(false);
			TArray<AActor*> Attached;
			P->GetAttachedActors(Attached, true, true);
			for (AActor* A : Attached)
			{
				A->SetActorHiddenInGame(false);
			}
			const FVector F = P->GetActorForwardVector();
			// hoogte van het hoofd van dit uiterlijk (2026-11-30: de vaste 68 cm boven het midden sneed Talora's mond af)
			FVector At = P->GetActorLocation() + F * 85.f + FVector(0.f, 0.f, 68.f);
			const USkeletalMeshComponent* Body = App ? App->GetBodyComponent() : nullptr;
			if (Body && Body->DoesSocketExist(TEXT("head")))
			{
				const FVector Head = Body->GetSocketLocation(TEXT("head"));
				At = Head + F * 85.f + FVector(0.f, 0.f, 9.f);
			}
			const float Yaw = (-F).Rotation().Yaw;
			PC->ConsoleCommand(FString::Printf(TEXT("ew.Cam %.0f %.0f %.0f -3 %.0f 28 show"), At.X, At.Y, At.Z, Yaw));
		}
	}));

