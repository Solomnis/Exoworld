#pragma once

#include "NativeGameplayTags.h"

/** Gameplay-tags die in C++ gebruikt worden. Nieuwe tags voor content kunnen ook in Config/DefaultGameplayTags.ini. */
namespace EWTags
{
	// Soort interactie: bepaalt later ook de animatie en de UI
	EXOWORLDGAMEPLAY_API UE_DECLARE_GAMEPLAY_TAG_EXTERN(Interaction_Door);
	EXOWORLDGAMEPLAY_API UE_DECLARE_GAMEPLAY_TAG_EXTERN(Interaction_Pickup);
	EXOWORLDGAMEPLAY_API UE_DECLARE_GAMEPLAY_TAG_EXTERN(Interaction_Sit);
	EXOWORLDGAMEPLAY_API UE_DECLARE_GAMEPLAY_TAG_EXTERN(Interaction_Ladder);
}
