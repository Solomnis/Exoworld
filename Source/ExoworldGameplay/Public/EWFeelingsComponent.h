#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "EWFeelingsComponent.generated.h"

class UEWDailyRoutineComponent;

/** De needs (behoeftes) uit het ontwerp van de gebruiker (GEVOELENS_NPC.md §0). */
UENUM(BlueprintType)
enum class EEWNeed : uint8
{
	Fullness,
	NeedEnergy,
	Wonder,
	Joy,
	NeedCalm,
	None
};

/**
 * Wat een activiteit uit het dagritme (FEWRoutineStop::Activity) met de factoren doet. Alle getallen per speluur, behalve
 * de *OnStart-waarden (eenmalig bij het begin) en BaseReward (dopamine-basis, GEVOELENS_NPC.md §3.4).
 */
USTRUCT(BlueprintType)
struct FEWFeelingActivity
{
	GENERATED_BODY()

	/** Naam zoals in het dagritme (Slapen, Eten, Werken, Markt, Kerk ...). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Gevoelens")
	FName Activity;

	/** De need die deze activiteit vooral vult (sleutel in het dopaminegeheugen). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Gevoelens")
	EEWNeed Need = EEWNeed::None;

	/** Dopamine-basis bij het begin (maaltijd 0,3, gesprek 0,3, iets nieuws 0,3); voor werk telt WorkReward bij het einde. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Gevoelens")
	float BaseReward = 0.f;

	/** Dopamine-basis als het werkstuk af is (de activiteit duurde minstens MinHoursForWork). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Gevoelens")
	float WorkReward = 0.f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Gevoelens")
	float HungerOnStart = 0.f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Gevoelens")
	float CalmOnStart = 0.f;

	/** Plicht of geloof vervuld (kerk): CalmOnStart en Calm schalen met het Über-Ich-gewicht (x 2 * UberIch). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Gevoelens")
	bool bDuty = false;

	/** Per speluur bij de factor opgeteld; 0 = gewoon verval van die factor. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Gevoelens")
	float Rest = 0.f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Gevoelens")
	float Company = 0.f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Gevoelens")
	float Make = 0.f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Gevoelens")
	float NewThings = 0.f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Gevoelens")
	float Calm = 0.f;

	/** Binnen (dak boven het hoofd, vuur): warmte stijgt in plaats van te dalen. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Gevoelens")
	bool bIndoors = false;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Gevoelens")
	bool bSleep = false;

	/** Vrije tijd: het dagritme mag hier iets anders kiezen (stap 3). Werk, kerkdienst, wacht en slapen niet. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Gevoelens")
	bool bFree = false;

	/** Zwaar werk: rest zakt sneller (smeden, zagen, scheppen). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Gevoelens")
	bool bHeavy = false;
};

/** Eén sleutel in het dopaminegeheugen: need + handeling + plek + gezelschap (GEVOELENS_NPC.md §3.4). */
USTRUCT()
struct FEWDopamineMemory
{
	GENERATED_BODY()

	UPROPERTY()
	FName Key;

	/** Aantal recente herhalingen (halveert elke RecoveryHalfLifeHours). */
	UPROPERTY()
	float H = 0.f;

	/** Speluur (DayOfYear*24 + uur) van de laatste keer. */
	UPROPERTY()
	double LastHour = 0.0;
};

/** Bewaarde toestand van de gevoelens (gaat mee in FEWSavedNPC). */
USTRUCT()
struct FEWFeelingsState
{
	GENERATED_BODY()

	/** Factoren 0-1 (1 = verzadigd): hunger, rest, calm, company, something new, urge to make, warmte, veiligheid, aanzien. */
	UPROPERTY() float Hunger = 0.7f;
	UPROPERTY() float Rest = 0.8f;
	UPROPERTY() float FactorCalm = 0.7f;
	UPROPERTY() float Company = 0.5f;
	UPROPERTY() float NewThings = 0.5f;
	UPROPERTY() float Make = 0.5f;
	UPROPERTY() float Warmth = 0.7f;
	UPROPERTY() float Safety = 1.f;
	UPROPERTY() float Esteem = 0.5f;

	/** Joy-voorraad (gevuld door dopamine, zakt naar de basis). */
	UPROPERTY() float JoyStock = 0.4f;
	/** Recente dopamine (korte energy-piek). */
	UPROPERTY() float RecentDopamine = 0.f;

	/** De twee assen: mood grumpy (0) - chuffed (1), energy flat (0) - buzzing (1). */
	UPROPERTY() float Mood = 0.5f;
	UPROPERTY() float AxisEnergy = 0.5f;

	/** Speluur van de laatste maaltijd (eetstop, thuis of tussendoor). */
	UPROPERTY() double LastMealHour = 0.0;

	/** Huisvoorraad brood (stuks) en geld (stuivers), roadmap "Behoeftes met echte voorwerpen" stap 1 (2026-11-26):
	 *  kopen aan de kraam (Kopen), eten (Eten) neemt een brood of kost een stuiver, werk levert loon op. */
	UPROPERTY() int32 Bread = 2;
	UPROPERTY() int32 Coins = 6;

	/** Speluur van de laatste bijwerking; 0 = nog nooit. */
	UPROPERTY() double LastHour = 0.0;

	UPROPERTY() TArray<FEWDopamineMemory> Memory;
};

/**
 * Gevoelens van een NPC (roadmap fase 3 "Gevoelens voor NPC's", stap 2; ontwerp docs/research/GEVOELENS_NPC.md §3.1-3.4,
 * met de extra's warmte, veiligheid en aanzien uit §4, DECISIONS 2026-11-24).
 *
 * - Factoren (0-1) lopen leeg of vullen per speluur, volgens de activiteit van het dagritme (UEWDailyRoutineComponent).
 * - Needs volgen uit de factoren; mood en energy volgen traag uit de needs (§3.2).
 * - Dopamine: elke nieuwe activiteit geeft een beloning BaseReward * m. m zakt geleidelijk van 1 naar 1/7 bij herhaling
 *   van dezelfde sleutel (need|activiteit|plek|gezelschap) en herstelt (halveert per 72 u); een sleutel die 7 dagen niet
 *   gedaan is geeft één keer 2x (alleen als de NPC rustig genoeg is). De need zelf wordt altijd gevuld; dopamine gaat naar
 *   de joy-voorraad, de korte energy-piek en (stap 3) de voorkeur bij de keuze (GetExpectedDopamine).
 * - Bijwerken in stapjes speltijd (UpdateStepHours), niet per frame; tikt ~1x per seconde.
 * - Opslaan: via het populatiesubsystem (FEWSavedNPC::Feelings), net als de plek van de NPC.
 * Console: ew.NPCFeel [naamdeel].
 */
UCLASS(ClassGroup = Exoworld, meta = (BlueprintSpawnableComponent))
class EXOWORLDGAMEPLAY_API UEWFeelingsComponent : public UActorComponent
{
	GENERATED_BODY()

public:
	UEWFeelingsComponent();

	// ---- persoonlijkheid ----

	/** Basisstemming -1 (somber) tot +1 (opgewekt); schuift mood met 0,1 * dit. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Gevoelens|Persoonlijkheid", meta = (ClampMin = -1, ClampMax = 1))
	float MoodBase = 0.f;

	/** Über-Ich-gewicht 0-1 (plicht, geloof, eer): voor de keuze in stap 3; kerkgang geeft rust in verhouding hiermee. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Gevoelens|Persoonlijkheid", meta = (ClampMin = 0, ClampMax = 1))
	float UberIch = 0.5f;

	/** Rustniveau waar FactorCalm vanzelf naartoe herstelt. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Gevoelens|Persoonlijkheid", meta = (ClampMin = 0, ClampMax = 1))
	float CalmBase = 0.7f;

	/** Begintoestand iets verschillend per NPC (op naam, herhaalbaar). */
	UPROPERTY(EditAnywhere, Category = "Gevoelens|Persoonlijkheid")
	bool bRandomizeStart = true;

	// ---- getallen (GEVOELENS_NPC.md; startwaarden om te tunen) ----

	/** Activiteiten uit het dagritme; onbekende activiteiten tellen als "wakker, niets bijzonders". */
	UPROPERTY(EditAnywhere, Category = "Gevoelens|Getallen")
	TArray<FEWFeelingActivity> Activities;

	/** Voor activiteiten die niet in de lijst staan (en niet "onderweg"): licht werk. */
	UPROPERTY(EditAnywhere, Category = "Gevoelens|Getallen")
	FEWFeelingActivity DefaultActivity;

	UPROPERTY(EditAnywhere, Category = "Gevoelens|Getallen") float HungerDecayAwake = 0.06f;
	UPROPERTY(EditAnywhere, Category = "Gevoelens|Getallen") float HungerDecayAsleep = 0.03f;
	UPROPERTY(EditAnywhere, Category = "Gevoelens|Getallen") float RestDecayAwake = 0.05f;
	UPROPERTY(EditAnywhere, Category = "Gevoelens|Getallen") float RestDecayHeavy = 0.08f;
	UPROPERTY(EditAnywhere, Category = "Gevoelens|Getallen") float CompanyDecay = 0.03f;
	/** Een saaie week: van 0,8 naar ~0,4 (GEVOELENS_NPC.md §3.1; daar stond per uur, bedoeld is ~0,02 per dag). */
	UPROPERTY(EditAnywhere, Category = "Gevoelens|Getallen") float NewDecay = 0.0025f;
	UPROPERTY(EditAnywhere, Category = "Gevoelens|Getallen") float MakeDecay = 0.04f;
	UPROPERTY(EditAnywhere, Category = "Gevoelens|Getallen") float CalmRecovery = 0.05f;
	/** Routine (bezig met de geplande activiteit) geeft wat rust. */
	UPROPERTY(EditAnywhere, Category = "Gevoelens|Getallen") float RoutineCalm = 0.03f;
	UPROPERTY(EditAnywhere, Category = "Gevoelens|Getallen") float WarmthOutdoorDecay = 0.04f;
	UPROPERTY(EditAnywhere, Category = "Gevoelens|Getallen") float WarmthRainDecay = 0.1f;
	UPROPERTY(EditAnywhere, Category = "Gevoelens|Getallen") float WarmthIndoorGain = 0.2f;
	UPROPERTY(EditAnywhere, Category = "Gevoelens|Getallen") float SafetyRecovery = 0.1f;
	/** Aanzien zakt heel traag (per speluur; ~0,01 per dag). */
	UPROPERTY(EditAnywhere, Category = "Gevoelens|Getallen") float EsteemDecay = 0.0004f;
	UPROPERTY(EditAnywhere, Category = "Gevoelens|Getallen") float EsteemPerWork = 0.02f;

	/** Joy-voorraad zakt zoveel per speluur (deel van het verschil) naar JoyBase. */
	UPROPERTY(EditAnywhere, Category = "Gevoelens|Getallen") float JoyStockDecay = 0.1f;
	UPROPERTY(EditAnywhere, Category = "Gevoelens|Getallen") float JoyBase = 0.3f;

	/** Per speluur: zo'n deel van het verschil naar de doelwaarde. */
	UPROPERTY(EditAnywhere, Category = "Gevoelens|Getallen") float MoodRate = 0.35f;
	UPROPERTY(EditAnywhere, Category = "Gevoelens|Getallen") float EnergyRate = 0.5f;

	/** Dopamine: minimale factor bij veel herhaling (1/7) en maximale bij iets origineels (2). */
	UPROPERTY(EditAnywhere, Category = "Gevoelens|Dopamine") float RepeatMinFactor = 1.f / 7.f;
	UPROPERTY(EditAnywhere, Category = "Gevoelens|Dopamine") float OriginalFactor = 2.f;
	/** Hoe snel herhaling doorwerkt: s = 1 - e^(-h / RepeatScale). */
	UPROPERTY(EditAnywhere, Category = "Gevoelens|Dopamine") float RepeatScale = 5.f;
	UPROPERTY(EditAnywhere, Category = "Gevoelens|Dopamine") float RecoveryHalfLifeHours = 72.f;
	/** Zo lang niet gedaan = origineel. */
	UPROPERTY(EditAnywhere, Category = "Gevoelens|Dopamine") float OriginalAfterHours = 168.f;
	/** Halfwaardetijd van de korte energy-piek. */
	UPROPERTY(EditAnywhere, Category = "Gevoelens|Dopamine") float RecentDopamineHalfLife = 2.f;
	/** Werk telt als af (WorkReward) als de activiteit minstens zo lang duurde. */
	UPROPERTY(EditAnywhere, Category = "Gevoelens|Dopamine") float MinHoursForWork = 1.f;
	/** Plek in het geheugen: wereldraster van zoveel cm (zelfde smidse = zelfde vak). */
	UPROPERTY(EditAnywhere, Category = "Gevoelens|Dopamine") float ZoneCellSize = 4000.f;
	/** Gezelschap: andere personen binnen deze afstand bij het begin van een activiteit. */
	UPROPERTY(EditAnywhere, Category = "Gevoelens|Dopamine") float CompanyRadius = 600.f;

	/**
	 * Tussendoor eten (sim 2026-11-25: marktvrouw en koster hebben geen eetstop en bleven dagen op fullness 0). Binnen een
	 * eetvak (ontbijt 6-9, middag 11,5-13,5, avond 17-20, ook als hij dan al "slaapt": eerst thuis eten), wakker en bezig (niet onderweg), honger onder ImplicitMealBelow
	 * en minstens 3 uur na de vorige maaltijd: brood uit de buidel. Stap 3 (utility-keuze) kan dit later vervangen.
	 */
	UPROPERTY(EditAnywhere, Category = "Gevoelens|Getallen") bool bImplicitMeals = true;
	UPROPERTY(EditAnywhere, Category = "Gevoelens|Getallen") int32 CoinsPerWork = 2;
	UPROPERTY(EditAnywhere, Category = "Gevoelens|Getallen") int32 BreadStockMax = 4;
	bool bSimulating = false;
	/** Praatjes tussen NPC's: binnen ChatRadius, elke ~ChatCheckSeconds (echte tijd) een kans, meer als hij eenzaam is. */
	UPROPERTY(EditAnywhere, Category = "Gevoelens|Praatje") float ChatRadius = 450.f;   // 300: bijna nooit iemand dichtbij (test 2026-11-26)
	UPROPERTY(EditAnywhere, Category = "Gevoelens|Praatje") float ChatCheckSeconds = 25.f;
	UPROPERTY(EditAnywhere, Category = "Gevoelens|Praatje") float ChatChance = 0.5f;
	UPROPERTY(EditAnywhere, Category = "Gevoelens|Praatje") float ChatCompany = 0.15f;
	/** Buiten binnen WarmthSourceRadius van een actor met tag EW_Warmte (vuurkorf, voetstoof): warmt op (2026-11-26). */
	bool bNearWarmth = false;
	UPROPERTY(EditAnywhere, Category = "Gevoelens|Getallen") float WarmthSourceRadius = 250.f;
	UPROPERTY(EditAnywhere, Category = "Gevoelens|Getallen") float WarmthFireGain = 0.2f;
	/** Laatste speluur per soort gedachte (kou/eenzaam/verveeld): hoogstens één keer per speldag. */
	TMap<FString, double> LastThoughtHour;
	/** Bakt zelf brood (boer, bakker; Config/EWGevoelensZinnen.json "bakt_zelf"): voorraad vult thuis aan, koopt niet. */
	bool bBakesOwnBread = false;
	UPROPERTY(EditAnywhere, Category = "Gevoelens|Getallen") float ImplicitMealGain = 0.45f;
	UPROPERTY(EditAnywhere, Category = "Gevoelens|Getallen") float ImplicitMealBelow = 0.5f;

	/** Zo vaak (speluren) bijwerken. */
	UPROPERTY(EditAnywhere, Category = "Gevoelens|Getallen", meta = (ClampMin = 0.01)) float UpdateStepHours = 0.25f;
	/** Na een lange afwezigheid (uitgeladen) hooguit zoveel speluren inhalen. */
	UPROPERTY(EditAnywhere, Category = "Gevoelens|Getallen") float MaxCatchUpHours = 48.f;

	// ---- zichtbaar (stap 4) ----

	/** Naam boven zijn zinnetjes (ondertitels); leeg = geen naam. Gezet door setup_npcs.py. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Gevoelens|Zichtbaar")
	FText SpeakerName;

	/** Zegt soms een zinnetje als de speler binnen deze afstand langsloopt (cm). */
	UPROPERTY(EditAnywhere, Category = "Gevoelens|Zichtbaar", meta = (ClampMin = 0, Units = "cm"))
	float BarkRadius = 350.f;

	/** Zoveel echte seconden tussen twee zinnetjes van deze NPC. */
	UPROPERTY(EditAnywhere, Category = "Gevoelens|Zichtbaar", meta = (ClampMin = 0, Units = "s"))
	float BarkCooldown = 120.f;

	/** Kans dat hij iets zegt als de speler langskomt (per keer dat de speler binnen BarkRadius komt). */
	UPROPERTY(EditAnywhere, Category = "Gevoelens|Zichtbaar", meta = (ClampMin = 0, ClampMax = 1))
	float BarkChance = 0.5f;

	/**
	 * Wandeltempo naar het gevoel: energy 0 -> x0,92, 0,5 -> x1, 1 -> x1,08, plus +-0,02 voor de stemming. Niet meer: onder
	 * ~120 cm/s gaan de passen trippelen (ew.NPCWalkScale). Uit met ew.NPCFeelWalk 0.
	 */
	float GetWalkSpeedScale() const;

	/** Zin bij het gevoel van nu (nood of kwadrant) uit Config/EWGevoelensZinnen.json; leeg als er geen is. */
	FString PickLine() const;
	/** Laatst gezegde zin (niet twee keer achter elkaar dezelfde). */
	mutable FString LastLine;
	/** Sleutel van de nood of het kwadrant (honger, moe, ..., blij_wakker, ..., gewoon). */
	FString GetLineKey() const;

	// ---- uitlezen ----

	UFUNCTION(BlueprintPure, Category = "Gevoelens") float GetMood() const { return State.Mood; }
	UFUNCTION(BlueprintPure, Category = "Gevoelens") float GetAxisEnergy() const { return State.AxisEnergy; }
	UFUNCTION(BlueprintPure, Category = "Gevoelens") float GetNeed(EEWNeed Need) const;
	UFUNCTION(BlueprintPure, Category = "Gevoelens") FName GetCurrentActivity() const { return CurrentActivity; }

	/** Label voor zinnetjes/animatie: grumpy, knorrig, gewoon, tevreden, chuffed. */
	static const TCHAR* MoodLabel(float Mood);
	/** flat, moe, gewoon, wakker, buzzing. */
	static const TCHAR* EnergyLabel(float Energy);

	/** Dopamine-vermenigvuldiger voor een sleutel op dit moment (zonder iets te veranderen); Calm voor de Berlyne-rem. */
	float GetRepeatFactor(FName Key, double NowHour, float Calm) const;
	/** Verwachte dopamine van een activiteit hier (voor de keuze in stap 3). */
	float GetExpectedDopamine(FName Activity, FName Zone, FName CompanyKind) const;

	/**
	 * Utility-score van een activiteit voor de keuze (GEVOELENS_NPC.md §3.3), zonder haalbaarheid:
	 * Es = som(druk_need^2 x winst_need over ~2 speluur) + 0,5 x verwachte dopamine; Über-Ich = gewoonte (gepland),
	 * plicht/geloof, ongepast (herberg voor wie streng is), zondag geen markt. Weekday 0 = zondag.
	 */
	float ScoreActivity(FName Activity, FName Zone, FName CompanyKind, bool bScheduled, int32 Weekday) const;

	/** Een plek die hij al kent in het geheugen zetten (h, zoveel speluren geleden), voor alleen en met anderen. Bestaande sleutels blijven. */
	void SeedPlaceMemory(FName Activity, const FVector& Location, float H, double HoursAgo);

	/** Schrik (magie gezien, gevaar): veiligheid en calm ineens omlaag (0-1). */
	UFUNCTION(BlueprintCallable, Category = "Gevoelens")
	void ApplyFright(float Amount);

	const FEWFeelingsState& GetState() const { return State; }
	void SetState(const FEWFeelingsState& InState) { State = InState; bRestored = true; }

	// ---- simulatie (ook voor tests, zonder wereld) ----

	/** Begin van een (andere) activiteit; beëindigt de vorige (WorkReward als die lang genoeg duurde). */
	void BeginActivity(FName Activity, FName Zone, FName CompanyKind, double NowHour);
	/** Speltijd laten verstrijken (in stapjes van hooguit 1 uur). Light 0-1, Wet 0-1 (regen). */
	void Advance(double Hours, float Light, float Wet);

	/**
	 * Rekent de gevoelens Hours speluren door met het eigen dagritme, zonder te lopen (aankomst meteen, gezelschap "anderen"
	 * bij sociale activiteiten), vanaf StartHour (speluur, DayOfYear*24 + uur). Logt elke LogEveryHours een regel.
	 * bKeep = false: daarna de echte toestand terug (alleen kijken). Voor het tunen (ew.NPCFeelSim).
	 */
	void SimulateRoutine(double StartHour, double Hours, double LogEveryHours, bool bKeep, const FString& Label, bool bSimChoose = true);

	/** Heeft hij iets te eten (brood in huis of geld voor een maaltijd)? Het dagritme toont alleen dan brood in de hand. */
	bool HasFood() const { return State.Bread > 0 || State.Coins > 0; }
	int32 GetBread() const { return State.Bread; }
	int32 GetCoins() const { return State.Coins; }
	/** Omzet (2026-11-30): de speler betaalt deze verkoper; gaat via de staat mee in de savegame. */
	void ReceiveCoins(int32 Amount) { State.Coins += FMath::Max(0, Amount); }
	float GetWarmth() const { return State.Warmth; }

	/** Gedachtenlogboek (roadmap "Gedachtenlogboek van NPC's", stap 1): een behoefte die hij niet kan vervullen omdat iets
	 *  ontbreekt. Per soort geteld in Saved/EWGedachten.json; console ew.NPCThoughts. Niet tijdens een simulatie. */
	void AddThought(const FString& Need, const FString& Missing);

	static FName MakeMemoryKey(EEWNeed Need, FName Activity, FName Zone, FName CompanyKind);
	const FEWFeelingActivity* FindActivity(FName Activity) const;

	virtual void BeginPlay() override;
	virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;

	/** De dopamine van de laatst begonnen activiteit (voor ew.NPCFeel en tests). */
	float LastDopamine = 0.f;
	float LastFactor = 1.f;

private:
	void Step(float Dt, float Light, float Wet);
	/** Speler dichtbij: soms een zinnetje (stap 4). */
	void MaybeBark();
	/** Praatje met een andere NPC die vlakbij ook op zijn plek iets doet (2026-11-26, gedachtenlogboek "eenzaam"). */
	void MaybeChat();
	/** Antwoord in een praatje naar de eigen stemming (zinnenbank antwoord_*). */
	FString PickReply() const;
	/** Groeten in het voorbijgaan: twee lopende NPC's dicht langs elkaar (2026-11-26). */
	void MaybeGreetPassing();
	/** Kramer helpt een koper voor de kraam (2026-11-26, roadmap "Kramers reageren op een koper"). */
	void MaybeServe();
	double NextServeCheck = 0.0;
	TWeakObjectPtr<AActor> LastCustomer;
	double LastServeTime = -1000.0;
	double NextGreetTime = 0.0;
	double NextChatTime = 0.0;
	double ChatBusyUntil = 0.0;
	double NextBarkTime = 0.0;
	bool bPlayerNear = false;
	/** Tussendoor eten als het tijd is (zie bImplicitMeals). HourOfDay 0-24. */
	void MaybeImplicitMeal(float HourOfDay, double NowHour);
	/** Dopamine-beloning voor een sleutel; past het geheugen aan. Geeft D terug. */
	float Reward(EEWNeed Need, FName Activity, float Base, double NowHour);
	void PruneMemory(double NowHour);
	FName ComputeZone() const;
	FName ComputeCompany() const;
	void RandomizeStart();
	/** Nieuwe NPC (geen save): zijn eigen dagritme kent hij al jaren, dus niet alles "origineel" op dag 1. */
	void SeedRoutineMemory(double NowHour);
	double GetNowHour() const;

	UPROPERTY(Transient)
	FEWFeelingsState State;

	FName CurrentActivity = NAME_None;
	FName CurrentZone = NAME_None;
	FName CurrentCompany = NAME_None;
	double ActivityStartHour = 0.0;
	bool bRestored = false;
	bool bStarted = false;
	float StartWait = 0.f;

	TWeakObjectPtr<UEWDailyRoutineComponent> Routine;
};
