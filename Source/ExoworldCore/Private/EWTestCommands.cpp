#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Containers/Ticker.h"
#include "GameFramework/Pawn.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "ExoworldCore.h"
#include "HAL/IConsoleManager.h"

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

/**
 * ew.Cam <x> <y> <z> <pitch> <yaw> [fov] - zet het beeld op een losse camera en verbergt de speler (voor opnames:
 * met BugItGo hangt de derdepersoonscamera achter de speler, die dan in beeld staat of in een smalle straat in een
 * gevel zit). ew.Cam zonder argumenten: terug naar de speler.
 */
static FAutoConsoleCommandWithWorldAndArgs GEWCamCommand(
	TEXT("ew.Cam"),
	TEXT("ew.Cam <x> <y> <z> <pitch> <yaw> [fov] - losse camera, speler verborgen; zonder argumenten terug naar de speler."),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		APlayerController* PC = World ? World->GetFirstPlayerController() : nullptr;
		if (!PC)
		{
			return;
		}
		static TWeakObjectPtr<ACameraActor> Camera;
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
		const FVector Location(FCString::Atod(*Args[0]), FCString::Atod(*Args[1]), FCString::Atod(*Args[2]));
		const FRotator Rotation(FCString::Atod(*Args[3]), FCString::Atod(*Args[4]), 0.0);
		Camera->SetActorLocationAndRotation(Location, Rotation);
		UCameraComponent* Cam = Camera->GetCameraComponent();
		Cam->SetConstraintAspectRatio(false);
		Cam->SetFieldOfView(Args.Num() > 5 ? FCString::Atof(*Args[5]) : 70.f);
		if (Pawn)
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
