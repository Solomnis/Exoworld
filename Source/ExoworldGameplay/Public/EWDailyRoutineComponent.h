#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "EWDailyRoutineComponent.generated.h"

class AAIController;
class AEWSeat;
class UPathFollowingComponent;
struct FAIRequestID;
struct FEWSavedNPC;
struct FPathFollowingResult;

/** Eén stop in een dagritme: vanaf StartHour gaat de NPC naar Location en doet daar Activity. */
USTRUCT(BlueprintType)
struct FEWRoutineStop
{
	GENERATED_BODY()

	/** Uur van de dag (0-24) waarop deze stop begint; de stop loopt tot de volgende. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Routine")
	float StartHour = 8.f;

	/** Wereldplek van de stop. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Routine")
	FVector Location = FVector::ZeroVector;

	/** Wat de NPC daar doet (werken, markt, kerk, eten, slapen ...); later gekoppeld aan Smart Objects. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Routine")
	FName Activity = TEXT("Rondhangen");

	/** Hoe dichtbij is "aangekomen" (cm). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Routine")
	float AcceptRadius = 120.f;

	/**
	 * Op welke weekdagen deze stop geldt (bitmasker: bit 0 = zondag ... bit 6 = zaterdag); 0 = elke dag. Zo werkt de
	 * metselaar door de week op de werf en staat hij zondagmiddag bij de doelen (2026-11-20).
	 */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Routine")
	int32 Days = 0;

	bool RunsOn(int32 Weekday) const { return Days == 0 || Weekday < 0 || (Days & (1 << (Weekday % 7))) != 0; }

	/** Geen eigen tijdstip: een openbare plek (herberg, Markt, kerk) die de NPC in zijn vrije tijd kan kiezen (stap 3 gevoelens).
	 *  Wordt in het spel toegevoegd, niet opgeslagen. */
	bool bOptionOnly = false;

	/**
	 * Tussenpunten op weg naar deze stop (brug, poort), in loopvolgorde. De padzoeker ziet alleen de navmesh rond de NPC
	 * (30-100 m) en vindt een brug over de gracht dus niet vanzelf. Tussenpunten die verder van de stop liggen dan de
	 * NPC zelf worden overgeslagen (hij is er dan al voorbij, of hoeft de stad niet in of uit).
	 */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Routine")
	TArray<FVector> Via;

	/** Waar de route over de stratengraaf eindigt (bijv. buiten voor de kerkdeur); nul = Location. Het laatste stuk loopt hij
	 *  over de navmesh. 2026-12-01: de straat het dichtst bij een plek BINNEN kan aan de verkeerde kant van het gebouw liggen
	 *  (de visvrouw liep om de kerk heen). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Routine")
	FVector RouteGoal = FVector::ZeroVector;

	/** Zoekt bij aankomst een vrije zitplek (AEWSeat) binnen SeatSearchRadius van de stop en gaat daar zitten. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Routine")
	bool bUseSeat = false;

	/** Alleen een zitplek met deze actor-tag (bv. "Bed_009590": de eigen bedstee, setup_hattem_deco.py), ongeacht de
	 *  afstand. Leeg = de dichtstbijzijnde vrije zitplek binnen SeatSearchRadius, maar nooit een bed (tag "Bed_..."). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Routine")
	FName SeatTag = NAME_None;

	/** Bij aankomst hierheen kijken (werkstuk, aambeeld, kraam); nul = niet draaien. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Routine")
	FVector LookAt = FVector::ZeroVector;

	/** Animatie (lus in de DefaultSlot) zolang de NPC hier is; leeg = gewoon staan. Niet als hij zit. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Routine")
	TObjectPtr<class UAnimSequenceBase> Animation = nullptr;

	/** Extra animaties om af te wisselen met Animation (verfijnronde 4, 2026-11-24: kramers speelden de hele dag één lus).
	 *  Ongeveer elke AltSeconds een andere (willekeurig, nooit twee keer dezelfde achter elkaar). Leeg = alleen Animation. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Routine")
	TArray<TObjectPtr<class UAnimSequenceBase>> AltAnimations;

	/** Rekwisiet per AltAnimations-lus (zelfde index; 2026-11-27, smid: pook bij het vuur, tang bij afkoelen). Leeg/korter
	 *  = geen rekwisiet tijdens die lus; bij de hoofdlus (Animation) weer PropMesh. Lege lijst = PropMesh blijft altijd. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Routine|Rekwisiet")
	TArray<TObjectPtr<class UStaticMesh>> AltProps;

	/** Gemiddelde duur per animatie bij afwisselen (s); de echte duur is 60-140 % hiervan. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Routine", meta = (Units = "s"))
	float AltSeconds = 30.f;

	/** Animatie (lus) als de NPC hier op een bank zit (bijv. drinken aan tafel); leeg = de gewone zit-loop. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Routine")
	TObjectPtr<class UAnimSequenceBase> SeatedAnimation = nullptr;

	/** Zoveel cm verder naar voren dan de gewone zit-loop (het bekken van SeatedAnimation zit verder achter de voeten). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Routine", meta = (Units = "cm"))
	float SeatedForwardShift = 0.f;

	/** Zoveel cm hoger (mesh) tijdens SeatedAnimation: liggen in een bedstee (matras ~64 cm), 2026-11-26. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Routine", meta = (Units = "cm"))
	float SeatedUpShift = 0.f;

	/** Hand voor het rekwisiet als de NPC zit (zittende animaties gebruiken soms de andere hand); leeg = PropSocket. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Routine|Rekwisiet")
	FName SeatedPropSocket = NAME_None;

	/** Rekwisiet in de hand zolang de NPC hier bezig is (bezem, hamer, kroes); leeg = niets. Zie UEWHeldPropComponent. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Routine|Rekwisiet")
	TObjectPtr<class UStaticMesh> PropMesh = nullptr;

	/** Bot van de hand die het rekwisiet vasthoudt. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Routine|Rekwisiet")
	FName PropSocket = TEXT("hand_r");

	/** Tweede hand: de steel (+Z van het model) wijst van PropSocket naar dit bot. Leeg = vast aan PropSocket. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Routine|Rekwisiet")
	FName PropAimSocket = NAME_None;

	/** Bijstellen van de greep: verschuiving in de assen van het model (alleen de plek telt). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Routine|Rekwisiet")
	FTransform PropOffset = FTransform::Identity;
};

/**
 * Dagritme voor NPC's: kiest bij de tijd van de dag (UEWTimeWeatherSubsystem) de actieve stop en laat de
 * AI-controller er via de navmesh heen lopen (wandeltempo). Registreert de eigenaar als navigation invoker, zodat
 * de navmesh rond de NPC's wordt gebouwd. Later: StateTree + Smart Objects voor de activiteiten.
 *
 * Lopen (review 2026-11-06, NPC-4): de component reageert op het einde van elke beweging (OnRequestFinished van de
 * padvolging) in plaats van elke seconde de afstand te peilen. Een tussendoel gehaald -> meteen het volgende been
 * (geen stilstand); het (geprojecteerde) einddoel gehaald -> de activiteit. Mislukt of geblokkeerd -> na een korte pauze
 * opnieuw. "Aangekomen" is een vlag, geen afstand. De ticks van de NPC's zijn gespreid (0,8-1,2 s).
 *
 * Populatie (NPC-2): de plek en stop worden bij het uitladen van de WP-cel en bij opslaan bewaard (UEWPopulationSubsystem)
 * en bij het terugkomen of na ew.Load teruggezet. Console: ew.NPCInfo, ew.Population.
 *
 * Buiten het geladen gebied (2026-11-12): NPC's zijn altijd geladen, de grond ver van de speler niet. Zonder grond onder
 * zich "loopt" de NPC niet echt: hij hangt stil (geen zwaartekracht) en schuift in een rechte lijn met OffWorldSpeed naar
 * zijn stop. Komt er weer grond (de speler nadert), dan landt hij, stapt naar de dichtstbijzijnde navmesh en loopt echt.
 */
UCLASS(ClassGroup = Exoworld, meta = (BlueprintSpawnableComponent))
class EXOWORLDGAMEPLAY_API UEWDailyRoutineComponent : public UActorComponent
{
	GENERATED_BODY()

public:
	/** Speelt gebaar AS_KM_gebaar_<Name>_<Var> één keer, daarna weer de activiteit-lus. */
	bool PlayGesture(const FString& Name, int32 Var);
	/** Mag hij nu een gebaar maken (staand bezig, niet zittend, geen voorwerp in de hand, niet al bezig)? */
	bool CanGesture() const;
	/** Gebaar bij een praatje (2026-11-26): wie praat "praten", wie luistert "knik"; alleen als hij in beeld is. */
	void ChatGesture(bool bSpeaker, float Delay);
	UEWDailyRoutineComponent();

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Routine")
	TArray<FEWRoutineStop> Stops;

	/** Navmesh rond deze NPC (cm): binnen Generation wordt gebouwd, buiten Removal weggehaald. */
	UPROPERTY(EditAnywhere, Category = "Routine")
	float NavGenerationRadius = 3000.f;

	UPROPERTY(EditAnywhere, Category = "Routine")
	float NavRemovalRadius = 5000.f;

	/**
	 * Lange afstand (boer-NPC, 2026-11-07): loopt hij onderweg vast (drie benen zonder voortgang, bv. voor een muur of
	 * water waarvan de doorgang buiten de gewone navmesh ligt), dan wordt de navmesh rond hem tijdelijk zo groot, zodat
	 * de padzoeker de omweg (poort, brug) kan zien. Na twee benen met voortgang of bij aankomst weer de gewone straal.
	 * Kost eenmalig het bouwen van meer navmesh-tegels (achtergrondtaken); alleen bij vastlopen.
	 */
	UPROPERTY(EditAnywhere, Category = "Routine", meta = (ClampMin = 0))
	float NavWideRadius = 10000.f;

	/**
	 * Gemiddelde voortgang (cm per spelseconde, omwegen meegerekend) om na het terugkomen in te schatten of de NPC zijn
	 * stop intussen bereikt zou hebben; zo ja, dan staat hij er meteen.
	 */
	UPROPERTY(EditAnywhere, Category = "Routine", meta = (ClampMin = 0))
	float RestoreWalkSpeed = 120.f;

	/** Zo ver van de stop zoekt de NPC een vrije zitplek (stops met bUseSeat). */
	UPROPERTY(EditAnywhere, Category = "Routine", meta = (ClampMin = 0, Units = "cm"))
	float SeatSearchRadius = 1500.f;

	/** Snelheid (cm/s) waarmee de NPC buiten het geladen gebied (geen grond) in een rechte lijn naar zijn stop schuift. */
	UPROPERTY(EditAnywhere, Category = "Routine", meta = (ClampMin = 0))
	float OffWorldSpeed = 150.f;

	/** Buiten het geladen gebied (geen grond onder de NPC)? */
	UFUNCTION(BlueprintPure, Category = "Routine")
	bool IsOffWorld() const { return bOffWorld; }
	/** ew.Opstellen (bewijsfoto's, 2026-12-04): dagritme stil, beweging wakker, gewone loop-/staanimatie, rekwisiet weg. */
	void PrepareForLineup();

	UFUNCTION(BlueprintPure, Category = "Routine")
	int32 GetActiveStop() const { return ActiveStop; }

	UFUNCTION(BlueprintPure, Category = "Routine")
	FName GetActivity() const { return Stops.IsValidIndex(ActiveStop) ? Stops[ActiveStop].Activity : NAME_None; }

	/** Bij de actieve stop aangekomen (bezig met de activiteit)? */
	UFUNCTION(BlueprintPure, Category = "Routine")
	bool HasArrived() const { return bArrived; }
	bool IsDoingActivity() const { return bDoingActivity; }
	/** CharacterMovement stil of wakker volgens ew.NPCMoveSleep en de huidige toestand. */
	void RefreshMoveSleep();
	/** Mannequin in single-node-modus (alleen de werklus) of met zijn AnimBP, volgens ew.NPCAnimSingle en de toestand. */
	void RefreshAnimSingle();
	bool IsAnimSingle() const { return bAnimSingle; }

	/**
	 * Index van de stop die bij dit uur hoort (de laatste met StartHour <= Hour die vandaag geldt; voor de eerste: de
	 * laatste van gisteren). Weekday 0 = zondag; -1 = weekdagen negeren.
	 */
	int32 FindStopForHour(float Hour, int32 Weekday = -1) const;

	/**
	 * Keuze in de vrije tijd (roadmap fase 3 "Gevoelens", stap 3; GEVOELENS_NPC.md §3.3): is de geplande stop vrije tijd
	 * (FEWFeelingActivity::bFree), dan kiest de NPC met utility-scores uit zijn eigen vrije stops en openbare plekken van
	 * andere NPC's (herberg, Markt, kerk ...). Score = (Es + Über-Ich, UEWFeelingsComponent::ScoreActivity) x haalbaar
	 * (afstand, tijd tot de volgende stop, donker); de huidige keuze +15 %; gewogen uit de top 3; opnieuw kijken hooguit
	 * elke ChoiceIntervalHours en alleen als hij er is. Werk, kerkdienst, wacht en slapen blijven vast (plicht).
	 * bLog: alle opties met score loggen (ew.NPCWhy). Uit met ew.NPCChoose 0.
	 */
	int32 ChooseStop(int32 Scheduled, float Hour, int32 Weekday, bool bLog = false);

	/** Openingstijden van openbare plekken (Markt 7-16,5 niet op zondag, herberg 10-21,5); de rest altijd open. */
	static bool IsPlaceOpen(FName Activity, float Hour, int32 Weekday);

	/** Openbare plekken toevoegen als dat nog niet gebeurd is (ook voor ew.NPCFeelSim). */
	void EnsureOptions() { if (!bOptionsBuilt) { BuildOptions(); } }

	/** Zo vaak (speluren) kijkt hij in zijn vrije tijd opnieuw wat hij wil. */
	UPROPERTY(EditAnywhere, Category = "Routine|Keuze", meta = (ClampMin = 0.1))
	float ChoiceIntervalHours = 0.75f;

	/** Speluren lopen die nog redelijk zijn: haalbaar = 1 - looptijd / dit (minimaal 0,2). */
	UPROPERTY(EditAnywhere, Category = "Routine|Keuze", meta = (ClampMin = 0.1))
	float ChoiceMaxWalkHours = 1.5f;

	/** Huidige plek, stop en speltijd voor het populatiesubsystem (Key vult het subsystem zelf in). */
	void CaptureRecord(FEWSavedNPC& Out) const;

	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;
	virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;

private:
	void MoveToActiveStop();
	/** Navmesh-punt bij een stop (stops liggen vaak bij/in een gebouw): binnen 10 m horizontaal. */
	bool ProjectStop(int32 StopIndex, FVector& OutGoal) const;
	void Arrive();
	void ScheduleRetry(float Seconds);
	/** Tijdelijk grotere navmesh rond deze NPC (zie NavWideRadius), of terug naar de gewone straal. */
	void SetWideNav(bool bWide);
	/** Een been zonder voortgang (of mislukt): tellen, en na drie keer de navmesh tijdelijk vergroten. True = vergroot. */
	bool RegisterStall();
	float GetNavRadius() const { return bWideNav ? NavWideRadius : NavGenerationRadius; }

	void StartActivity();
	/** True als hij zat en nu opstaat (dan pas na een tel gaan lopen). */
	bool StopActivity();

	void BindMoveFinished(AAIController* AI);
	void UnbindMoveFinished();
	void OnMoveFinished(FAIRequestID RequestID, const FPathFollowingResult& Result);

	/** Plek uit het populatiesubsystem terugzetten (na uitladen/laden). True als er een record was. */
	bool RestoreFromPopulation(float Hour, int32 Day);
	void TeleportTo(const FVector& Location, const FRotator& Rotation);

	/** Zet de NPC recht naar beneden op de vloer (hooguit 30 cm); geen vloer gevonden = niets veranderen. */
	void SnapToFloor();

	/** Loopt hij nu naar een tussenpunt (Via) van de actieve stop? */
	bool OnVia() const { return Stops.IsValidIndex(ActiveStop) && Route.IsValidIndex(ViaIndex); }
	/** Waar hij nu heen loopt: het volgende tussenpunt of de stop zelf. */
	FVector GetTarget() const;
	float GetTargetRadius() const { return OnVia() ? 250.f : SeatGoal.IsValid() ? 60.f : Stops[ActiveStop].AcceptRadius; }
	/** Vrije bank bij de actieve stop, of null. */
	AEWSeat* FindSeat() const;
	bool IsSeated() const;

	/** De bank waar hij nu heen loopt (na aankomst bij de stop). */
	TWeakObjectPtr<AEWSeat> SeatGoal;
	/** Voor deze stop is al een zitplek gezocht (gevonden of niet). */
	bool bSeatTried = false;
	/** Nieuwe pogingen naar de zitplek na "niet bereikt" (navmesh rond de bestemming was nog niet gebouwd, 2026-11-25). */
	int32 SeatRetries = 0;
	/** Tussenpunten overslaan die geen voortgang naar de stop zijn. */
	void SkipUselessVia();
	/** Begin van een nieuwe stop: bij het eerste zinvolle tussenpunt beginnen. */
	void ResetVia();

	int32 ViaIndex = 0;
	/** Tussenpunten naar de huidige stop: de eigen Via van de stop, of (zonder Via, verder dan 60 m) een route over de
	 *  stratengraaf (UEWStreetGraphSubsystem, per NPC per dag anders), 2026-11-26. */
	TArray<FVector> Route;
	void BuildRoute();

	void EnterOffWorld();
	/** SearchAbove: 200 = de grond vlak onder hem (vloer, straat), 20000 = van hoog zoeken naar het landschap. */
	void LeaveOffWorld(float SearchAbove);
	void TickOffWorld(float DeltaTime, int32 Wanted, float Hour);
	/** Na het landen: staat hij niet op de navmesh (muur, water), dan naar het dichtstbijzijnde navmesh-punt. False = nog wachten. */
	bool SnapToNav();

	bool bOffWorld = false;
	bool bSnapToNav = false;
	int32 SnapTries = 0;
	/** Hoogte van de laatste keer dat er grond onder hem was (bij het ingaan van de zweefstand terug naar deze hoogte). */
	float LastGroundZ = 0.f;
	bool bHasGroundZ = false;

	int32 ActiveStop = INDEX_NONE;
	/** Openbare plekken van andere NPC's als extra (bOptionOnly) stops toevoegen; één keer. */
	void BuildOptions();
	bool bOptionsBuilt = false;
	/** De geplande stop waarvoor de laatste keuze gemaakt is, de gekozen stop, en wanneer (speluur) opnieuw kijken. */
	int32 ChoiceScheduled = INDEX_NONE;
	int32 ChoiceStop = INDEX_NONE;
	double NextChoiceHour = 0.0;
	/** > 0: zoveel seconden wachten en dan opnieuw MoveToActiveStop. */
	float RetryTimer = 0.f;
	bool bDoingActivity = false;
	/** CharacterMovement staat stil terwijl hij staand bezig is (ew.NPCMoveSleep, 2026-11-23). */
	bool bMoveAsleep = false;
	void SleepMovement(bool bSleep);
	/** Mannequin en lichaam niet laten tikken (zweefstand: onzichtbaar buiten het geladen gebied). */
	void SetAnimFrozen(bool bFrozen);
	/**
	 * Staand bezig met een werklus: de mannequin speelt alleen die lus (single node) in plaats van de hele GASP-AnimBP
	 * met de lus in de DefaultSlot (2026-11-23, ~2,5-3 ms op de Markt). Terug: AnimBP opnieuw, lus op dezelfde tijd en
	 * gewoon uitblenden. bStopping: de activiteit stopt (lus meteen laten uitblenden).
	 */
	void SetAnimSingle(bool bSingle, bool bStopping = false);
	bool bAnimSingle = false;
	/** De werklus van de lopende activiteit (staand) en wanneer die volledig is ingeblend. */
	UPROPERTY(Transient)
	TObjectPtr<UAnimSequenceBase> ActivitySeq;
	double ActivityStartTime = 0.0;
	/** Volgende wissel naar een andere animatie (AltAnimations); 0 = niet wisselen. */
	double NextAltSwitch = 0.0;
	void MaybeSwitchActivityAnim();
	/** Non-verbaal (2026-11-26): af en toe een gebaar naar de laagste behoefte (gapen, armen wrijven, hand op de buik,
	 *  zuchten); daarna weer de activiteit-lus. Kimodo-clips AS_KM_gebaar_*. */
	void MaybeGesture();
	/** Zondagsmis (2026-12-01, blok 1.4 c): kort knielen rond KneelHour als de NPC bij "Mis" is (niet de pastoor). */
	void MaybeKneel(float Hour, int32 Day);
	/** Knielen: neer, een paar keer de lus, weer op; daarna de gewone activiteit-lus. True als het begon. */
	bool PlayKneel(int32 Loops);
	int32 KneelDay = -1;
	FTimerHandle KneelTimer;
	/** 's Nachts buiten lopend een fakkel (roadmap "Fakkel in de hand" stap 6, 2026-11-26). */
	void UpdateTorch();
	double NextGesture = 0.0;
	bool bGesturing = false;
	FTimerHandle GestureTimer;
	bool bArrived = false;
	/** De lopende beweging gaat naar het (geprojecteerde) einddoel, niet naar een tussendoel. */
	bool bFinalLeg = false;
	/** Tijdens onze eigen MoveToLocation: meldingen (afgebroken vorige beweging, meteen-klaar) negeren. */
	bool bRequestingMove = false;
	/** Eerste beslissing genomen (pas nadat een geladen klok is teruggezet, SV-5). */
	bool bStarted = false;
	float StartWait = 0.f;
	int32 FailedAttempts = 0;
	/** Mislukte padverzoeken terwijl hij zelf niet op de navmesh staat (2026-11-26). */
	int32 OffNavFails = 0;
	/** Herhaald vastlopen op dezelfde plek (2026-11-26). */
	int32 StuckSameSpot = 0;
	FVector LastStuckSpot = FVector::ZeroVector;
	int32 PartialArrivals = 0;
	/** Benen op rij zonder voortgang naar de stop (lange afstand); kiest ook de richting van het volgende tussendoel. */
	int32 Stalls = 0;
	/** Benen met voortgang sinds de navmesh vergroot werd. */
	int32 GoodLegs = 0;
	bool bWideNav = false;
	/** Afstand (2D) tot de stop aan het begin van het lopende been. */
	float LegStartDist = 0.f;
	/** Waakhond: plek en tijd zonder beweging terwijl de padvolging "lopen" meldt (bv. wachten op een nieuw pad terwijl
	 *  de navmesh herbouwd wordt, of klem tegen iets zonder dat de blokkadedetectie afgaat). */
	FVector StuckCheckPos = FVector::ZeroVector;
	float StuckTime = 0.f;
	FVector CurrentGoal = FVector::ZeroVector;
	uint32 MoveRequestID = MAX_uint32;
	TWeakObjectPtr<UPathFollowingComponent> BoundPathFollowing;
	FDelegateHandle MoveFinishedHandle;
};
