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
	EXOWORLDGAMEPLAY_API UE_DECLARE_GAMEPLAY_TAG_EXTERN(Interaction_Use);

	// Plekken op het lichaam waar voorwerpen gedragen worden
	EXOWORLDGAMEPLAY_API UE_DECLARE_GAMEPLAY_TAG_EXTERN(Inventory_Slot_Belt);
	EXOWORLDGAMEPLAY_API UE_DECLARE_GAMEPLAY_TAG_EXTERN(Inventory_Slot_Pouch);
	EXOWORLDGAMEPLAY_API UE_DECLARE_GAMEPLAY_TAG_EXTERN(Inventory_Slot_Back);
}
