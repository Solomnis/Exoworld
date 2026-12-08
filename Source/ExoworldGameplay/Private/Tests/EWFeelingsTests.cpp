#include "Misc/AutomationTest.h"

#if WITH_DEV_AUTOMATION_TESTS

#include "EWFeelingsComponent.h"

namespace
{
	UEWFeelingsComponent* MakeFeelings(float Calm = 0.8f)
	{
		UEWFeelingsComponent* F = NewObject<UEWFeelingsComponent>(GetTransientPackage());
		FEWFeelingsState S;
		S.FactorCalm = Calm;
		S.Safety = 1.f;
		S.Warmth = 1.f;
		S.LastHour = 1000.0;
		F->SetState(S);
		return F;
	}

	const FName Zone(TEXT("Z1_1"));
	const FName Alone(TEXT("alleen"));
}

// GEVOELENS_NPC.md §3.4: m = 1 - (6/7)(1 - e^(-h/5)); eerste keer origineel = 2x (rustig), daarna de curve.
IMPLEMENT_SIMPLE_AUTOMATION_TEST(FEWFeelingsRepeatTest, "Exoworld.Feelings.Repeat",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)
bool FEWFeelingsRepeatTest::RunTest(const FString& Parameters)
{
	UEWFeelingsComponent* F = MakeFeelings();
	double Now = 1000.0;
	const float Expected[] = { 2.f, 0.85f, 0.72f, 0.61f };
	for (int32 i = 0; i < 4; ++i)
	{
		F->BeginActivity(NAME_None, NAME_None, NAME_None, Now);
		F->BeginActivity(TEXT("Eten"), Zone, Alone, Now);
		TestEqual(FString::Printf(TEXT("factor na %d keer"), i), F->LastFactor, Expected[i], 0.01f);
		TestEqual(FString::Printf(TEXT("dopamine na %d keer"), i), F->LastDopamine, 0.3f * Expected[i], 0.01f);
	}
	// heel vaak: naar 1/7
	for (int32 i = 0; i < 40; ++i)
	{
		F->BeginActivity(NAME_None, NAME_None, NAME_None, Now);
		F->BeginActivity(TEXT("Eten"), Zone, Alone, Now);
	}
	TestTrue(TEXT("na veel herhaling ~1/7"), F->LastFactor < 0.16f && F->LastFactor >= 1.f / 7.f - 0.001f);

	// andere plek = andere sleutel = origineel
	F->BeginActivity(NAME_None, NAME_None, NAME_None, Now);
	F->BeginActivity(TEXT("Eten"), TEXT("Z9_9"), Alone, Now);
	TestEqual(TEXT("andere plek origineel"), F->LastFactor, 2.f, 0.01f);
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FEWFeelingsRecoveryTest, "Exoworld.Feelings.Recovery",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)
bool FEWFeelingsRecoveryTest::RunTest(const FString& Parameters)
{
	UEWFeelingsComponent* F = MakeFeelings();
	const FName Key = UEWFeelingsComponent::MakeMemoryKey(EEWNeed::Fullness, TEXT("Eten"), Zone, Alone);
	double Now = 1000.0;
	for (int32 i = 0; i < 4; ++i)   // h = 4 (eerste keer telt ook)
	{
		F->BeginActivity(NAME_None, NAME_None, NAME_None, Now);
		F->BeginActivity(TEXT("Eten"), Zone, Alone, Now);
	}
	const float Now0 = F->GetRepeatFactor(Key, Now, 0.8f);
	const float After72 = F->GetRepeatFactor(Key, Now + 72.0, 0.8f);   // h = 2
	TestEqual(TEXT("h = 4"), Now0, 1.f - (6.f / 7.f) * (1.f - FMath::Exp(-4.f / 5.f)), 0.01f);
	TestEqual(TEXT("na 72 u h = 2"), After72, 0.72f, 0.01f);
	TestEqual(TEXT("na 7 dagen weer origineel"), F->GetRepeatFactor(Key, Now + 168.0, 0.8f), 2.f, 0.01f);
	TestEqual(TEXT("origineel maar bang: geen bonus"), F->GetRepeatFactor(Key, Now + 168.0, 0.15f), 1.f, 0.01f);
	TestEqual(TEXT("origineel half rustig"), F->GetRepeatFactor(Key, Now + 168.0, 0.4f), 1.5f, 0.01f);
	return true;
}

// De need wordt altijd gevuld, ook als dopamine laag is (anders verhongert een NPC die steeds brood eet).
IMPLEMENT_SIMPLE_AUTOMATION_TEST(FEWFeelingsNeedFilledTest, "Exoworld.Feelings.NeedAlwaysFilled",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)
bool FEWFeelingsNeedFilledTest::RunTest(const FString& Parameters)
{
	UEWFeelingsComponent* F = MakeFeelings();
	// Sinds 2026-11-26 (brood en stuivers) eet een NPC alleen met brood of geld; standaard 2 broden + 6 stuivers = 8
	// maaltijden. Deze test gaat over dopamine tegen need, niet over geld: genoeg brood voor 30 maaltijden.
	// (Verhongeren zonder brood en zonder geld is bedoeld gedrag; test faalde sinds 2026-11-26, gevonden 2026-12-08.)
	{
		FEWFeelingsState S = F->GetState();
		S.Bread = 30;
		F->SetState(S);
	}
	double Now = 1000.0;
	for (int32 Day = 0; Day < 10; ++Day)
	{
		for (int32 Meal = 0; Meal < 3; ++Meal)
		{
			F->BeginActivity(NAME_None, NAME_None, NAME_None, Now);
			F->Advance(5.0, 0.8f, 0.f);
			Now += 5.0;
			F->BeginActivity(TEXT("Eten"), Zone, Alone, Now);
			F->Advance(1.0, 0.8f, 0.f);
			Now += 1.0;
		}
		F->BeginActivity(TEXT("Slapen"), TEXT("Z0_0"), Alone, Now);
		F->Advance(6.0, 0.f, 0.f);
		Now += 6.0;
	}
	TestTrue(TEXT("na 10 dagen 3x hetzelfde brood niet verhongerd"), F->GetNeed(EEWNeed::Fullness) > 0.4f);
	F->BeginActivity(NAME_None, NAME_None, NAME_None, Now);
	F->BeginActivity(TEXT("Eten"), Zone, Alone, Now);
	TestTrue(TEXT("dopamine van hetzelfde brood laag (< 1/4)"), F->LastFactor < 0.25f);
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FEWFeelingsMoodTest, "Exoworld.Feelings.Mood",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)
bool FEWFeelingsMoodTest::RunTest(const FString& Parameters)
{
	// honger en geen slaap: stemming zakt naar grumpy
	UEWFeelingsComponent* Hungry = MakeFeelings();
	Hungry->BeginActivity(TEXT("Scheppen"), Zone, Alone, 1000.0);
	Hungry->Advance(20.0, 0.6f, 0.6f);
	TestTrue(TEXT("hongerig en moe: mood < 0,35"), Hungry->GetMood() < 0.35f);

	// goed gegeten, gepraat, warm binnen: tevreden
	UEWFeelingsComponent* Happy = MakeFeelings();
	FEWFeelingsState S = Happy->GetState();
	S.Hunger = 0.9f; S.Rest = 0.9f; S.Company = 0.8f; S.Make = 0.8f; S.NewThings = 0.7f; S.JoyStock = 0.8f; S.Esteem = 0.7f;
	Happy->SetState(S);
	Happy->BeginActivity(TEXT("Drinken"), Zone, TEXT("anderen"), 1000.0);
	Happy->Advance(3.0, 0.8f, 0.f);
	TestTrue(TEXT("tevreden: mood > 0,6"), Happy->GetMood() > 0.6f);
	TestTrue(TEXT("dopamine geeft energy"), Happy->GetAxisEnergy() > 0.5f);

	// slapen: energy plat, rest omhoog
	const float RestBefore = Happy->GetState().Rest;
	Happy->BeginActivity(TEXT("Slapen"), Zone, Alone, 1003.0);
	Happy->Advance(6.0, 0.f, 0.f);
	TestTrue(TEXT("slapend flat"), Happy->GetAxisEnergy() < 0.2f);
	TestTrue(TEXT("rest omhoog"), Happy->GetState().Rest >= RestBefore);

	// schrik: calm omlaag
	const float CalmBefore = Happy->GetNeed(EEWNeed::NeedCalm);
	Happy->ApplyFright(0.4f);
	TestTrue(TEXT("schrik: calm omlaag"), Happy->GetNeed(EEWNeed::NeedCalm) < CalmBefore - 0.15f);
	return true;
}

#endif
