#include "Misc/AutomationTest.h"

#if WITH_DEV_AUTOMATION_TESTS

#include "EWGameplayTags.h"
#include "EWInventoryComponent.h"
#include "EWItemDefinition.h"

namespace
{
	UEWItemDefinition* MakeItem(float Weight, int32 MaxStack, std::initializer_list<FGameplayTag> Slots)
	{
		UEWItemDefinition* Item = NewObject<UEWItemDefinition>(GetTransientPackage());
		Item->Weight = Weight;
		Item->MaxStack = MaxStack;
		Item->PreferredSlots = Slots;
		return Item;
	}

	int32 EntriesIn(const UEWInventoryComponent* Inventory, const FGameplayTag& Slot)
	{
		return Inventory->GetEntries().FilterByPredicate([&Slot](const FEWInventoryEntry& E) { return E.Slot == Slot; }).Num();
	}
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FEWInventoryStackingTest, "Exoworld.Inventory.Stacking",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)
bool FEWInventoryStackingTest::RunTest(const FString& Parameters)
{
	UEWInventoryComponent* Inventory = NewObject<UEWInventoryComponent>(GetTransientPackage());
	UEWItemDefinition* Coin = MakeItem(0.003f, 100, { EWTags::Inventory_Slot_Pouch, EWTags::Inventory_Slot_Back });

	TestEqual(TEXT("150 munten passen"), Inventory->AddItem(Coin, 150), 0);
	TestEqual(TEXT("in twee stapels in de buidel"), EntriesIn(Inventory, EWTags::Inventory_Slot_Pouch), 2);
	TestEqual(TEXT("aantal klopt"), Inventory->CountItem(Coin), 150);
	TestEqual(TEXT("bijvullen vult eerst de halve stapel"), Inventory->AddItem(Coin, 30), 0);
	TestEqual(TEXT("nog steeds twee stapels"), EntriesIn(Inventory, EWTags::Inventory_Slot_Pouch), 2);
	TestEqual(TEXT("120 weghalen"), Inventory->RemoveItem(Coin, 120), 120);
	TestEqual(TEXT("60 over"), Inventory->CountItem(Coin), 60);
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FEWInventorySlotPreferenceTest, "Exoworld.Inventory.SlotPreference",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)
bool FEWInventorySlotPreferenceTest::RunTest(const FString& Parameters)
{
	UEWInventoryComponent* Inventory = NewObject<UEWInventoryComponent>(GetTransientPackage());
	UEWItemDefinition* Knife = MakeItem(0.3f, 1, { EWTags::Inventory_Slot_Belt, EWTags::Inventory_Slot_Back });

	// de riem heeft 3 plekken; het vierde mes gaat naar de rug
	TestEqual(TEXT("4 messen passen"), Inventory->AddItem(Knife, 4), 0);
	TestEqual(TEXT("3 aan de riem"), EntriesIn(Inventory, EWTags::Inventory_Slot_Belt), 3);
	TestEqual(TEXT("1 op de rug"), EntriesIn(Inventory, EWTags::Inventory_Slot_Back), 1);
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FEWInventoryWeightTest, "Exoworld.Inventory.WeightAndOverburden",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)
bool FEWInventoryWeightTest::RunTest(const FString& Parameters)
{
	UEWInventoryComponent* Inventory = NewObject<UEWInventoryComponent>(GetTransientPackage());
	UEWItemDefinition* Flour = MakeItem(25.f, 1, { EWTags::Inventory_Slot_Back });
	UEWItemDefinition* Box = MakeItem(3.f, 1, { EWTags::Inventory_Slot_Back });

	TestEqual(TEXT("een zak meel past"), Inventory->AddItem(Flour, 1), 0);
	TestFalse(TEXT("25 kg is nog niet overbelast"), Inventory->IsOverburdened());
	TestEqual(TEXT("tweede zak past niet (rug max 30 kg)"), Inventory->AddItem(Flour, 1), 1);
	TestEqual(TEXT("kistje past nog"), Inventory->AddItem(Box, 1), 0);
	TestEqual(TEXT("totaal 28 kg"), Inventory->GetTotalWeight(), 28.f, 0.001f);
	TestTrue(TEXT("28 kg is overbelast"), Inventory->IsOverburdened());
	TestEqual(TEXT("zak weghalen"), Inventory->RemoveItem(Flour, 1), 1);
	TestFalse(TEXT("daarna niet meer overbelast"), Inventory->IsOverburdened());
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FEWInventoryInvalidTest, "Exoworld.Inventory.InvalidInput",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)
bool FEWInventoryInvalidTest::RunTest(const FString& Parameters)
{
	UEWInventoryComponent* Inventory = NewObject<UEWInventoryComponent>(GetTransientPackage());
	UEWItemDefinition* NoSlot = MakeItem(1.f, 1, {});

	TestEqual(TEXT("geen voorwerp"), Inventory->AddItem(nullptr, 2), 2);
	TestEqual(TEXT("geen plek opgegeven"), Inventory->AddItem(NoSlot, 1), 1);
	TestEqual(TEXT("niets weg te halen"), Inventory->RemoveItem(NoSlot, 1), 0);
	TestEqual(TEXT("leeg"), Inventory->GetEntries().Num(), 0);
	return true;
}

#endif
