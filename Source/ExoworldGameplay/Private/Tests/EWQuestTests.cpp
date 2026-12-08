#include "Misc/AutomationTest.h"

#if WITH_DEV_AUTOMATION_TESTS

#include "EWQuestSubsystem.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"

namespace
{
	const TCHAR* TestJson = TEXT(R"({ "quests": [ { "id": "Q", "titel": "Test", "start_feit": "Q.Start",
		"stappen": [ { "id": "A", "doel": "doe A", "feit": "A" }, { "id": "B", "doel": "doe B", "feit": "B", "waarde": 2 } ] } ] })");
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FEWQuestStepsTest, "Exoworld.Quest.Steps",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)
bool FEWQuestStepsTest::RunTest(const FString& Parameters)
{
	TArray<FEWQuestDef> Quests;
	FString Error;
	TestTrue(TEXT("test-JSON leest"), UEWQuestSubsystem::ParseQuests(TestJson, Quests, Error));
	if (!TestEqual(TEXT("1 quest"), Quests.Num(), 1)) { return false; }
	const FEWQuestDef& Q = Quests[0];
	TestEqual(TEXT("2 stappen"), Q.Steps.Num(), 2);
	TestEqual(TEXT("waarde standaard 1"), Q.Steps[0].Value, 1);
	TestEqual(TEXT("waarde 2"), Q.Steps[1].Value, 2);

	TMap<FName, int32> Facts;
	auto Get = [&Facts](FName F) { const int32* V = Facts.Find(F); return V ? *V : 0; };
	TestEqual(TEXT("niet gestart"), UEWQuestSubsystem::EvaluateStep(Q, Get), 0);
	Facts.Add(TEXT("A"), 1);
	TestEqual(TEXT("feit A vóór de start telt niet"), UEWQuestSubsystem::EvaluateStep(Q, Get), 0);
	Facts.Add(TEXT("Q.Start"), 1);
	TestEqual(TEXT("A al klaar: stap 2"), UEWQuestSubsystem::EvaluateStep(Q, Get), 2);
	Facts.Add(TEXT("B"), 1);
	TestEqual(TEXT("B = 1 < 2: nog stap 2"), UEWQuestSubsystem::EvaluateStep(Q, Get), 2);
	Facts.Add(TEXT("B"), 2);
	TestEqual(TEXT("klaar = N+1"), UEWQuestSubsystem::EvaluateStep(Q, Get), 3);
	Facts.Add(TEXT("A"), 0);
	TestEqual(TEXT("volgorde: eerste niet-klare stap"), UEWQuestSubsystem::EvaluateStep(Q, Get), 1);
	TestEqual(TEXT("stapfeit"), UEWQuestSubsystem::StepFactName(TEXT("HQ01")), FName(TEXT("HQ01.Stap")));

	TArray<FEWQuestDef> Bad;
	TestFalse(TEXT("stap zonder feit geweigerd"), UEWQuestSubsystem::ParseQuests(
		TEXT(R"({"quests":[{"id":"X","stappen":[{"id":"A"}]}]})"), Bad, Error));
	TestFalse(TEXT("geen JSON geweigerd"), UEWQuestSubsystem::ParseQuests(TEXT("niets"), Bad, Error));
	return true;
}

// Het echte bestand moet altijd leesbaar zijn en HQ01 met 6 stappen bevatten (order 002).
IMPLEMENT_SIMPLE_AUTOMATION_TEST(FEWQuestConfigTest, "Exoworld.Quest.ConfigHQ01",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)
bool FEWQuestConfigTest::RunTest(const FString& Parameters)
{
	FString Json;
	if (!TestTrue(TEXT("Config/EWQuests.json bestaat"),
		FFileHelper::LoadFileToString(Json, *FPaths::Combine(FPaths::ProjectConfigDir(), TEXT("EWQuests.json")))))
	{
		return false;
	}
	TArray<FEWQuestDef> Quests;
	FString Error;
	TestTrue(FString::Printf(TEXT("leest zonder fout (%s)"), *Error), UEWQuestSubsystem::ParseQuests(Json, Quests, Error));
	const FEWQuestDef* HQ01 = Quests.FindByPredicate([](const FEWQuestDef& Q) { return Q.Id == FName(TEXT("HQ01")); });
	if (!TestNotNull(TEXT("HQ01 aanwezig"), HQ01)) { return false; }
	TestEqual(TEXT("HQ01 heeft 6 stappen (S1-S6)"), HQ01->Steps.Num(), 6);
	for (const FEWQuestStep& S : HQ01->Steps)
	{
		TestFalse(FString::Printf(TEXT("%s heeft een doelzin"), *S.Id.ToString()), S.Goal.IsEmpty());
	}
	return true;
}

#endif
