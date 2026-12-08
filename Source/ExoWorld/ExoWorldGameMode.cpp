// Copyright Epic Games, Inc. All Rights Reserved.

#include "ExoWorldGameMode.h"
#include "EngineUtils.h"
#include "EWSaveSubsystem.h"
#include "GameFramework/PlayerStart.h"
#include "Kismet/GameplayStatics.h"

const FName AExoWorldGameMode::NewGameStartTag(TEXT("NieuwSpel"));

AExoWorldGameMode::AExoWorldGameMode()
{
}

AActor* AExoWorldGameMode::ChoosePlayerStart_Implementation(AController* Player)
{
	UWorld* World = GetWorld();
	FName Wanted = NAME_None;
	const FString Option = UGameplayStatics::ParseOption(OptionsString, TEXT("Start"));
	if (!Option.IsEmpty())
	{
		Wanted = FName(*Option);
	}
	else
	{
		const UEWSaveSubsystem* Saves = UEWSaveSubsystem::Get(this);
		if (!Saves || Saves->GetFact(TEXT("HQ01.Gestart")) == 0)
		{
			Wanted = NewGameStartTag;
		}
	}
	if (World && !Wanted.IsNone())
	{
		for (TActorIterator<APlayerStart> It(World); It; ++It)
		{
			if (It->PlayerStartTag == Wanted)
			{
				return *It;
			}
		}
	}
	// zonder tag: de PlayerStart zonder tag (de oude vaste plek), anders de standaardkeuze
	if (World)
	{
		for (TActorIterator<APlayerStart> It(World); It; ++It)
		{
			if (It->PlayerStartTag.IsNone())
			{
				return *It;
			}
		}
	}
	return Super::ChoosePlayerStart_Implementation(Player);
}
