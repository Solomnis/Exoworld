#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "EWTimeWeatherSubsystem.generated.h"

class ADirectionalLight;
class AExponentialHeightFog;
class ULevel;
class UWorld;
class APostProcessVolume;
class ASkyLight;
class AVolumetricCloud;
class UMaterialInstanceDynamic;
class UMaterialParameterCollection;
class UStaticMeshComponent;
class UNiagaraComponent;
class UNiagaraSystem;

/** Weertypes (1535: geen weerbericht, wel zichtbaar weer). */
UENUM(BlueprintType)
enum class EEWWeather : uint8
{
	Helder,
	Bewolkt,
	Mist,
	Regen,
	Storm,
};

/** Alle weerparameters die tussen twee weertypes geleidelijk overgaan. */
USTRUCT(BlueprintType)
struct EXOWORLDWORLD_API FEWWeatherState
{
	GENERATED_BODY()

	/** 0 = onbewolkt, 1 = gesloten wolkendek. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Weer") float CloudCoverage = 0.3f;
	/** Vermenigvuldiger op het zonlicht (dikke bewolking dempt het directe licht). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Weer") float SunScale = 1.0f;
	/** Basisdichtheid van de hoogtemist. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Weer") float FogDensity = 0.01f;
	/** Wind: snelheid en uitslag (DynamicWind) en richting waarheen de wind waait (X oost, Y zuid). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Weer") float WindSpeed = 10.0f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Weer") float WindAmplitude = 0.6f;
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Weer") FVector WindDirection = FVector(0.7, -0.7, 0.0);
	/** Regen 0..1 (later: deeltjes, natte oppervlakken, plassen). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Weer") float Rain = 0.0f;
	/** Belichtingscorrectie in EV (bewolkt is donkerder; de camera compenseert deels). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Weer") float ExposureOffset = 0.0f;

	static FEWWeatherState Lerp(const FEWWeatherState& A, const FEWWeatherState& B, float T);
	static FEWWeatherState Preset(EEWWeather Weather);
};

/**
 * Tijd van de dag en weer voor de spelwereld (Hattem, 52,5 graden noorderbreedte).
 * - De zon volgt de echte zonnestand voor de dag van het jaar en het uur (zonnetijd).
 * - 's Nachts een maanlicht (zwak, blauwig); de belichting volgt het licht, maar nachten blijven donker.
 * - Weer gaat geleidelijk over (wolken, mist, zonlicht, wind via DynamicWind, regen).
 * Zoekt in de wereld de zon (DirectionalLight met atmosfeerindex 0), SkyLight, hoogtemist, wolken en de
 * onbegrensde PostProcessVolume. Commando's: ew.Time, ew.TimeScale, ew.Day, ew.Weather, ew.TimeInfo.
 *
 * Klok en weergave zijn gescheiden (review 2026-11-06, TW-3): tijd, dag, weertoestand, zonnestand en natheid lopen altijd,
 * ook zonder zon in de kaart; zon, maan, wolken, belichting, wind en regen alleen als de zon gevonden is. Ontbrekende
 * weergave-actors worden opnieuw gezocht als World Partition een cel laadt.
 * Zon en maan draaien in stapjes (ew.SunStepDeg), zodat de Virtual Shadow Map-cache niet elke frame ongeldig wordt (TW-1);
 * 's nachts werpt alleen de maan schaduw en overdag alleen de zon (TW-2).
 */
UCLASS()
class EXOWORLDWORLD_API UEWTimeWeatherSubsystem : public UTickableWorldSubsystem
{
	GENERATED_BODY()

public:
	virtual bool ShouldCreateSubsystem(UObject* Outer) const override;
	virtual void Initialize(FSubsystemCollectionBase& Collection) override;
	virtual void Deinitialize() override;
	virtual void OnWorldBeginPlay(UWorld& InWorld) override;
	virtual void Tick(float DeltaTime) override;
	virtual TStatId GetStatId() const override;

	/** Uur van de dag (zonnetijd), 0..24. */
	UFUNCTION(BlueprintCallable, Category = "Tijd") void SetTimeOfDay(float Hours) { TimeOfDay = FMath::Fmod(FMath::Max(Hours, 0.f), 24.f); }
	UFUNCTION(BlueprintPure, Category = "Tijd") float GetTimeOfDay() const { return TimeOfDay; }
	/** Spelseconden per echte seconde (30 = een dag duurt 48 minuten; 0 = stilstaan). */
	UFUNCTION(BlueprintCallable, Category = "Tijd") void SetTimeScale(float Scale) { TimeScale = FMath::Max(Scale, 0.f); }
	UFUNCTION(BlueprintPure, Category = "Tijd") float GetTimeScale() const { return TimeScale; }
	UFUNCTION(BlueprintPure, Category = "Tijd") int32 GetDayOfYear() const { return DayOfYear; }
	UFUNCTION(BlueprintCallable, Category = "Tijd") void SetDayOfYear(int32 Day) { DayOfYear = FMath::Clamp(Day, 1, 365); }
	/**
	 * Weekdag (0 = zondag ... 6 = zaterdag) in 1535 (juliaanse kalender: 1 januari 1535 was een vrijdag; de standaarddag
	 * 135 = 15 mei is een zaterdag).
	 */
	UFUNCTION(BlueprintPure, Category = "Tijd") int32 GetWeekday() const { return WeekdayOfDay(DayOfYear); }
	static int32 WeekdayOfDay(int32 Day) { return (FMath::Max(Day, 1) - 1 + 5) % 7; }
	static const TCHAR* WeekdayName(int32 Weekday);
	UFUNCTION(BlueprintCallable, Category = "Weer") void SetWeather(EEWWeather Weather, float TransitionSeconds = 60.f);
	UFUNCTION(BlueprintPure, Category = "Weer") EEWWeather GetWeather() const { return TargetWeather; }
	/** Weer vanzelf laten wisselen (standaard aan; ew.Weather <naam> zet het uit). */
	UFUNCTION(BlueprintCallable, Category = "Weer") void SetAutoWeather(bool bEnable) { bAutoWeather = bEnable; }
	UFUNCTION(BlueprintPure, Category = "Weer") bool IsAutoWeather() const { return bAutoWeather; }
	UFUNCTION(BlueprintPure, Category = "Tijd") float GetSunElevation() const { return SunElevationDeg; }
	UFUNCTION(BlueprintPure, Category = "Tijd") bool IsNight() const { return SunElevationDeg < -6.f; }

	/** Natheid 0..1 (MPC_EW_Weer.Nat): loopt traag op tijdens regen en droogt daarna langzaam op. */
	UFUNCTION(BlueprintPure, Category = "Weer") float GetWetness() const { return Wetness; }
	/** Regen nu 0..1 (2026-11-28, voor kou van de speler). */
	UFUNCTION(BlueprintPure, Category = "Weer") float GetRain() const { return Current.Rain; }
	void DebugSetWetness(float Value) { Wetness = FMath::Clamp(Value, 0.f, 1.f); }

	FString Describe() const;
	/** Afstellen: zet een scalar van het wolkenmateriaal en bevries daarna de weersturing van de wolken. */
	void DebugCloudParam(FName Name, float Value);

private:
	void FindActors();
	EEWWeather PickNextWeather(EEWWeather Now);
	void ApplySun();
	void ApplyWeather(float DeltaTime);
	void ApplyWind(float GameSeconds);
	void ApplyClouds();
	void ApplyExposure();
	void ApplyBounce(float DeltaTime);
	void LoadWeatherAssets();
	void ApplySurfaces(float DeltaTime);
	void ApplyRain();
	void HandleDebugKeys();
	void ShowStatus(const FString& What) const;
	UPROPERTY(Transient) TObjectPtr<UMaterialParameterCollection> PackageMPC;      // GeneralMPC (regenpakket gebruiker)
	UPROPERTY(Transient) TObjectPtr<UNiagaraSystem> RainSystem;
	UPROPERTY(Transient) TObjectPtr<UNiagaraComponent> RainParticles;
	/** Regen onder daken: 0 = open lucht, 1 = overdekt (zacht), zie ApplyRain. */
	float RoofCover = 0.f;
	float RoofCheckTimer = 0.f;
	bool bCovered = false;
	/** Ook rondom (2,5 m) een dak: binnen (toren, huis). Dan helemaal geen druppels rond de camera. */
	bool bEnclosed = false;
	UPROPERTY(Transient) TObjectPtr<UMaterialParameterCollection> WeatherMPC;
	UPROPERTY(Transient) TObjectPtr<AActor> RainActor;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> RainNear;
	UPROPERTY(Transient) TObjectPtr<UStaticMeshComponent> RainFar;
	float Wetness = 0.f;
	float Daylight = 1.f;
	float BaseCloudBottomKm = 5.f;

	float TimeOfDay = 6.5f;
	float TimeScale = 30.f;
	int32 DayOfYear = 135;          // 15 mei
	float LatitudeDeg = 52.5f;
	/** Per kaart via tags op de zon (2026-12-02): ochtendnevel (1 = Hadem, 0 = droog land) en stof overdag (extra mist). */
	float DawnMist = 1.f;
	float Dust = 0.f;
	float NightCool = 1.f;                         // EWNightCool: blauwheid van de nacht (1 = Hadem)
	float NightEV = 0.f;                           // EWNightEV: nacht donkerder (+) of lichter (-) dan Hadem, in EV
	float GoldenHourElev = -1.f;                   // EWGoldenHourElev/Exp/K: gouden uur per kaart (-1 = cvars ew.GoldenHour*)
	float GoldenHourExp = -1.f;
	float GoldenHourK = -1.f;
	float SkyLeak = -1.f;                          // EWSkyLeak: Lumen Skylight Leaking per kaart (-1 = cvar ew.SkyLeak)
	/** Lichtstudie v04c: hemellicht warmer naarmate de zon zakt (zelfde kromme als het gouden uur), 0 = uit. In droge
	 *  stoflucht komt het licht in de schaduw dan vooral van de zonnige grond en de gele horizon (oordeel v03: L4/L5 17.30). */
	float SkyWarm = 0.f;
	float MapExposureBias = 0.f;   // kaarttag EWExposureBias (alleen overdag)
	float DaySaturation = 1.f;                     // EWDaySaturation: kleurverzadiging van het hele beeld (1 = Hadem)
	FLinearColor SkyBaseColor = FLinearColor::White;
	bool bSkyBaseSet = false;
	/** Lichtstudie v03: lampen met tag EWDagKaats (warme terugkaatsing van de zonnige hof in diepe kamers; stand =
	 *  sterkte bij volle zon recht boven), meegeschaald met zonnesterkte x sin(zonnestand), 's nachts uit. */
	struct FEWBounceLight
	{
		TWeakObjectPtr<class ULocalLightComponent> Light;
		float Base = 0.f;                          // sterkte bij volle zon recht boven en volledig zonnige vloer
		float LastScale = -1.f;
		float Lit = 1.f;                           // deel van de hofvloer vóór de boog dat in de zon ligt (0..1)
		TArray<FVector> FloorPoints;               // meetpunten op de hofvloer vóór de boog
	};
	TArray<FEWBounceLight> BounceLights;
	float BounceScanTimer = 0.f;
	float BounceTraceTimer = 0.f;
	float TwilightDemagenta = -1.f;                // EWTwilightDemagenta (-1 = cvar ew.TwilightDemagenta)
	float TwilightSaturation = -1.f;               // EWTwilightSaturation: verzadiging in de schemering (-1 = cvar ew.TwilightSaturation)
	float LocalExposureShadowDay = -1.f;           // EWLocalExposureShadow: local exposure schaduw overdag (-1 = cvar ew.LocalExposureShadowDag)
	float SunElevationDeg = 0.f;
	float SunAzimuthDeg = 0.f;
	double GameClock = 0.0;

	EEWWeather TargetWeather = EEWWeather::Helder;
	FEWWeatherState Current;
	FEWWeatherState From;
	FEWWeatherState To;
	float TransitionTime = 0.f;
	float TransitionDuration = 0.f;

	TWeakObjectPtr<ADirectionalLight> Sun;
	TWeakObjectPtr<ADirectionalLight> Moon;
	TWeakObjectPtr<ASkyLight> Sky;
	TWeakObjectPtr<AExponentialHeightFog> Fog;
	TWeakObjectPtr<AVolumetricCloud> Clouds;
	TWeakObjectPtr<APostProcessVolume> PostProcess;
	UPROPERTY(Transient) TObjectPtr<UMaterialInstanceDynamic> CloudMID;
	float SunBaseIntensity = 100000.f;
	float BaseExposureBias = 0.f;
	float BaseCloudCoverage = 0.f;
	float BaseCloudDensity = 1.f;
	FLinearColor BaseCloudAlbedo = FLinearColor::White;
	bool bFound = false;
	/** World Partition: ontbrekende weergave-actors opnieuw zoeken als er een cel geladen wordt. */
	void HandleLevelAdded(ULevel* Level, UWorld* World);
	FDelegateHandle LevelAddedHandle;
	/** Welke weergave-actors er bij de laatste melding in het log gevonden waren (bitmasker; -1 = nog niet gemeld). */
	int32 LastLoggedMask = -1;
	/** Zon/maan in stapjes: laatst toegepaste richting en sterkte (VSM-cache, TW-1). */
	FVector LastSunDir = FVector::ZeroVector;
	FVector LastMoonDir = FVector::ZeroVector;
	float LastSunIntensity = -1.f;
	float LastMoonIntensity = -1.f;
	float LastFogDensity = -1.f;
	/** Werpen zon/maan volgens de kaart schaduw? Alleen dan zet het subsystem hun schaduw aan/uit (TW-2). */
	bool bSunShadowsByDesign = true;
	bool bMoonShadowsByDesign = true;
	bool bFreezeClouds = false;
	bool bAutoWeather = true;
	float WeatherTimer = 2.f * 3600.f;   // spelseconden tot de volgende wisseling
};
