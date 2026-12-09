#include "Camera/CameraActor.h"
#include "Misc/App.h"
#include "InputKeyEventArgs.h"
#include "InputCoreTypes.h"
#include "GenericPlatform/GenericPlatformInputDeviceMapper.h"
#include "Misc/Paths.h"
#include "Misc/DateTime.h"
#include "UnrealClient.h"
#include "Camera/CameraComponent.h"
#include "Containers/Ticker.h"
#include "GameFramework/Pawn.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "Engine/World.h"
#include "WorldPartition/WorldPartitionSubsystem.h"
#include "GameFramework/PlayerController.h"
#include "ExoworldCore.h"
#include "HAL/IConsoleManager.h"
#include "EngineUtils.h"
#include "Components/StaticMeshComponent.h"
#include "Components/PrimitiveComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/SkeletalMesh.h"
#include "Components/SkinnedMeshComponent.h"
#include "Engine/Texture.h"
#include "Engine/TextureStreamingTypes.h"
#include "ContentStreaming.h"
#include "Streaming/RenderAssetOwnerStreamingState.h"

/**
 * ew.After <seconden> <commando...> - voert een consolecommando later uit. Gebruikt de kern-ticker
 * (niet de timer van de wereld), dus het werkt ook nadat een kaart opnieuw geladen is.
 * Bedoeld om tests achter elkaar te zetten in -ExecCmds, bijv.
 * "ew.TestPutDown <item>,ew.After 6 ew.Save,ew.After 8 ew.Load,ew.After 14 ew.ListPickups".
 */
static FAutoConsoleCommandWithWorldAndArgs GEWAfterCommand(
	TEXT("ew.After"),
	TEXT("ew.After <seconden> <commando...> - voert het commando na zoveel seconden uit (ook na laden van een kaart)."),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld*)
	{
		if (Args.Num() < 2)
		{
			UE_LOG(LogExoworld, Warning, TEXT("ew.After <seconden> <commando...>"));
			return;
		}
		const float Delay = FCString::Atof(*Args[0]);
		FString Command;
		for (int32 Index = 1; Index < Args.Num(); ++Index)
		{
			Command += (Index > 1 ? TEXT(" ") : TEXT("")) + Args[Index];
		}
		FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateLambda([Command](float)
		{
			// de huidige spelwereld op het moment van uitvoeren (na laden is dat een nieuwe)
			UWorld* World = GEngine && GEngine->GameViewport ? GEngine->GameViewport->GetWorld() : nullptr;
			UE_LOG(LogExoworld, Display, TEXT("ew.After: %s"), *Command);
			// via de speler, zodat ook cheats (ghost, BugItGo) en HighResShot werken
			APlayerController* PC = World ? World->GetFirstPlayerController() : nullptr;
			if (PC)
			{
				PC->ConsoleCommand(Command, true);
			}
			else if (GEngine)
			{
				GEngine->Exec(World, *Command);
			}
			return false;
		}), Delay);
	}));

// losse camera van ew.Cam (ook gebruikt door ew.CamTo)
static TWeakObjectPtr<ACameraActor> GEWCamActor;

/**
 * ew.Cam <x> <y> <z> <pitch> <yaw> [fov] [show] - zet het beeld op een losse camera en verbergt de speler (voor opnames:
 * met BugItGo hangt de derdepersoonscamera achter de speler, die dan in beeld staat of in een smalle straat in een
 * gevel zit). ew.Cam zonder argumenten: terug naar de speler.
 */
static FAutoConsoleCommandWithWorldAndArgs GEWCamCommand(
	TEXT("ew.Cam"),
	TEXT("ew.Cam <x> <y> <z> <pitch> <yaw> [fov] [show] [vrij] - losse camera ('vrij': uit muren/bomen schuiven), speler verborgen (met 'show' zichtbaar, bv. om zwemmen van opzij te zien); zonder argumenten terug naar de speler."),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		APlayerController* PC = World ? World->GetFirstPlayerController() : nullptr;
		if (!PC)
		{
			return;
		}
		TWeakObjectPtr<ACameraActor>& Camera = GEWCamActor;
		APawn* Pawn = PC->GetPawn();
		if (Args.Num() < 5)
		{
			if (Pawn)
			{
				Pawn->SetActorHiddenInGame(false);
				PC->SetViewTargetWithBlend(Pawn);
			}
			return;
		}
		if (!Camera.IsValid() || Camera->GetWorld() != World)
		{
			FActorSpawnParameters Params;
			Params.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
			Camera = World->SpawnActor<ACameraActor>(FVector::ZeroVector, FRotator::ZeroRotator, Params);
		}
		if (!Camera.IsValid())
		{
			return;
		}
		FVector Location(FCString::Atod(*Args[0]), FCString::Atod(*Args[1]), FCString::Atod(*Args[2]));
		const FRotator Rotation(FCString::Atod(*Args[3]), FCString::Atod(*Args[4]), 0.0);
		// 'vrij' (2026-11-27, rondgang op spelerhoogte): staat de camera in iets of zit er binnen 1,5 m iets voor de lens,
		// schuif dan per meter (horizontaal) in de kijkrichting op, hooguit 25 m
		if (Args.Contains(TEXT("vrij")))
		{
			FVector Dir = Rotation.Vector();
			Dir.Z = 0.0;
			Dir = Dir.GetSafeNormal();
			FCollisionQueryParams Q(SCENE_QUERY_STAT(EWCamFree), true);
			if (APawn* P = PC->GetPawn())
			{
				Q.AddIgnoredActor(P);
			}
			int32 Moved = 0;
			for (; Moved < 25; ++Moved)
			{
				const bool bInside = World->OverlapAnyTestByChannel(Location, FQuat::Identity, ECC_Visibility, FCollisionShape::MakeSphere(30.f), Q);
				FHitResult Hit;
				const bool bBlocked = World->LineTraceSingleByChannel(Hit, Location, Location + Rotation.Vector() * 150.f, ECC_Visibility, Q);
				if (!bInside && !bBlocked)
				{
					break;
				}
				Location += Dir * 100.f;
			}
			if (Moved > 0)
			{
				UE_LOG(LogExoworld, Display, TEXT("[EW] ew.Cam vrij: %d m opgeschoven"), Moved);
			}
		}
		Camera->SetActorLocationAndRotation(Location, Rotation);
		UCameraComponent* Cam = Camera->GetCameraComponent();
		Cam->SetConstraintAspectRatio(false);
		Cam->SetFieldOfView(Args.Num() > 5 && Args[5].IsNumeric() ? FCString::Atof(*Args[5]) : 70.f);
		const bool bShowPawn = Args.Contains(TEXT("show"));
		if (Pawn && !bShowPawn)
		{
			Pawn->SetActorHiddenInGame(true);          // ook aangehangen actors (MetaHuman-uiterlijk) via de wortel
			TArray<AActor*> Attached;
			Pawn->GetAttachedActors(Attached, true, true);
			for (AActor* Actor : Attached)
			{
				Actor->SetActorHiddenInGame(true);
			}
		}
		PC->SetViewTarget(Camera.Get());
		UE_LOG(LogExoworld, Display, TEXT("ew.Cam: %s %s"), *Location.ToString(), *Rotation.ToString());
	}));

/**
 * ew.CamTo <x> <y> <z> <pitch> <yaw> <seconden> [fov] (2026-12-02, bewegende beelden voor de blog): laat de camera van
 * ew.Cam rustig (zacht beginnen en stoppen) naar een nieuwe plek en kijkrichting glijden. Eerst ew.Cam voor het begin.
 */
static FAutoConsoleCommandWithWorldAndArgs GEWCamToCommand(
	TEXT("ew.CamTo"),
	TEXT("ew.CamTo <x> <y> <z> <pitch> <yaw> <seconden> [fov] - camera van ew.Cam glijdt in zoveel seconden naar deze plek."),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld*)
	{
		ACameraActor* Camera = GEWCamActor.Get();
		if (!Camera || Args.Num() < 6)
		{
			UE_LOG(LogExoworld, Warning, TEXT("ew.CamTo: eerst ew.Cam; ew.CamTo <x> <y> <z> <pitch> <yaw> <seconden> [fov]"));
			return;
		}
		const FVector From = Camera->GetActorLocation();
		const FRotator FromRot = Camera->GetActorRotation();
		const FVector To(FCString::Atod(*Args[0]), FCString::Atod(*Args[1]), FCString::Atod(*Args[2]));
		const FRotator ToRot(FCString::Atod(*Args[3]), FCString::Atod(*Args[4]), 0.0);
		const float Duration = FMath::Max(0.1f, FCString::Atof(*Args[5]));
		const float FromFov = Camera->GetCameraComponent()->FieldOfView;
		const float ToFov = Args.Num() > 6 ? FCString::Atof(*Args[6]) : FromFov;
		TWeakObjectPtr<ACameraActor> Weak(Camera);
		TSharedRef<float> Elapsed = MakeShared<float>(0.f);
		FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateLambda([=](float Dt)
		{
			ACameraActor* Cam = Weak.Get();
			if (!Cam)
			{
				return false;
			}
			*Elapsed += Dt;
			const float T = FMath::Clamp(*Elapsed / Duration, 0.f, 1.f);
			const float S = T * T * (3.f - 2.f * T);
			const FRotator Delta = (ToRot - FromRot).GetNormalized();
			Cam->SetActorLocationAndRotation(FMath::Lerp(From, To, S), FromRot + Delta * S);
			Cam->GetCameraComponent()->SetFieldOfView(FMath::Lerp(FromFov, ToFov, S));
			return T < 1.f;
		}));
		UE_LOG(LogExoworld, Display, TEXT("ew.CamTo: %s in %.1f s"), *To.ToString(), Duration);
	}));

/**
 * ew.Record <seconden> <map> [fps] (2026-12-02, bewegende beelden voor de blog): slaat zoveel seconden lang elk beeld op
 * als <map>/f_00000.png enz. Tijdens de opname loopt het spel met een vaste stap (1/fps, standaard 30), zodat de beweging
 * vloeiend blijft, ook al maakt het opslaan het spel trager. Alleen het spelbeeld, geen bureaublad. Daarna weer normaal.
 */
static FAutoConsoleCommandWithWorldAndArgs GEWRecordCommand(
	TEXT("ew.Record"),
	TEXT("ew.Record <seconden> <map> [fps] - slaat elk spelbeeld op (vaste tijdstap) voor een filmpje."),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld*)
	{
		if (Args.Num() < 2)
		{
			UE_LOG(LogExoworld, Warning, TEXT("ew.Record <seconden> <map> [fps]"));
			return;
		}
		const float Fps = Args.Num() > 2 ? FMath::Clamp(FCString::Atof(*Args[2]), 10.f, 60.f) : 30.f;
		const int32 Frames = FMath::Max(1, FMath::RoundToInt(FCString::Atof(*Args[0]) * Fps));
		const FString Dir = Args[1];
		const bool bWasFixed = FApp::UseFixedTimeStep();
		const double OldDelta = FApp::GetFixedDeltaTime();
		FApp::SetUseFixedTimeStep(true);
		FApp::SetFixedDeltaTime(1.0 / Fps);
		TSharedRef<int32> Index = MakeShared<int32>(0);
		UE_LOG(LogExoworld, Display, TEXT("[EW] ew.Record: %d beelden naar %s"), Frames, *Dir);
		FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateLambda([=](float)
		{
			if (*Index >= Frames)
			{
				FApp::SetUseFixedTimeStep(bWasFixed);
				FApp::SetFixedDeltaTime(OldDelta);
				UE_LOG(LogExoworld, Display, TEXT("[EW] ew.Record klaar: %d beelden in %s"), Frames, *Dir);
				return false;
			}
			FScreenshotRequest::RequestScreenshot(FString::Printf(TEXT("%s/f_%05d.png"), *Dir, *Index), false, false);
			++(*Index);
			return true;
		}));
	}));

/**
 * ew.WalkTest <x> <y> <z> <yaw> [seconden] [label] (2026-11-27, afspraak "testen als speler"): zet de speler op (x, y, z),
 * kijkrichting yaw, en laat hem zoveel seconden (standaard 3) rechtuit lopen. Logt hoe ver hij kwam; botst hij ergens
 * tegen, dan is de afstand veel kleiner dan loopsnelheid x tijd. Zo is "kan ik hier doorheen lopen?" te meten.
 * 2026-12-09 (route HQ01): staat de speler al binnen 6 m van het begin, dan geen teleport (een teleport naar nog niet
 * geladen cellen laat World Partition seconden blokkeren = nep-haperingen in de meting); en een frame telt hooguit 0,1 s
 * looptijd (anders "loopt" hij tijdens een hapering van 4 s en lijkt hij vast te zitten).
 */
static FAutoConsoleCommandWithWorldAndArgs GEWWalkTestCommand(
	TEXT("ew.WalkTest"),
	TEXT("ew.WalkTest <x> <y> <z> <yaw> [seconden=3] [label] - speler loopt rechtuit; logt de afgelegde afstand."),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		APlayerController* PC = World ? World->GetFirstPlayerController() : nullptr;
		APawn* Pawn = PC ? PC->GetPawn() : nullptr;
		if (!Pawn || Args.Num() < 4)
		{
			return;
		}
		const FVector Start(FCString::Atod(*Args[0]), FCString::Atod(*Args[1]), FCString::Atod(*Args[2]));
		const float Yaw = FCString::Atof(*Args[3]);
		const float Dur = Args.Num() > 4 ? FCString::Atof(*Args[4]) : 3.f;
		const FString Label = Args.Num() > 5 ? Args[5] : TEXT("");
		if (FVector::Dist2D(Pawn->GetActorLocation(), Start) > 600.f)
		{
			Pawn->TeleportTo(Start, FRotator(0.f, Yaw, 0.f));
		}
		PC->SetControlRotation(FRotator(0.f, Yaw, 0.f));
		TWeakObjectPtr<APawn> WeakPawn(Pawn);
		TSharedRef<float> T = MakeShared<float>(0.f);
		const FVector Dir = FRotator(0.f, Yaw, 0.f).Vector();
		FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateLambda([WeakPawn, T, Dur, Dir, Label](float Dt)
		{
			APawn* P = WeakPawn.Get();
			if (!P)
			{
				return false;
			}
			*T += FMath::Min(Dt, 0.1f);
			if (*T < 0.5f)                                  // eerst landen
			{
				return true;
			}
			static TMap<FString, FVector> StartAt;
			if (!StartAt.Contains(Label))
			{
				StartAt.Add(Label, P->GetActorLocation());
			}
			if (*T < Dur + 0.5f)
			{
				P->AddMovementInput(Dir, 1.f);
				return true;
			}
			const FVector A = StartAt.FindAndRemoveChecked(Label);
			const FVector B = P->GetActorLocation();
			const float Along = FVector::DotProduct(B - A, Dir);
			UE_LOG(LogExoworld, Display, TEXT("[EW] WalkTest %s: %.0f cm rechtuit in %.1f s (%.0f cm/s), eind %s"), *Label, Along, Dur,
				Along / FMath::Max(Dur, 0.1f), *B.ToString());
			return false;
		}));
	}));

/**
 * ew.Key <toets> [houd_s] (2026-12-09, OORDEEL_v09: "speeltest met echte invoer"): drukt een toets via de
 * PlayerController in (zoals het toetsenbord: Enhanced Input, toetsbinding, focus en prompt doen mee) en laat hem na
 * houd_s (standaard 0,15 s) weer los. Voorbeeld: ew.Key E, ew.Key W 3 (3 s vooruit lopen).
 */
static FAutoConsoleCommandWithWorldAndArgs GEWKeyCommand(
	TEXT("ew.Key"),
	TEXT("ew.Key <toets> [houd_s] - druk een toets in als de speler (E, W, SpaceBar ...) en laat na houd_s los."),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		APlayerController* PC = World ? World->GetFirstPlayerController() : nullptr;
		const FKey Key = Args.Num() > 0 ? FKey(*Args[0]) : EKeys::Invalid;
		if (!PC || !Key.IsValid())
		{
			UE_LOG(LogExoworld, Warning, TEXT("ew.Key: geen speler of onbekende toets '%s'"), Args.Num() ? *Args[0] : TEXT(""));
			return;
		}
		const float Hold = Args.Num() > 1 ? FCString::Atof(*Args[1]) : 0.15f;
		const FInputDeviceId Device = IPlatformInputDeviceMapper::Get().GetDefaultInputDevice();
		FViewport* Viewport = GEngine && GEngine->GameViewport ? GEngine->GameViewport->Viewport : nullptr;
		PC->InputKey(FInputKeyEventArgs(Viewport, Device, Key, IE_Pressed, FPlatformTime::Cycles64()));
		UE_LOG(LogExoworld, Display, TEXT("[EW] ew.Key %s ingedrukt (%.2f s)"), *Key.ToString(), Hold);
		TWeakObjectPtr<APlayerController> WeakPC(PC);
		TSharedRef<float> Left = MakeShared<float>(Hold);
		FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateLambda([WeakPC, Key, Device, Left](float Dt)
		{
			if ((*Left -= Dt) > 0.f)
			{
				return true;
			}
			if (APlayerController* P = WeakPC.Get())
			{
				FViewport* V = GEngine && GEngine->GameViewport ? GEngine->GameViewport->Viewport : nullptr;
				P->InputKey(FInputKeyEventArgs(V, Device, Key, IE_Released, FPlatformTime::Cycles64()));
			}
			return false;
		}));
	}));

/**
 * ew.LookAt <x> <y> <z> (2026-12-09, speeltest met echte invoer): draait de camera van de speler naar een punt, zoals
 * de muis (alleen de kijkrichting; lopen doet WalkTest). Nodig vóór een E op iets dat niet in de looprichting ligt.
 */
static FAutoConsoleCommandWithWorldAndArgs GEWLookAtCommand(
	TEXT("ew.LookAt"),
	TEXT("ew.LookAt <x> <y> <z> - draai de camera van de speler naar dit punt (als met de muis)."),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		APlayerController* PC = World ? World->GetFirstPlayerController() : nullptr;
		if (!PC || Args.Num() < 3)
		{
			UE_LOG(LogExoworld, Warning, TEXT("ew.LookAt: geen speler of geen punt (x y z)"));
			return;
		}
		FVector Cam;
		FRotator CamRot;
		PC->GetPlayerViewPoint(Cam, CamRot);
		const FVector Target(FCString::Atof(*Args[0]), FCString::Atof(*Args[1]), FCString::Atof(*Args[2]));
		const FRotator Look = (Target - Cam).Rotation();
		PC->SetControlRotation(FRotator(Look.Pitch, Look.Yaw, 0.f));
		UE_LOG(LogExoworld, Display, TEXT("[EW] ew.LookAt: yaw %.0f pitch %.0f (%.1f m)"), Look.Yaw, Look.Pitch, FVector::Dist(Cam, Target) / 100.f);
	}));

/**
 * ew.ShotUI <naam> (2026-12-09, OORDEEL_v09: knop-hints en ondertitels stonden niet op de bewijsfoto's, want HighResShot
 * en ew.Shot nemen het beeld zonder interface): screenshot MET interface naar Saved/Screenshots/UI/<naam>.png.
 */
static FAutoConsoleCommandWithWorldAndArgs GEWShotUICommand(
	TEXT("ew.ShotUI"),
	TEXT("ew.ShotUI <naam> - screenshot met interface (prompts, ondertitels) naar Saved/Screenshots/UI/<naam>.png."),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		const FString Name = Args.Num() > 0 ? Args[0] : FDateTime::Now().ToString(TEXT("%H%M%S"));
		const FString File = FPaths::ConvertRelativePathToFull(FPaths::ProjectSavedDir() / TEXT("Screenshots") / TEXT("UI") / (Name + TEXT(".png")));
		FScreenshotRequest::RequestScreenshot(File, true, false);
		UE_LOG(LogExoworld, Display, TEXT("[EW] ShotUI: %s"), *File);
	}));

/**
 * ew.ShotLoaded [max_s] (2026-11-27): screenshot (HighResShot 1) pas als World Partition rond de camera klaar is met
 * laden (minimaal 1 s, hooguit max_s = 30 s), plus 1,5 s voor textures/Nanite. Aanleiding: na ew.Cam ver van de speler
 * stond de Nieuwstadpoort na 4 s nog niet in beeld (pas na ~20 s) - opnames van verre plekken misten gebouwen.
 */
static FAutoConsoleCommandWithWorldAndArgs GEWShotLoadedCommand(
	TEXT("ew.ShotLoaded"),
	TEXT("ew.ShotLoaded [max_s] - wacht tot World Partition klaar is met laden (max 30 s), dan HighResShot 1; logt de wachttijd."),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		if (!World)
		{
			return;
		}
		const float MaxS = Args.Num() > 0 ? FCString::Atof(*Args[0]) : 30.f;
		TWeakObjectPtr<UWorld> WeakWorld(World);
		TSharedRef<float> Elapsed = MakeShared<float>(0.f);
		TSharedRef<float> DoneAt = MakeShared<float>(-1.f);
		FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateLambda([WeakWorld, Elapsed, DoneAt, MaxS](float Dt)
		{
			UWorld* W = WeakWorld.Get();
			if (!W)
			{
				return false;
			}
			*Elapsed += Dt;
			if (*DoneAt < 0.f)
			{
				UWorldPartitionSubsystem* WPS = W->GetSubsystem<UWorldPartitionSubsystem>();
				const bool bLoaded = !WPS || WPS->IsAllStreamingCompleted();
				if ((*Elapsed > 1.f && bLoaded) || *Elapsed > MaxS)
				{
					*DoneAt = *Elapsed;
					UE_LOG(LogExoworld, Display, TEXT("[EW] ShotLoaded: %s na %.1f s"), bLoaded ? TEXT("geladen") : TEXT("NIET geladen (time-out)"), *Elapsed);
				}
				return true;
			}
			if (*Elapsed - *DoneAt < 1.5f)
			{
				return true;
			}
			// via de spelercontroller: GEngine->Exec(World, ...) ving de editorviewport (beeld van de editorcamera)
			if (APlayerController* PC = W->GetFirstPlayerController())
			{
				PC->ConsoleCommand(TEXT("HighResShot 1"));
			}
			return false;
		}));
	}));

/**
 * ew.StreamDebug <meshnaam-deel> [refresh] - texture streaming per mesh (roadmap 3b): laat per StaticMeshComponent met
 * die mesh zien of het streaming-systeem hem als statisch/dynamisch kent, of de mesh nog compileert, en welke textures
 * (met texelfactor) hij nu zou aanmelden. Met 'refresh' wordt de component opnieuw aangemeld (NotifyPrimitiveUpdated).
 */
static FAutoConsoleCommandWithWorldAndArgs GEWStreamDebugCommand(
	TEXT("ew.StreamDebug"),
	TEXT("ew.StreamDebug <meshnaam-deel> [refresh] - toont hoe texture streaming deze meshes ziet; refresh = opnieuw aanmelden."),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		if (Args.Num() < 1 || !World)
		{
			UE_LOG(LogExoworld, Warning, TEXT("ew.StreamDebug <meshnaam-deel> [refresh]"));
			return;
		}
		const bool bRefresh = Args.Num() > 1 && Args[1].Equals(TEXT("refresh"), ESearchCase::IgnoreCase);
		int32 Count = 0;
		for (TObjectIterator<UStaticMeshComponent> It; It; ++It)
		{
			UStaticMeshComponent* Comp = *It;
			if (Comp->GetWorld() != World || !Comp->GetStaticMesh() || !Comp->GetStaticMesh()->GetName().Contains(Args[0]))
			{
				continue;
			}
			++Count;
			const FRenderAssetOwnerStreamingState& State = Comp->GetStreamingState();
			UE_LOG(LogExoworld, Display, TEXT("ew.StreamDebug: %s (%s) mobiliteit=%d geregistreerd=%d renderstate=%d compileert=%d statisch=%d dynamisch=%d level=%s"),
				*Comp->GetStaticMesh()->GetName(), *GetNameSafe(Comp->GetOwner()), (int32)Comp->Mobility.GetValue(), Comp->IsRegistered(),
				Comp->IsRenderStateCreated(), Comp->GetStaticMesh()->IsCompiling(), State.IsAttachedToStreamingManagerAsStatic(),
				State.IsHandledByStreamingManagerAsDynamic(), *GetNameSafe(Comp->GetComponentLevel()));
			FStreamingTextureLevelContext Context(EMaterialQualityLevel::Num, Comp);
			TArray<FStreamingRenderAssetPrimitiveInfo> Infos;
			Comp->GetStreamingRenderAssetInfo(Context, Infos);
			for (const FStreamingRenderAssetPrimitiveInfo& Info : Infos)
			{
				UE_LOG(LogExoworld, Display, TEXT("ew.StreamDebug:    %s texel=%.1f"), *GetNameSafe(Info.RenderAsset), Info.TexelFactor);
			}
			if (bRefresh)
			{
				IStreamingManager::Get().NotifyPrimitiveUpdated(Comp);
			}
		}
		UE_LOG(LogExoworld, Display, TEXT("ew.StreamDebug: %d componenten%s"), Count, bRefresh ? TEXT(", opnieuw aangemeld") : TEXT(""));
	}));

// ew.DrawStats [seconden=0.25] (2026-12-09, T10 stad 700-800 draw calls): telt de componenten die net getekend zijn
// (WasRecentlyRendered), gegroepeerd per actorklasse en per mesh: aantal componenten, materiaalsecties (~ draw calls per
// pass) en hoeveel daarvan schaduw werpen. Zo is te zien wat in de stad het meeste tekent.
static FAutoConsoleCommandWithWorldAndArgs GEWDrawStatsCommand(
	TEXT("ew.DrawStats"),
	TEXT("ew.DrawStats [s=0.25] - wat er net getekend is, per actorklasse en per mesh (componenten, secties, schaduw)."),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		if (!World)
		{
			return;
		}
		const float Recent = Args.Num() > 0 ? FCString::Atof(*Args[0]) : 0.25f;
		struct FRow { int32 Comps = 0; int32 Sections = 0; int32 Shadow = 0; int32 Instances = 0; int32 Nanite = 0; };
		TMap<FString, FRow> ByOwner, ByMesh;
		FRow Total;
		for (TObjectIterator<UPrimitiveComponent> It; It; ++It)
		{
			UPrimitiveComponent* C = *It;
			if (C->GetWorld() != World || !C->IsRegistered() || !C->IsVisible() || !C->WasRecentlyRendered(Recent))
			{
				continue;
			}
			const int32 Sec = FMath::Max(1, C->GetNumMaterials());
			const bool bShadow = C->CastShadow && C->bCastDynamicShadow;
			int32 Inst = 1;
			bool bNanite = false;
			FString Mesh = C->GetClass()->GetName();
			if (const UStaticMeshComponent* SM = Cast<UStaticMeshComponent>(C))
			{
				Mesh = GetNameSafe(SM->GetStaticMesh());
				bNanite = SM->GetStaticMesh() && SM->GetStaticMesh()->HasValidNaniteData() && !SM->bDisallowNanite;
			}
			else if (const USkinnedMeshComponent* SK = Cast<USkinnedMeshComponent>(C))
			{
				// bomen met wind (InstancedSkinnedMesh) en Nanite-skeletal: telden eerst als "niet Nanite"
				const USkeletalMesh* Asset = Cast<USkeletalMesh>(SK->GetSkinnedAsset());
				bNanite = SK->HasValidNaniteData() && !SK->bDisallowNanite;   // component-API: werkt ook buiten de editor
				Mesh = Asset ? Asset->GetName() + TEXT(" (skinned)") : Mesh;
				if (const UInstancedStaticMeshComponent* ISM = Cast<UInstancedStaticMeshComponent>(C))
				{
					Inst = ISM->GetInstanceCount();
					Mesh += TEXT(" (ISM)");
				}
			}
			const FString Owner = C->GetOwner() ? C->GetOwner()->GetClass()->GetName() : TEXT("-");
			for (FRow* R : { &ByOwner.FindOrAdd(Owner), &ByMesh.FindOrAdd(Mesh), &Total })
			{
				R->Comps++; R->Sections += Sec; R->Shadow += bShadow ? Sec : 0; R->Instances += Inst; R->Nanite += bNanite ? Sec : 0;
			}
		}
		auto Dump = [](const TCHAR* Title, TMap<FString, FRow>& Map, int32 Max)
		{
			// gesorteerd op secties zonder Nanite: die kosten elk een draw call (plus schaduw)
			Map.ValueSort([](const FRow& A, const FRow& B) { return A.Sections - A.Nanite > B.Sections - B.Nanite; });
			int32 N = 0;
			for (const TPair<FString, FRow>& P : Map)
			{
				if (N++ >= Max) break;
				UE_LOG(LogExoworld, Display, TEXT("ew.DrawStats %s %-40s comp %5d  secties %5d  nanite %5d  schaduw %5d  inst %6d"), Title, *P.Key,
					P.Value.Comps, P.Value.Sections, P.Value.Nanite, P.Value.Shadow, P.Value.Instances);
			}
		};
		const APawn* Pawn = World->GetFirstPlayerController() ? World->GetFirstPlayerController()->GetPawn() : nullptr;
		UE_LOG(LogExoworld, Display, TEXT("ew.DrawStats bij %s: %d componenten, %d secties (%d Nanite), %d met schaduw, %d instanties"),
			Pawn ? *Pawn->GetActorLocation().ToCompactString() : TEXT("-"), Total.Comps, Total.Sections, Total.Nanite, Total.Shadow, Total.Instances);
		Dump(TEXT("actor"), ByOwner, 20);
		Dump(TEXT("mesh "), ByMesh, 25);
	}));

// ew.Trace <x> <y> [z0=2000] [z1=-2000]: lijn van boven naar beneden; logt elke treffer (actor, component, z) - om
// onzichtbare botsing te vinden (2026-11-27: trapgat van het bolwerkhuisje)
static FAutoConsoleCommandWithWorldAndArgs GEWTraceCommand(
	TEXT("ew.Trace"),
	TEXT("ew.Trace <x> <y> [z0] [z1] - lijn omlaag; logt alle treffers (Visibility en Pawn-botsing)."),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		if (!World || Args.Num() < 2)
		{
			return;
		}
		const double X = FCString::Atod(*Args[0]), Y = FCString::Atod(*Args[1]);
		const double Z0 = Args.Num() > 2 ? FCString::Atod(*Args[2]) : 2000.0, Z1 = Args.Num() > 3 ? FCString::Atod(*Args[3]) : -2000.0;
		FCollisionQueryParams Q(TEXT("EWTrace"), true);
		TArray<FHitResult> Hits;
		World->LineTraceMultiByChannel(Hits, FVector(X, Y, Z0), FVector(X, Y, Z1), ECC_Pawn, Q);
		FString Out;
		for (const FHitResult& H : Hits)
		{
			Out += FString::Printf(TEXT(" | z %.0f %s.%s%s"), H.ImpactPoint.Z, H.GetActor() ? *H.GetActor()->GetActorNameOrLabel() : TEXT("-"),
				H.GetComponent() ? *H.GetComponent()->GetName() : TEXT("-"), H.bBlockingHit ? TEXT(" (blok)") : TEXT(""));
		}
		UE_LOG(LogExoworld, Display, TEXT("[EW] Trace (%.0f, %.0f):%s"), X, Y, Hits.Num() ? *Out : TEXT(" niets"));
	}));

// ew.CamHouse (2026-11-28, roadmap Verfijnen "testcamera's op de voorkant stonden bij 2 van 3 huizen voor een gevel zonder
// deur"): camera voor de echte voordeur van een huis. Zoekt het bouwset-actor HuisKit_<id> (setup_hattem_kit.py) en
// daarin het eerste deurblad (*Deur*_Blad); lokaal +X van het blad wijst naar de straat (huizen_kit.json). De camera komt
// <afstand> cm buiten de deur op 1,6 m hoogte en kijkt naar de deur; daarna gewoon ew.Cam (zelfde gedrag, ook 'show').
static FAutoConsoleCommandWithWorldAndArgs GEWCamHouseCommand(
	TEXT("ew.CamHouse"),
	TEXT("ew.CamHouse <huis-id, bv. 006379> [afstand cm=400] [fov=70] - camera buiten de echte voordeur, kijkend naar de deur."),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		if (!World || Args.Num() < 1)
		{
			return;
		}
		const FString Want = FString::Printf(TEXT("HuisKit_%s"), *Args[0]);
		const float Dist = Args.Num() > 1 ? FCString::Atof(*Args[1]) : 400.f;
		const float Fov = Args.Num() > 2 ? FCString::Atof(*Args[2]) : 70.f;
		for (TActorIterator<AActor> It(World); It; ++It)
		{
#if WITH_EDITOR
			const FString Label = It->GetActorLabel();
#else
			const FString Label = It->GetName();
#endif
			if (!Label.StartsWith(Want))
			{
				continue;
			}
			TArray<UStaticMeshComponent*> Comps;
			It->GetComponents<UStaticMeshComponent>(Comps);
			for (UStaticMeshComponent* C : Comps)
			{
				const UStaticMesh* M = C ? C->GetStaticMesh() : nullptr;
				const FString MeshName = M ? M->GetName() : FString();
				if (!MeshName.Contains(TEXT("Deur")) || !MeshName.EndsWith(TEXT("_Blad")))
				{
					continue;
				}
				FTransform T = C->GetComponentTransform();
				if (const UInstancedStaticMeshComponent* ISM = Cast<UInstancedStaticMeshComponent>(C))
				{
					if (ISM->GetInstanceCount() == 0 || !ISM->GetInstanceTransform(0, T, true))
					{
						continue;
					}
				}
				const FVector Out = T.GetUnitAxis(EAxis::X).GetSafeNormal2D();
				const FVector Door = T.GetLocation();
				const FVector Cam = Door + Out * Dist + FVector(0.f, 0.f, 160.f);
				const FRotator Look = (Door + FVector(0.f, 0.f, 100.f) - Cam).Rotation();
				UE_LOG(LogExoworld, Display, TEXT("[EW] CamHouse %s: deur %s (%s), camera %s"), *Args[0], *Door.ToCompactString(), *MeshName, *Cam.ToCompactString());
				if (GEngine)
				{
					GEngine->Exec(World, *FString::Printf(TEXT("ew.Cam %.0f %.0f %.0f %.1f %.1f %.0f"), Cam.X, Cam.Y, Cam.Z, Look.Pitch, Look.Yaw, Fov));
				}
				return;
			}
		}
		UE_LOG(LogExoworld, Warning, TEXT("[EW] CamHouse: geen deurblad gevonden voor %s"), *Want);
	}));
