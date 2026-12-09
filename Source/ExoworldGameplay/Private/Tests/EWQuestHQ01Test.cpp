#include "Misc/AutomationTest.h"

#if WITH_DEV_AUTOMATION_TESTS

#include "EWConversationData.h"
#include "EWQuestSubsystem.h"
#include "EWTollCheck.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"

/**
 * Order 002 T8: HQ01 "De laatste overtocht" van begin tot eind, met de echte bestanden (Config/EWQuests.json en
 * Config/EWGesprekken.json) en de echte keuzeregels, zonder kaart en zonder klok. Beide wegen door de Dijkpoort:
 * A = weggeld betalen bij de tolgaarder, B = uitstel van de poortwachter (direct gecontroleerd: alleen na Berend).
 * Wat de kaart doet (poortzone zet HQ01.PoortDoor, schuit zet Overgestoken/TouwVastgehouden, bed zet Verhaal.HQ) zit
 * in de missietest (Test-Missie-HQ01.ps1); hier zetten wij die feiten zelf.
 */
namespace
{
	struct FHQ01Sim
	{
		FAutomationTestBase& Test;
		const FEWQuestDef& Quest;
		TMap<FName, int32> Facts;
		TMap<FName, int32> Rotate;
		int32 Money = 1;

		int32 Get(FName F) const { const int32* V = Facts.Find(F); return V ? *V : 0; }
		int32 Step() const { return UEWQuestSubsystem::EvaluateStep(Quest, [this](FName F) { return Get(F); }); }

		/** Zoals UEWTalkComponent: kies een regel, betaal (cost) en zet het feit. Geeft de tekst terug ("" = geen regel). */
		FString Say(FName Profile, bool bGreet = false)
		{
			const FEWTalkProfile* P = FEWConversationData::Get().FindProfile(Profile);
			if (!Test.TestNotNull(*FString::Printf(TEXT("profiel %s"), *Profile.ToString()), P)) { return FString(); }
			const TArray<FEWTalkLine>& Lines = bGreet ? P->Greet : P->Talk;
			const int32 I = FEWConversationData::PickLine(Lines, [this](FName F) { return Get(F); }, Rotate.FindOrAdd(Profile));
			if (I == INDEX_NONE) { return FString(); }
			const FEWTalkLine& L = Lines[I];
			if (L.Cost > Money) { return L.NoMoney.ToString(); }
			Money -= L.Cost;
			if (!L.SetFact.IsNone()) { Facts.Add(L.SetFact, L.SetValue); }
			return L.Text.ToString();
		}

		bool GateOpen() const { return AEWTollCheck::MayPass(Get(TEXT("TolBetaald_Dijkpoort"))); }
	};

	const FName Tol(TEXT("TolBetaald_Dijkpoort"));
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FEWQuestHQ01Test, "Exoworld.Quest.HQ01",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)
bool FEWQuestHQ01Test::RunTest(const FString& Parameters)
{
	FString Json;
	TArray<FEWQuestDef> Quests;
	FString Error;
	if (!TestTrue(TEXT("Config/EWQuests.json leest"),
		FFileHelper::LoadFileToString(Json, *FPaths::Combine(FPaths::ProjectConfigDir(), TEXT("EWQuests.json")))
		&& UEWQuestSubsystem::ParseQuests(Json, Quests, Error)))
	{
		return false;
	}
	const FEWQuestDef* Quest = Quests.FindByPredicate([](const FEWQuestDef& Q) { return Q.Id == FName(TEXT("HQ01")); });
	if (!TestNotNull(TEXT("HQ01 aanwezig"), Quest)) { return false; }
	FEWConversationData::Reload();

	for (const TCHAR* Way : { TEXT("A (tol betalen)"), TEXT("B (uitstel)") })
	{
		const bool bA = Way[0] == TEXT('A');
		FHQ01Sim S{ *this, *Quest };
		auto Expect = [&](const TCHAR* What, int32 Want)
		{
			TestEqual(FString::Printf(TEXT("%s: %s -> stap %d"), Way, What, Want), S.Step(), Want);
		};

		Expect(TEXT("niet begonnen"), 0);
		TestTrue(FString::Printf(TEXT("%s: Berend groet en start de quest"), Way),
			S.Say(TEXT("Berend_Veer"), true).Contains(TEXT("riem kraakt")));
		Expect(TEXT("gegroet"), 1);

		// vóór Berend: geen uitstel en geen touw (twee voorwaarden)
		S.Say(TEXT("Poortwachter_Dijkpoort"));
		TestEqual(FString::Printf(TEXT("%s: geen uitstel vóór het gesprek met Berend"), Way), S.Get(Tol), 0);
		TestFalse(FString::Printf(TEXT("%s: poort dicht zonder tol"), Way), S.GateOpen());
		S.Say(TEXT("Touwslager_Markt"));
		TestEqual(FString::Printf(TEXT("%s: geen touw vóór Berend"), Way), S.Get(TEXT("HQ01.Touw")), 0);

		TestTrue(FString::Printf(TEXT("%s: Berend stuurt je om touw"), Way),
			S.Say(TEXT("Berend_Veer")).Contains(TEXT("touw")));
		Expect(TEXT("Berend gesproken"), 2);

		if (bA)
		{
			S.Money = 0;
			TestTrue(TEXT("A: zonder geld geen tol"), S.Say(TEXT("Tolgaarder_Dijkpoort")).Contains(TEXT("Geen geld")));
			TestFalse(TEXT("A: zonder geld blijft de poort dicht"), S.GateOpen());
			S.Money = 1;
			TestTrue(TEXT("A: tolgaarder neemt de stuiver"), S.Say(TEXT("Tolgaarder_Dijkpoort")).Contains(TEXT("stuiver")));
			TestEqual(TEXT("A: tol = 1"), S.Get(Tol), 1);
			TestEqual(TEXT("A: stuiver betaald"), S.Money, 0);
		}
		else
		{
			TestTrue(TEXT("B: poortwachter geeft uitstel"), S.Say(TEXT("Poortwachter_Dijkpoort")).Contains(TEXT("terugweg")));
			TestEqual(TEXT("B: tol = 2 (uitstel)"), S.Get(Tol), 2);
			TestEqual(TEXT("B: geen stuiver betaald"), S.Money, 1);
			TestFalse(TEXT("B: tolgaarder vraagt daarna niets meer"), S.Say(TEXT("Tolgaarder_Dijkpoort")).Contains(TEXT("stuiver")));
		}
		TestTrue(FString::Printf(TEXT("%s: poort open"), Way), S.GateOpen());
		Expect(TEXT("nog niet door de poort"), 2);
		S.Facts.Add(TEXT("HQ01.PoortDoor"), 1);                 // poortzone op de kaart
		Expect(TEXT("door de poort"), 3);

		TestTrue(FString::Printf(TEXT("%s: touwslager geeft touw"), Way), S.Say(TEXT("Touwslager_Markt")).Contains(TEXT("hennep")));
		Expect(TEXT("touw"), 4);
		TestTrue(FString::Printf(TEXT("%s: Berend: stap in"), Way), S.Say(TEXT("Berend_Veer")).Contains(TEXT("schuit")));
		S.Facts.Add(TEXT("HQ01.Overgestoken"), 1);              // schuit, eind van de vaart
		Expect(TEXT("overgestoken"), 5);
		S.Facts.Add(TEXT("HQ01.TouwVastgehouden"), 1);          // golf
		Expect(TEXT("touw vastgehouden"), 6);
		S.Facts.Add(TEXT("Verhaal.HQ"), 1);                     // slaapplek
		Expect(TEXT("klaar"), Quest->Steps.Num() + 1);
	}
	return true;
}

#endif
