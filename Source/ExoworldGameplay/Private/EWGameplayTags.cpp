#include "EWGameplayTags.h"

namespace EWTags
{
	UE_DEFINE_GAMEPLAY_TAG_COMMENT(Interaction_Door, "Interaction.Door", "Deur openen of sluiten");
	UE_DEFINE_GAMEPLAY_TAG_COMMENT(Interaction_Pickup, "Interaction.Pickup", "Voorwerp oppakken");
	UE_DEFINE_GAMEPLAY_TAG_COMMENT(Interaction_Sit, "Interaction.Sit", "Gaan zitten");
	UE_DEFINE_GAMEPLAY_TAG_COMMENT(Interaction_Ladder, "Interaction.Ladder", "Ladder op of af");
	UE_DEFINE_GAMEPLAY_TAG_COMMENT(Interaction_Use, "Interaction.Use", "Iets bedienen: knop, hendel, schakelaar");
	UE_DEFINE_GAMEPLAY_TAG_COMMENT(Interaction_Talk, "Interaction.Talk", "Praten met een NPC (dialoog-v0)");
	UE_DEFINE_GAMEPLAY_TAG_COMMENT(Interaction_Read, "Interaction.Read", "Iets lezen: plakkaat, brief, opschrift");

	UE_DEFINE_GAMEPLAY_TAG_COMMENT(Inventory_Slot_Belt, "Inventory.Slot.Belt", "Aan de riem: snel te pakken, weinig plek");
	UE_DEFINE_GAMEPLAY_TAG_COMMENT(Inventory_Slot_Pouch, "Inventory.Slot.Pouch", "Buidel: kleine, lichte dingen");
	UE_DEFINE_GAMEPLAY_TAG_COMMENT(Inventory_Slot_Back, "Inventory.Slot.Back", "Op de rug: groot en zwaar, traag te pakken");
}
