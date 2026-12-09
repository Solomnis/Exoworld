#pragma once

#include "CoreMinimal.h"

/**
 * Dialoog-v0 (2026-11-16, roadmap "Dijkpoort vervolg (c)"): gespreksregels en leesteksten uit
 * `Config/EWGesprekken.json`. Klein en data-gedreven; het echte dialoogsysteem (fase 6) vervangt of breidt dit uit.
 *
 * Opbouw van het bestand:
 * {
 *   "profiles": {
 *     "Poortwachter_Dijkpoort": {
 *       "name": "Poortwachter",            getoonde naam (ondertitel en prompt)
 *       "action": "Praten",                prompttekst
 *       "greet_radius_m": 6,               0 = nooit uit zichzelf groeten
 *       "greet_cooldown_s": 120,
 *       "greet_activity": "Wacht",         optioneel: alleen groeten bij deze dagritme-activiteit
 *       "greet": [ regel, ... ],
 *       "talk":  [ regel, ... ]
 *     }
 *   },
 *   "readables": {
 *     "Plakkaat_Dijkpoort": { "name": "Plakkaat", "title": "...", "body": [ "alinea", "alinea" ] }
 *   }
 * }
 * Een regel: { "text": "...", "if_fact": "Naam", "if_value": 1, "set_fact": "Naam", "set_value": 1 }
 * - if_fact/if_value: voorwaarde op een wereldfeit (UEWSaveSubsystem); if_value 0 = "niet gezet". Zonder if_value: 1.
 * - if_fact2/if_value2: tweede voorwaarde, beide moeten kloppen (bijv. tol 0 en HQ01 bezig).
 * - set_fact/set_value: na het zeggen het feit zetten (standaard 1).
 * - give_item/give_count: de luisteraar krijgt een voorwerp (DA_Item_<give_item>), bijv. het touw van de touwslager.
 * Keuze: de eerste regel (in volgorde) waarvan de voorwaarde klopt. Is dat een regel zonder voorwaarde, dan gaan
 * alle regels zonder voorwaarde om de beurt.
 *
 * Leesteksten: AEWReadable met TextKey haalt "title"/"body" (string of lijst alinea's) en "name" (prompt) hieruit.
 * Voorbeeld voor het plakkaat: zie de sleutel "Plakkaat_Dijkpoort" in het JSON-bestand (vrije navertelling ⚠️).
 *
 * Console: ew.ReloadGesprekken (bestand opnieuw inlezen; geldt voor NPC's/teksten die daarna beginnen of praten).
 */
struct FEWTalkLine
{
	FText Text;
	/** NAME_None = geen voorwaarde. */
	FName IfFact;
	int32 IfValue = 1;
	/** Tweede voorwaarde (2026-12-08, HQ01): beide moeten kloppen. NAME_None = geen. */
	FName IfFact2;
	int32 IfValue2 = 1;
	FName SetFact;
	int32 SetValue = 1;
	/** Kost stuivers (2026-11-27, tol): de luisteraar betaalt uit zijn beurs; heeft hij te weinig, dan volgt "no_money" en
	 *  wordt het feit niet gezet. */
	int32 Cost = 0;
	FText NoMoney;
	/** Geeft de luisteraar een voorwerp (2026-12-09, HQ01 touw): naam na "DA_Item_" in /Game/Exoworld/Shared/Data/Items. */
	FName GiveItem;
	int32 GiveCount = 1;

	bool HasCondition() const { return !IfFact.IsNone() || !IfFact2.IsNone(); }
};

struct FEWTalkProfile
{
	FText Name;
	FText Action;
	/** cm; 0 = niet groeten. */
	float GreetRadius = 0.f;
	float GreetCooldown = 120.f;
	FName GreetActivity;
	TArray<FEWTalkLine> Greet;
	TArray<FEWTalkLine> Talk;
};

struct FEWReadableText
{
	FText Name;
	FText Title;
	FText Body;
};

class EXOWORLDGAMEPLAY_API FEWConversationData
{
public:
	/** Leest het bestand bij het eerste gebruik; ontbreekt het, dan is alles leeg (geen crash). */
	static const FEWConversationData& Get();
	static void Reload();
	static FString GetFilePath();

	const FEWTalkProfile* FindProfile(FName Key) const { return Profiles.Find(Key); }
	const FEWReadableText* FindReadable(FName Key) const { return Readables.Find(Key); }

	/**
	 * Kiest een regel volgens de regels hierboven (wereldfeiten via WorldContext). RotateCounter telt de beurten van
	 * de regels zonder voorwaarde. INDEX_NONE als er niets past.
	 */
	static int32 PickLine(const TArray<FEWTalkLine>& Lines, const UObject* WorldContext, int32& RotateCounter);
	/** Zelfde keuze met feiten uit een functie (automatische tests zonder spelwereld, order 002 T8). */
	static int32 PickLine(const TArray<FEWTalkLine>& Lines, TFunctionRef<int32(FName)> GetFact, int32& RotateCounter);

	/** Zet het set_fact van een regel (als die er is). */
	static void ApplyLineFact(const FEWTalkLine& Line, const UObject* WorldContext);

private:
	void Load();

	TMap<FName, FEWTalkProfile> Profiles;
	TMap<FName, FEWReadableText> Readables;
};
