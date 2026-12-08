// Copyright Epic Games, Inc. All Rights Reserved.

#pragma once

#include "CoreMinimal.h"
#include "GameFramework/GameModeBase.h"
#include "ExoWorldGameMode.generated.h"

/**
 *  GameMode van Exoworld (BP_ThirdPersonGameMode erft hiervan).
 *
 *  Startplek (order 002, HQ01): een PlayerStart met PlayerStartTag "NieuwSpel" is de start van een nieuw spel
 *  (veerstoep). Kaart-optie `?Start=<tag>` kiest een PlayerStart met die tag (bijv. `?Start=Wal` voor de oude vaste
 *  meetplek); zonder tag-PlayerStart of na het starten van HQ01 geldt de gewone keuze. Laden zet de speler daarna toch
 *  op de opgeslagen plek (UEWSaveSubsystem).
 */
UCLASS(abstract)
class AExoWorldGameMode : public AGameModeBase
{
	GENERATED_BODY()

public:
	AExoWorldGameMode();

	virtual AActor* ChoosePlayerStart_Implementation(AController* Player) override;

	static const FName NewGameStartTag;
};
