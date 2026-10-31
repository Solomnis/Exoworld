#include "Containers/Ticker.h"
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
