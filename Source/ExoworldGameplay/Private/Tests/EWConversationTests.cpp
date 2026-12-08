#include "Misc/AutomationTest.h"

#if WITH_DEV_AUTOMATION_TESTS

#include "EWConversationData.h"

// Twee voorwaarden (2026-12-08, HQ01): een regel past alleen als beide kloppen. Zonder spelwereld zijn alle feiten 0.
IMPLEMENT_SIMPLE_AUTOMATION_TEST(FEWConversationTwoConditionsTest, "Exoworld.Conversation.TwoConditions",
	EAutomationTestFlags::EditorContext | EAutomationTestFlags::ProductFilter)
bool FEWConversationTwoConditionsTest::RunTest(const FString& Parameters)
{
	auto MakeLine = [](FName F1, int32 V1, FName F2, int32 V2)
	{
		FEWTalkLine L;
		L.Text = FText::FromString(TEXT("x"));
		L.IfFact = F1; L.IfValue = V1; L.IfFact2 = F2; L.IfValue2 = V2;
		return L;
	};
	int32 Rotate = 0;
	TArray<FEWTalkLine> Lines;
	Lines.Add(MakeLine(TEXT("A"), 0, TEXT("B"), 1));   // tweede klopt niet (B = 0)
	Lines.Add(MakeLine(TEXT("A"), 0, TEXT("B"), 0));   // beide kloppen
	TestEqual(TEXT("eerste regel overgeslagen, tweede gekozen"), FEWConversationData::PickLine(Lines, nullptr, Rotate), 1);
	TestTrue(TEXT("alleen tweede voorwaarde telt ook als voorwaarde"), MakeLine(NAME_None, 1, TEXT("B"), 0).HasCondition());

	TArray<FEWTalkLine> None;
	None.Add(MakeLine(TEXT("A"), 1, TEXT("B"), 0));
	TestEqual(TEXT("eerste voorwaarde faalt: geen regel"), FEWConversationData::PickLine(None, nullptr, Rotate), (int32)INDEX_NONE);
	return true;
}

#endif
