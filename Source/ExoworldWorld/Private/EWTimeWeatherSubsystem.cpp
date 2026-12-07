#include "EWTimeWeatherSubsystem.h"

#include "Components/DirectionalLightComponent.h"
#include "Components/ExponentialHeightFogComponent.h"
#include "Components/SkyLightComponent.h"
#include "Components/LocalLightComponent.h"
#include "Engine/Light.h"
#include "Components/VolumetricCloudComponent.h"
#include "Engine/DirectionalLight.h"
#include "Engine/ExponentialHeightFog.h"
#include "Engine/PostProcessVolume.h"
#include "Engine/SkyLight.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "HAL/IConsoleManager.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "GameFramework/PlayerController.h"
#include "Materials/MaterialInterface.h"
#include "Materials/MaterialParameterCollection.h"
#include "Materials/MaterialParameterCollectionInstance.h"
#include "Engine/Engine.h"
#include "InputCoreTypes.h"
#include "NiagaraComponent.h"
#include "NiagaraFunctionLibrary.h"
#include "NiagaraSystem.h"

// DynamicWind: de subsystemklasse is niet geexporteerd en de header kan niet ingesloten worden (privé include);
// UpdateWindParameters is een Blueprint-functie, dus aanroepen via reflectie (ProcessEvent)
#include "DynamicWindParameters.h"

DEFINE_LOG_CATEGORY_STATIC(LogEWTimeWeather, Log, All);

// assets uit Tools/Unreal/setup_weather_assets.py
namespace EWWeatherAssets
{
	static const TCHAR* MPC   = TEXT("/Game/Exoworld/Shared/Materials/Weer/MPC_EW_Weer.MPC_EW_Weer");
	static const TCHAR* Shell = TEXT("/Game/Exoworld/Shared/VFX/Weer/SM_EW_RegenKoker.SM_EW_RegenKoker");
	static const TCHAR* Near  = TEXT("/Game/Exoworld/Shared/VFX/Weer/MI_EW_Regen_Dichtbij.MI_EW_Regen_Dichtbij");
	static const TCHAR* Far   = TEXT("/Game/Exoworld/Shared/VFX/Weer/MI_EW_Regen_Ver.MI_EW_Regen_Ver");
	// regenpakket van de gebruiker (Tools/Scripts/Import-WeatherSystem.ps1)
	static const TCHAR* RainNS     = TEXT("/Game/WeatherSystem/Rain/Particles/RainNiagaraSystem.RainNiagaraSystem");
	static const TCHAR* GeneralMPC = TEXT("/Game/WeatherSystem/Materials/MaterialParameterCollections/GeneralMPC.GeneralMPC");
}

static TAutoConsoleVariable<float> CVarEWExposureMinEV(TEXT("ew.ExposureMinEV"), -1.5f,
	TEXT("Ondergrens automatische belichting (EV100). Lager = lichtere nachten; maanlicht 'juist' belicht is ~-6. Gekozen 2026-11-04: -1,5 (-3 te licht, 0 bijna zwart)."));
static TAutoConsoleVariable<float> CVarEWSunFogScatter(TEXT("ew.SunFogScatter"), 0.3f,
	TEXT("VolumetricScatteringIntensity van de zon (standaard 1): hoe fel zonnestralen in de volumetrische mist oplichten. 0,3 (2026-11-27): binnen geen witte wolk meer bij deur/raam. Pas bij het (opnieuw) vinden van de zon."));
static TAutoConsoleVariable<float> CVarEWSkyLeak(TEXT("ew.SkyLeak"), 0.05f,
	TEXT("Lumen Skylight Leaking (0 = uit): hoeveel hemellicht in afgesloten ruimtes doorlekt (2026-11-28: donkere huizen met dichte deur)."));
static TAutoConsoleVariable<float> CVarEWExposureMinEVDay(TEXT("ew.ExposureMinEVDag"), -3.f,
	TEXT("Ondergrens automatische belichting overdag (EV100); tussen nacht en dag geleidelijk (Daglicht). Binnen in een huis overdag past het oog zich dan aan (2026-11-27)."));
static TAutoConsoleVariable<float> CVarEWBloomIntensity(TEXT("ew.BloomIntensity"), 0.2f,
	TEXT("Sterkte van de bloom (engine-standaard 0,675). In een donkere ruimte zet de automatische belichting het beeld hoog en gaven zonnige openingen grote lichtbollen (roadmap 'Toren: belichting', 2026-11-21: A/B 0,675 / 0,3 / 0,15 in de toren, 0,2 gekozen; buiten geen verschil)."));
static TAutoConsoleVariable<float> CVarEWLensFlare(TEXT("ew.LensFlare"), 0.f,
	TEXT("Sterkte van de lensflares (engine-standaard 1). Uit: een oog ziet geen lensreflecties; in de toren gaven ze lichte cirkels."));
static TAutoConsoleVariable<float> CVarEWLocalExposureHighlight(TEXT("ew.LocalExposureHighlight"), 0.5f,
	TEXT("Local exposure: contrast van de lichte delen (1 = uit, < 1 = felle zon in een schaduwrijke straat minder uitgebeten). Visuele review 2026-11-23: A/B 1 / 0,8 / 0,6 / 0,5 in een straat bij de Dijkpoort, 0,5 gekozen (met schaduw 0,7)."));
static TAutoConsoleVariable<float> CVarEWLocalExposureShadow(TEXT("ew.LocalExposureShadow"), 0.7f,
	TEXT("Local exposure 's nachts: contrast van de schaduwdelen (1 = uit, < 1 = schaduwen iets opgehaald). Overdag: ew.LocalExposureShadowDag."));
static TAutoConsoleVariable<float> CVarEWLocalExposureShadowDay(TEXT("ew.LocalExposureShadowDag"), 0.5f,
	TEXT("Idem overdag; in de schemering geleidelijk. 2026-11-30: gezichten met een zonnige achtergrond waren te donker (Taro, Ada, ")
	TEXT("Talora); A/B 0,7 / 0,5 / 0,35 aan de Dijkpoort, 0,5 gekozen (0,35 werd vlak). 's Nachts maakte 0,5 het beeld lichter (19 -> 26)."));
static TAutoConsoleVariable<float> CVarEWBloomThreshold(TEXT("ew.BloomThreshold"), -1.f,
	TEXT("Drempel voor bloom (-1 = engine-standaard, alles bloeit een beetje mee; > 0 = alleen pixels boven deze helderheid)."));
static TAutoConsoleVariable<bool> CVarEWRainParticles(TEXT("ew.RainParticles"), true,
	TEXT("Niagara-regen uit het regenpakket gebruiken (1) of alleen de regenkoker (0)."));
static TAutoConsoleVariable<float> CVarEWRainDensity(TEXT("ew.RainDensity"), 3.0f,
	TEXT("Vermenigvuldiger voor het aantal Niagara-regendruppels (SpawnRateMultiplyer bij Regen). 1 = zoals in het pakket."));
static TAutoConsoleVariable<float> CVarEWRainHeight(TEXT("ew.RainHeight"), 600.f,
	TEXT("Hoogte (cm) van het Niagara-regensysteem boven de camera. Op 12 m verdwenen de druppels uit beeld; 6 m gekozen (2026-11-04)."));
static TAutoConsoleVariable<bool> CVarEWRainShell(TEXT("ew.RainShell"), true,
	TEXT("Verre regenkoker (strepen op afstand) tonen."));
static TAutoConsoleVariable<bool> CVarEWTimeKeys(TEXT("ew.TimeKeys"), true,
	TEXT("Toetsen voor tijd/weer: PageUp/PageDown +/-1 uur, Home volgend weer, End tijd snel/normaal."));
// Schemering (visuele review d, 2026-11-24): rond zon -3 graden kleurde het hemellicht de hele straat lila/roze (de lucht
// mag dat, de grond niet zo sterk: het oog past zich aan). In de schemering minder verzadiging in schaduwen
// en middentonen en wat minder magenta (piek -4, van +3 tot -11). 1 = uit.
// Gouden uur (verfijnronde 3, 2026-11-24): de atmosfeer kleurt het zonlicht laag bij de horizon maar een beetje; onder 15
// graden zonnestand de kleurtemperatuur van de zon naar deze waarde bij 0 graden (6500 = uit, gewoon daglicht).
// lichtstudie v08: hoe snel de kaatslampen zwakker worden bij lage zon (sin(hoogte)^exp). 0,25 (v05) gaf om 18.36 bogen
// lichter dan de vloer ervoor zodra de lampen sterk genoeg waren voor de middag.
static TAutoConsoleVariable<float> CVarEWKaatsExp(TEXT("ew.KaatsExp"), 0.8f,   // licht v13 (v08-v12 0,6): kamer 17.30 te licht (0,86-0,90 > 0,85)
	
	TEXT("Exponent van sin(zonshoogte) voor de sterkte van de kaatslampen (EWDagKaats). Hoger = sneller zwakker bij lage zon."));
static TAutoConsoleVariable<float> CVarEWKaatsWarmK(TEXT("ew.KaatsWarmK"), 1500.f,   // v12d-proef 2500: 18.36 R/B 2,51, cam 06 < 1
	TEXT("Kaatslampen zoveel kelvin warmer dan de zon x (1 - sin(zonshoogte)): middag bijna neutraal, lage zon warm (lichtstudie v11)."));
static TAutoConsoleVariable<int32> CVarEWKaatsDebug(TEXT("ew.KaatsDebug"), 0,
	TEXT("1 = bij de volgende meting per kaatslamp (tag EWDagKaats) loggen: zonnig deel van de vloer, schaal, sterkte (lichtstudie v05)."));
static TAutoConsoleVariable<float> CVarEWGoldenHourK(TEXT("ew.GoldenHourK"), 5000.f,
	TEXT("Kleurtemperatuur (K) van de zon bij de horizon; vanaf 15 graden zonnestand overvloeien naar 6500 K. 6500 = uit."), ECVF_Default);
static TAutoConsoleVariable<float> CVarEWGoldenHourElev(TEXT("ew.GoldenHourElev"), 15.f,
	TEXT("Zonnestand (graden) waaronder het zonlicht warmer wordt (gouden uur). Per kaart: tag EWGoldenHourElev (lichtstudie v03, karavaanland ~40)."));
static TAutoConsoleVariable<float> CVarEWGoldenHourExp(TEXT("ew.GoldenHourExp"), 2.f,
	TEXT("Kromme van het gouden uur: 2 = pas laag snel warmer (Hadem), 1 = gelijkmatig vanaf ew.GoldenHourElev. Per kaart: tag EWGoldenHourExp."));
static TAutoConsoleVariable<float> CVarEWTwilightSaturation(TEXT("ew.TwilightSaturation"), 0.65f,
	TEXT("Verzadiging van schaduwen/middentonen in de schemering (piek bij zon -3 graden); 1 = geen correctie"), ECVF_Default);
static TAutoConsoleVariable<float> CVarEWTwilightDemagenta(TEXT("ew.TwilightDemagenta"), 0.12f,
	TEXT("Minder magenta in de schemering (rood/blauw omlaag, groen omhoog) in schaduwen/middentonen; 0 = uit"), ECVF_Default);
static TAutoConsoleVariable<float> CVarEWNightSaturation(TEXT("ew.NightSaturation"), 0.4f,
	TEXT("Kleurverzadiging bij volle nacht (1 = gewoon). Ogen zien in het donker weinig kleur (staafjes)."));
static TAutoConsoleVariable<float> CVarEWSunStepDeg(TEXT("ew.SunStepDeg"), 0.1f,
	TEXT("Zon en maan pas draaien als hun richting zoveel graden veranderd is (0 = elke frame). Elke draai maakt de VSM-cache van dat licht ongeldig."));
static TAutoConsoleVariable<bool> CVarEWShadowSwap(TEXT("ew.ShadowSwap"), true,
	TEXT("'s Nachts alleen de maan en overdag alleen de zon schaduw laten werpen (1), of beide altijd zoals in de kaart (0)."));

// ------------------------------------------------------------------------------------------------ weer
FEWWeatherState FEWWeatherState::Lerp(const FEWWeatherState& A, const FEWWeatherState& B, float T)
{
	FEWWeatherState R;
	R.CloudCoverage = FMath::Lerp(A.CloudCoverage, B.CloudCoverage, T);
	R.SunScale = FMath::Lerp(A.SunScale, B.SunScale, T);
	R.FogDensity = FMath::Lerp(A.FogDensity, B.FogDensity, T);
	R.WindSpeed = FMath::Lerp(A.WindSpeed, B.WindSpeed, T);
	R.WindAmplitude = FMath::Lerp(A.WindAmplitude, B.WindAmplitude, T);
	R.WindDirection = FMath::Lerp(A.WindDirection, B.WindDirection, T).GetSafeNormal();
	R.Rain = FMath::Lerp(A.Rain, B.Rain, T);
	R.ExposureOffset = FMath::Lerp(A.ExposureOffset, B.ExposureOffset, T);
	return R;
}

FEWWeatherState FEWWeatherState::Preset(EEWWeather Weather)
{
	// Overheersende wind in de IJsselvallei: zuidwest (waait naar het noordoosten: +X oost, -Y noord)
	const FVector SW(0.7, -0.7, 0.0);
	FEWWeatherState S;
	switch (Weather)
	{
	case EEWWeather::Helder:
		S.CloudCoverage = 0.25f; S.SunScale = 1.0f;  S.FogDensity = 0.008f; S.WindSpeed = 8.f;  S.WindAmplitude = 0.45f; S.Rain = 0.f;  S.ExposureOffset = 0.f;
		break;
	case EEWWeather::Bewolkt:
		S.CloudCoverage = 0.85f; S.SunScale = 0.3f; S.FogDensity = 0.015f; S.WindSpeed = 12.f; S.WindAmplitude = 0.75f; S.Rain = 0.f;  S.ExposureOffset = -0.3f;
		break;
	case EEWWeather::Mist:
		S.CloudCoverage = 0.6f;  S.SunScale = 0.4f;  S.FogDensity = 0.35f;  S.WindSpeed = 4.f;  S.WindAmplitude = 0.15f; S.Rain = 0.f;  S.ExposureOffset = 0.f;
		break;
	case EEWWeather::Regen:
		S.CloudCoverage = 1.0f;  S.SunScale = 0.05f; S.FogDensity = 0.06f;  S.WindSpeed = 16.f; S.WindAmplitude = 1.1f;  S.Rain = 0.8f; S.ExposureOffset = -1.2f;
		break;
	case EEWWeather::Storm:
		S.CloudCoverage = 1.0f;  S.SunScale = 0.03f; S.FogDensity = 0.04f;  S.WindSpeed = 28.f; S.WindAmplitude = 2.2f;  S.Rain = 1.0f; S.ExposureOffset = -1.6f;
		break;
	}
	S.WindDirection = SW;
	return S;
}

// ------------------------------------------------------------------------------------------------ subsystem
bool UEWTimeWeatherSubsystem::ShouldCreateSubsystem(UObject* Outer) const
{
	const UWorld* World = Cast<UWorld>(Outer);
	return World && (World->WorldType == EWorldType::Game || World->WorldType == EWorldType::PIE);
}

void UEWTimeWeatherSubsystem::Initialize(FSubsystemCollectionBase& Collection)
{
	Super::Initialize(Collection);
	LevelAddedHandle = FWorldDelegates::LevelAddedToWorld.AddUObject(this, &UEWTimeWeatherSubsystem::HandleLevelAdded);
}

void UEWTimeWeatherSubsystem::Deinitialize()
{
	FWorldDelegates::LevelAddedToWorld.Remove(LevelAddedHandle);
	Super::Deinitialize();
}

void UEWTimeWeatherSubsystem::OnWorldBeginPlay(UWorld& InWorld)
{
	Super::OnWorldBeginPlay(InWorld);
	Current = From = To = FEWWeatherState::Preset(TargetWeather);
	FindActors();
	LoadWeatherAssets();
}

void UEWTimeWeatherSubsystem::HandleLevelAdded(ULevel* Level, UWorld* World)
{
	// alleen na BeginPlay (daarvoor zoekt OnWorldBeginPlay alles) en alleen als er nog iets ontbreekt
	if (World != GetWorld() || !World || !World->HasBegunPlay())
	{
		return;
	}
	if (!Sun.IsValid() || !Sky.IsValid() || !Fog.IsValid() || !Clouds.IsValid() || !PostProcess.IsValid())
	{
		FindActors();
	}
}

TStatId UEWTimeWeatherSubsystem::GetStatId() const
{
	RETURN_QUICK_DECLARE_CYCLE_STAT(UEWTimeWeatherSubsystem, STATGROUP_Tickables);
}

void UEWTimeWeatherSubsystem::FindActors()
{
	UWorld* World = GetWorld();
	if (!World)
	{
		return;
	}
	// Alleen wat nog ontbreekt (ook bij opnieuw zoeken na het laden van een cel); gevonden actors blijven staan.
	auto FoundMask = [this]()
	{
		return (Sun.IsValid() ? 1 : 0) | (Moon.IsValid() ? 2 : 0) | (Sky.IsValid() ? 4 : 0) | (Fog.IsValid() ? 8 : 0)
			| (Clouds.IsValid() ? 16 : 0) | (PostProcess.IsValid() ? 32 : 0);
	};
	const ADirectionalLight* OldSun = Sun.Get();
	const AVolumetricCloud* OldClouds = Clouds.Get();
	for (TActorIterator<ADirectionalLight> It(World); It; ++It)
	{
		UDirectionalLightComponent* C = Cast<UDirectionalLightComponent>(It->GetLightComponent());
		if (C && C->IsUsedAsAtmosphereSunLight() && C->GetAtmosphereSunLightIndex() == 0 && !Sun.IsValid())
		{
			Sun = *It;
			SunBaseIntensity = C->Intensity;
			// breedtegraad per kaart (2026-12-02, karavaanland ~34 graden N): tag "EWLatitude=34" op de zon; anders Hadem (52,5)
			for (const FName& Tag : It->Tags)
			{
				FString Key, Value;
				if (!Tag.ToString().Split(TEXT("="), &Key, &Value))
				{
					continue;
				}
				if (Key == TEXT("EWLatitude"))
				{
					LatitudeDeg = FMath::Clamp(FCString::Atof(*Value), -66.f, 66.f);
				}
				else if (Key == TEXT("EWDawnMist"))
				{
					DawnMist = FMath::Clamp(FCString::Atof(*Value), 0.f, 2.f);
				}
				else if (Key == TEXT("EWDust"))
				{
					Dust = FMath::Clamp(FCString::Atof(*Value), 0.f, 0.2f);
				}
				// koude, heldere nachten per kaart (2026-12-03, karavaanland): hoe blauw de nacht is (1 = Hadem) en
				// hoeveel donkerder dan Hadem (EV, + = donkerder)
				else if (Key == TEXT("EWNightCool"))
				{
					NightCool = FMath::Clamp(FCString::Atof(*Value), 0.f, 3.f);
				}
				else if (Key == TEXT("EWNightEV"))
				{
					NightEV = FMath::Clamp(FCString::Atof(*Value), -3.f, 3.f);
				}
				// lichtstudie v02 (2026-12-05, karavaanland): schaduwen overdag sterker ophalen dan in Hadem (local exposure,
				// contrast van de schaduwdelen); de refs (Yazd/Kharanaq/Meybod) tonen schaduwmuren op ~70 % van de zon
				else if (Key == TEXT("EWLocalExposureShadow"))
				{
					LocalExposureShadowDay = FMath::Clamp(FCString::Atof(*Value), 0.f, 1.f);
				}
				// lichtstudie v02: schemering minder verzadigd (karavaanland: bleke leem werd roze; ref Zein-o-din bij
				// zonsondergang verzadiging ~0,27)
				// lichtstudie v03 (karavaanland): namiddagzon warmer vanaf ~40 graden (droge stoflucht), niet pas onder 15
				else if (Key == TEXT("EWGoldenHourElev"))
				{
					GoldenHourElev = FMath::Clamp(FCString::Atof(*Value), 1.f, 90.f);
				}
				else if (Key == TEXT("EWGoldenHourExp"))
				{
					GoldenHourExp = FMath::Clamp(FCString::Atof(*Value), 0.25f, 4.f);
				}
				else if (Key == TEXT("EWGoldenHourK"))
				{
					GoldenHourK = FMath::Clamp(FCString::Atof(*Value), 1500.f, 12000.f);
				}
				// lichtstudie v03: warm hemellicht dat in diepe kamers lekt (Lumen Skylight Leaking), per kaart
				else if (Key == TEXT("EWSkyLeak"))
				{
					SkyLeak = FMath::Clamp(FCString::Atof(*Value), 0.f, 1.f);
				}
				else if (Key == TEXT("EWDaySaturation"))
				{
					DaySaturation = FMath::Clamp(FCString::Atof(*Value), 0.5f, 1.5f);
				}
				else if (Key == TEXT("EWExposureBias"))
				{
					// muren v17: overdag lichter/donkerder belichten per kaart (de automatische belichting maakte een
					// lichtere leem weer even donker; muur in de zon ~19 % te donker t.o.v. de referentie Kharanaq)
					MapExposureBias = FMath::Clamp(FCString::Atof(*Value), -2.f, 2.f);
				}
				else if (Key == TEXT("EWSkyWarm"))
				{
					SkyWarm = FMath::Clamp(FCString::Atof(*Value), 0.f, 1.f);
				}
				else if (Key == TEXT("EWTwilightDemagenta"))
				{
					TwilightDemagenta = FMath::Clamp(FCString::Atof(*Value), 0.f, 0.5f);
				}
				else if (Key == TEXT("EWTwilightSaturation"))
				{
					TwilightSaturation = FMath::Clamp(FCString::Atof(*Value), 0.f, 1.f);
				}
				UE_LOG(LogEWTimeWeather, Display, TEXT("[EW] tijd/weer: kaarttag %s = %s"), *Key, *Value);
			}
			bSunShadowsByDesign = C->CastShadows != 0;
			// wolken werpen schaduw op het land (standaard uit; geen setter, dus eigenschap + render state)
			C->bCastCloudShadows = true;
			// bereik van de wolkenschaduwkaart (standaard 150 km): DoelPC heeft maar 128 px (r.VolumetricCloud.ShadowMap.
			// MaxResolution), dus 1 pixel = ~1,2 km; op 40 km ~300 m per pixel, scherpere wolkvlekken, zelfde kosten
			// (roadmap "Prestatie-vervolg", 2026-11-24). De kaart is 2,5 km breed; verder weg vlakt het weg in de mist.
			C->CloudShadowExtent = 40.f;
			// zonnestralen in de mist (2026-11-27, feedback 10 "de licht inval klopt nog niet in de huizen"): binnen werd de
			// volumetrische mist rond de zonnestraal door deur/raam een grote witte wolk, ook op plekken waar de zon niet kan
			// komen (grof mistraster lekt door de muren). Minder verstrooiing (standaard 1) + fijner diepteraster (ini).
			C->VolumetricScatteringIntensity = CVarEWSunFogScatter.GetValueOnGameThread();
			C->MarkRenderStateDirty();
		}
		else if (C && C->GetAtmosphereSunLightIndex() == 1 && !Moon.IsValid())
		{
			Moon = *It;
			bMoonShadowsByDesign = C->CastShadows != 0;
		}
	}
	if (!Sky.IsValid())
	{
		Sky = TActorIterator<ASkyLight>(World) ? *TActorIterator<ASkyLight>(World) : nullptr;
		bSkyBaseSet = false;
	}
	if (!Fog.IsValid())
	{
		Fog = TActorIterator<AExponentialHeightFog>(World) ? *TActorIterator<AExponentialHeightFog>(World) : nullptr;
		LastFogDensity = -1.f;
	}
	if (!Clouds.IsValid())
	{
		Clouds = TActorIterator<AVolumetricCloud>(World) ? *TActorIterator<AVolumetricCloud>(World) : nullptr;
	}
	if (Clouds.Get() != OldClouds)
	{
		CloudMID = nullptr;   // nieuw wolkenactor: materiaal opnieuw instellen (ApplyClouds)
		if (UVolumetricCloudComponent* CC = Clouds.IsValid() ? Clouds->FindComponentByClass<UVolumetricCloudComponent>() : nullptr)
		{
			BaseCloudBottomKm = CC->LayerBottomAltitude;
		}
	}
	if (!PostProcess.IsValid())
	{
		for (TActorIterator<APostProcessVolume> It(World); It; ++It)
		{
			if (It->bUnbound)
			{
				PostProcess = *It;
				BaseExposureBias = It->Settings.AutoExposureBias;
				break;
			}
		}
	}
	if (Sun.Get() != OldSun)
	{
		LastSunDir = FVector::ZeroVector;   // nieuwe zon: richting en sterkte meteen zetten
		LastSunIntensity = -1.f;
	}

	// maan: tweede atmosfeerlicht, zwak en blauwig (volle maan ~0,25 lux)
	if (!Moon.IsValid() && Sun.IsValid())
	{
		FActorSpawnParameters P;
		P.ObjectFlags |= RF_Transient;
		ADirectionalLight* M = World->SpawnActor<ADirectionalLight>(ADirectionalLight::StaticClass(), FTransform::Identity, P);
		if (UDirectionalLightComponent* C = M ? Cast<UDirectionalLightComponent>(M->GetLightComponent()) : nullptr)
		{
			C->SetMobility(EComponentMobility::Movable);
			C->SetAtmosphereSunLight(true);
			C->SetAtmosphereSunLightIndex(1);
			C->SetLightColor(FLinearColor(0.62f, 0.72f, 1.0f));
			C->SetIntensity(0.f);
			C->SetCastShadows(true);
			Moon = M;
			bMoonShadowsByDesign = true;
			LastMoonDir = FVector::ZeroVector;
			LastMoonIntensity = -1.f;
		}
	}
	bFound = Sun.IsValid();
	// alleen loggen als er iets veranderd is (bij opnieuw zoeken na elke cel anders veel herhaling); de eerste keer altijd
	const int32 MaskAfter = FoundMask();
	if (MaskAfter == LastLoggedMask)
	{
		return;
	}
	LastLoggedMask = MaskAfter;
	UE_LOG(LogEWTimeWeather, Display, TEXT("[EW] tijd/weer: zon %s, maan %s, skylight %s, mist %s, wolken %s, postprocess %s"),
		Sun.IsValid() ? TEXT("ja") : TEXT("NEE"), Moon.IsValid() ? TEXT("ja") : TEXT("nee"), Sky.IsValid() ? TEXT("ja") : TEXT("nee"),
		Fog.IsValid() ? TEXT("ja") : TEXT("nee"), Clouds.IsValid() ? TEXT("ja") : TEXT("nee"), PostProcess.IsValid() ? TEXT("ja") : TEXT("nee"));
}

void UEWTimeWeatherSubsystem::Tick(float DeltaTime)
{
	// De klok loopt altijd (dagritmes, IsNight, save-klok, vuurlichten), ook als de zon (nog) niet gevonden is (TW-3).
	const float GameSeconds = DeltaTime * TimeScale;
	TimeOfDay += GameSeconds / 3600.f;
	if (TimeOfDay >= 24.f)
	{
		TimeOfDay -= 24.f;
		DayOfYear = DayOfYear % 365 + 1;
	}
	GameClock += DeltaTime;

	// weer wisselt vanzelf (elke 1-4 speluren), met plausibele overgangen
	if (bAutoWeather)
	{
		WeatherTimer -= GameSeconds;
		if (WeatherTimer <= 0.f)
		{
			WeatherTimer = FMath::FRandRange(3600.f, 4.f * 3600.f);
			SetWeather(PickNextWeather(TargetWeather), FMath::FRandRange(600.f, 1500.f) / FMath::Max(TimeScale, 1.f));
			UE_LOG(LogEWTimeWeather, Display, TEXT("[EW] weer wisselt: %s"), *Describe());
		}
	}

	ApplyWeather(DeltaTime);   // weertoestand (en mist, als die er is)
	ApplySun();                // zonnestand altijd; zon/maan-actors alleen als ze er zijn
	ApplySurfaces(DeltaTime);  // natheid en MPC
	// weergave: alleen in een kaart met zon (zoals vroeger; een kaart zonder lucht krijgt geen regen of wind)
	if (bFound)
	{
		ApplyClouds();
		ApplyExposure();
		ApplyBounce(DeltaTime);
		ApplyWind(DeltaTime);
		ApplyRain();
	}
	HandleDebugKeys();
}

EEWWeather UEWTimeWeatherSubsystem::PickNextWeather(EEWWeather Now)
{
	// kansen per huidig weer (IJsselvallei, gematigd zeeklimaat): vooral helder <-> bewolkt, regen via bewolkt,
	// storm zeldzaam, mist vooral 's ochtends
	const bool bMorning = TimeOfDay > 4.f && TimeOfDay < 9.f;
	TArray<TPair<EEWWeather, float>> Options;
	switch (Now)
	{
	case EEWWeather::Helder:  Options = {{EEWWeather::Helder, 0.45f}, {EEWWeather::Bewolkt, 0.45f}, {EEWWeather::Mist, bMorning ? 0.2f : 0.03f}}; break;
	case EEWWeather::Bewolkt: Options = {{EEWWeather::Helder, 0.35f}, {EEWWeather::Bewolkt, 0.3f}, {EEWWeather::Regen, 0.3f}, {EEWWeather::Storm, 0.04f}}; break;
	case EEWWeather::Mist:    Options = {{EEWWeather::Helder, 0.5f}, {EEWWeather::Bewolkt, 0.4f}, {EEWWeather::Mist, 0.1f}}; break;
	case EEWWeather::Regen:   Options = {{EEWWeather::Bewolkt, 0.55f}, {EEWWeather::Regen, 0.3f}, {EEWWeather::Storm, 0.1f}, {EEWWeather::Helder, 0.05f}}; break;
	case EEWWeather::Storm:   Options = {{EEWWeather::Regen, 0.6f}, {EEWWeather::Bewolkt, 0.4f}}; break;
	}
	float Total = 0.f;
	for (const auto& O : Options) Total += O.Value;
	float R = FMath::FRandRange(0.f, Total);
	for (const auto& O : Options)
	{
		if ((R -= O.Value) <= 0.f) return O.Key;
	}
	return Now;
}

void UEWTimeWeatherSubsystem::SetWeather(EEWWeather Weather, float TransitionSeconds)
{
	TargetWeather = Weather;
	From = Current;
	To = FEWWeatherState::Preset(Weather);
	TransitionTime = 0.f;
	TransitionDuration = FMath::Max(TransitionSeconds, 0.01f);
}

void UEWTimeWeatherSubsystem::ApplyWeather(float DeltaTime)
{
	if (TransitionTime < TransitionDuration)
	{
		TransitionTime += DeltaTime;
		Current = FEWWeatherState::Lerp(From, To, FMath::SmoothStep(0.f, 1.f, TransitionTime / TransitionDuration));
	}
	if (AExponentialHeightFog* F = Fog.Get())
	{
		// ochtendnevel: rond zonsopkomst extra mist boven de lage IJsselvlakte
		const float Dawn = FMath::Clamp(1.f - FMath::Abs(TimeOfDay - 6.5f) / 2.5f, 0.f, 1.f);
		// stof (droog land, tag EWDust): oplopend vanaf 10 uur, het meest rond 15 uur, weg na zonsondergang; niet bij regen
		const float Heat = FMath::Clamp(1.f - FMath::Abs(TimeOfDay - 15.f) / 5.f, 0.f, 1.f);
		const float Density = Current.FogDensity + (0.03f * DawnMist * Dawn + Dust * Heat) * (1.f - Current.Rain);
		// niet elke frame de render state van de mist bijwerken: pas bij een merkbaar verschil (TW-5)
		if (FMath::Abs(Density - LastFogDensity) > 0.0002f)
		{
			F->GetComponent()->SetFogDensity(Density);
			LastFogDensity = Density;
		}
	}
}

void UEWTimeWeatherSubsystem::ApplySun()
{
	// zonnestand (vereenvoudigd, nauwkeurig tot ~1 graad): declinatie, uurhoek, hoogte en azimut (vanaf noord, met de klok mee)
	const float Lat = FMath::DegreesToRadians(LatitudeDeg);
	const float Decl = FMath::DegreesToRadians(23.44f) * FMath::Sin(2.f * PI * (284.f + DayOfYear) / 365.f);
	const float H = FMath::DegreesToRadians(15.f * (TimeOfDay - 12.f));
	const float SinEl = FMath::Sin(Lat) * FMath::Sin(Decl) + FMath::Cos(Lat) * FMath::Cos(Decl) * FMath::Cos(H);
	const float El = FMath::Asin(SinEl);
	const float Az = FMath::Atan2(FMath::Sin(H), FMath::Cos(H) * FMath::Sin(Lat) - FMath::Tan(Decl) * FMath::Cos(Lat)) + PI;
	SunElevationDeg = FMath::RadiansToDegrees(El);
	SunAzimuthDeg = FMath::RadiansToDegrees(Az);

	// richting naar de zon in Unreal (X oost, Y zuid, Z omhoog); het licht schijnt de andere kant op
	const FVector ToSun(FMath::Cos(El) * FMath::Sin(Az), -FMath::Cos(El) * FMath::Cos(Az), FMath::Sin(El));

	// Virtual Shadow Maps: elke draai van een directioneel licht maakt al zijn gecachte schaduwpagina's ongeldig. Daarom pas
	// draaien als de richting ew.SunStepDeg veranderd is (bij tempo 30 ongeveer elke 0,8 s, bij tempo 900 elke frame) (TW-1).
	const float StepCos = FMath::Cos(FMath::DegreesToRadians(FMath::Max(CVarEWSunStepDeg.GetValueOnGameThread(), 0.f)));
	auto NeedsTurn = [StepCos](const FVector& Last, const FVector& Now)
	{
		return Last.IsZero() || StepCos >= 1.f || FVector::DotProduct(Last, Now) < StepCos;
	};
	// sterkte alleen bij een merkbaar verschil (0,5 %) doorgeven
	auto NeedsIntensity = [](float Last, float Now)
	{
		return Last < 0.f || FMath::Abs(Now - Last) > 0.005f * FMath::Max(Last, 1.f);
	};
	// Schaduw wisselen (TW-2): onder -12 graden werpt de zon geen schaduw meer (de atmosfeer houdt zijn directe licht dan
	// al tegen), boven -10 weer wel; de maan alleen als het (bijna) nacht is. Met marge, want omschakelen herbouwt de render state.
	const bool bSwap = CVarEWShadowSwap.GetValueOnGameThread();

	if (ADirectionalLight* S = Sun.Get())
	{
		ULightComponent* C = S->GetLightComponent();
		if (NeedsTurn(LastSunDir, ToSun))
		{
			S->SetActorRotation((-ToSun).Rotation());
			LastSunDir = ToSun;
		}
		// De atmosfeer houdt direct licht onder de horizon zelf tegen; het zonlicht is nodig voor de schemerhemel.
		// Pas tussen -10 en -18 graden (nautische tot astronomische schemering) uitfaden; nooit precies 0.
		const float Horizon = FMath::Clamp((SunElevationDeg + 18.f) / 8.f, 0.f, 1.f);
		const float Intensity = FMath::Max(SunBaseIntensity * Current.SunScale * Horizon, 1.f);
		if (C && NeedsIntensity(LastSunIntensity, Intensity))
		{
			C->SetIntensity(Intensity);
			LastSunIntensity = Intensity;
		}
		// gouden uur: warmer zonlicht onder 15 graden (bovenop de roodkleuring door de atmosfeer)
		if (C)
		{
			const float Elev = GoldenHourElev > 0.f ? GoldenHourElev : CVarEWGoldenHourElev.GetValueOnGameThread();
			const float Exp = GoldenHourExp > 0.f ? GoldenHourExp : CVarEWGoldenHourExp.GetValueOnGameThread();
			const float Low = FMath::Clamp(1.f - SunElevationDeg / FMath::Max(Elev, 1.f), 0.f, 1.f);
			const float Kelvin = FMath::Lerp(6500.f, GoldenHourK > 0.f ? GoldenHourK : CVarEWGoldenHourK.GetValueOnGameThread(),
				FMath::Pow(Low, FMath::Max(Exp, 0.25f)));
			if (!C->bUseTemperature)
			{
				C->SetUseTemperature(true);
			}
			if (FMath::Abs(C->Temperature - Kelvin) > 20.f)
			{
				C->SetTemperature(Kelvin);
			}
			// v04c: hemellicht mee warmer (kleur uit de kaart = stand bij hoge zon)
			USkyLightComponent* SL = SkyWarm > 0.f && Sky.IsValid() ? Sky->GetLightComponent() : nullptr;
			if (SL)
			{
				if (!bSkyBaseSet)
				{
					SkyBaseColor = SL->GetLightColor();
					bSkyBaseSet = true;
				}
				const float W = SkyWarm * FMath::Pow(Low, FMath::Max(Exp, 0.25f));
				const FLinearColor Want = FMath::Lerp(SkyBaseColor, FLinearColor(1.f, 0.65f, 0.38f), W);
				if (!Want.Equals(SL->GetLightColor(), 0.01f))
				{
					SL->SetLightColor(Want);
				}
			}
		}
		if (C && bSunShadowsByDesign)
		{
			const bool bWant = !bSwap || (C->CastShadows ? SunElevationDeg > -12.f : SunElevationDeg > -10.f);
			if ((C->CastShadows != 0) != bWant)
			{
				C->SetCastShadows(bWant);
			}
		}
	}
	if (ADirectionalLight* M = Moon.Get())
	{
		ULightComponent* C = M->GetLightComponent();
		// eenvoudige volle maan: tegenover de zon, iets hoger
		const FVector ToMoon = FVector(-ToSun.X, -ToSun.Y, FMath::Max(-ToSun.Z, 0.15f)).GetSafeNormal();
		if (NeedsTurn(LastMoonDir, ToMoon))
		{
			M->SetActorRotation((-ToMoon).Rotation());
			LastMoonDir = ToMoon;
		}
		const float NightAmount = FMath::Clamp((-SunElevationDeg - 2.f) / 8.f, 0.f, 1.f);
		const float Intensity = 0.4f * NightAmount * (1.f - 0.85f * Current.CloudCoverage);
		if (C && (NeedsIntensity(LastMoonIntensity, Intensity) || (Intensity == 0.f && LastMoonIntensity != 0.f)))
		{
			C->SetIntensity(Intensity);
			LastMoonIntensity = Intensity;
		}
		if (C && bMoonShadowsByDesign)
		{
			const bool bWant = !bSwap || (C->CastShadows ? SunElevationDeg < -1.f : SunElevationDeg < -2.f);
			if ((C->CastShadows != 0) != bWant)
			{
				C->SetCastShadows(bWant);
			}
		}
	}
}

void UEWTimeWeatherSubsystem::ApplyClouds()
{
	AVolumetricCloud* C = Clouds.Get();
	UVolumetricCloudComponent* Comp = C ? C->FindComponentByClass<UVolumetricCloudComponent>() : nullptr;
	if (!Comp)
	{
		return;
	}
	if (!CloudMID)
	{
		// standaardmateriaal m_SimpleVolumetricCloud_Inst: dekking via Cloud_GlobalCoverage (negatief = minder wolken)
		CloudMID = UMaterialInstanceDynamic::Create(Comp->GetMaterial(), this);
		if (!CloudMID)
		{
			return;
		}
		Comp->SetMaterial(CloudMID);
		CloudMID->GetScalarParameterValue(FName(TEXT("Cloud_GlobalCoverage")), BaseCloudCoverage);
		CloudMID->GetScalarParameterValue(FName(TEXT("Cloud_GlobalDensity")), BaseCloudDensity);
		CloudMID->GetVectorParameterValue(FName(TEXT("Cloud_AlbedoColor")), BaseCloudAlbedo);
		UE_LOG(LogEWTimeWeather, Display, TEXT("[EW] wolken: standaard dekking %.3f, dichtheid %.3f, albedo %s"),
			BaseCloudCoverage, BaseCloudDensity, *BaseCloudAlbedo.ToString());
	}
	if (bFreezeClouds)
	{
		return;
	}
	// dekking 0..1 -> rond de standaardwaarde (0,3 = standaard)
	// Afgesteld met ew.CloudParam (2026-11-02): -0,2 = losse stapelwolken, 0 = bewolkt; boven ~0,2 lossen de wolken op
	// in nevel. Dus dekking 0..1 -> -0,25..0,05. Dichtheid niet veranderen (hoger gaf juist ijlere wolken).
	CloudMID->SetScalarParameterValue(FName(TEXT("Cloud_GlobalCoverage")), FMath::Lerp(-0.25f, 0.05f, Current.CloudCoverage));
	// regenwolken zijn grijs/donker
	const float Heavy = FMath::Clamp((Current.CloudCoverage - 0.3f) / 0.7f, 0.f, 1.f);
	const float Dark = FMath::Clamp(FMath::Max(Heavy * 0.35f, FMath::Sqrt(Current.Rain)), 0.f, 1.f);
	const FLinearColor Tint = FMath::Lerp(FLinearColor::White, FLinearColor(0.86f, 0.9f, 1.f), Dark);
	CloudMID->SetVectorParameterValue(FName(TEXT("Cloud_AlbedoColor")), BaseCloudAlbedo * Tint * FMath::Lerp(1.f, 0.16f, Dark));
	// donkere onderkant en lagere wolkenlaag (nimbostratus ~1,5 km); afgerond zodat de render state niet elk beeld herbouwd wordt
	Comp->SetSkyLightCloudBottomOcclusion(FMath::RoundToFloat(FMath::Lerp(0.5f, 0.95f, Dark) * 50.f) / 50.f);
	Comp->SetLayerBottomAltitude(FMath::RoundToFloat(FMath::Lerp(BaseCloudBottomKm, FMath::Min(BaseCloudBottomKm, 1.5f), Current.Rain) * 20.f) / 20.f);
}

void UEWTimeWeatherSubsystem::ApplyBounce(float DeltaTime)
{
	UWorld* World = GetWorld();
	BounceScanTimer -= DeltaTime;
	if (BounceScanTimer <= 0.f && World)
	{
		// opnieuw zoeken (World Partition kan lampen later laden); de stand van de lamp is de sterkte bij volle zon
		BounceScanTimer = 5.f;
		TSet<ULocalLightComponent*> Known;
		for (const FEWBounceLight& B : BounceLights)
		{
			Known.Add(B.Light.Get());
		}
		for (TActorIterator<ALight> It(World); It; ++It)
		{
			if (!It->ActorHasTag(TEXT("EWDagKaats")))
			{
				continue;
			}
			ULocalLightComponent* L = Cast<ULocalLightComponent>(It->GetLightComponent());
			if (L && !Known.Contains(L))
			{
				// v04: meetpunten op de hofvloer 1-5 m vóór de boog (de lamp staat op de drempel en schijnt de kamer in);
				// kaatslicht alleen als die vloer in de zon ligt (oordeel v03: kamers lichtten ook op als de hof in de schaduw lag)
				FEWBounceLight B;
				B.Light = L;
				B.Base = L->Intensity;
				const FVector Loc = L->GetComponentLocation();
				const FVector Fwd = L->GetForwardVector().GetSafeNormal2D();
				// v04c: de echte hofvloer opzoeken (omlaag tracen) en 20 cm erboven meten; met een vaste afstand onder de lamp
				// lagen de punten in de grond zodra de lamp laag op de vloer stond (alle stralen geraakt = "schaduw", lamp op 10 %)
				FCollisionQueryParams DownParams(SCENE_QUERY_STAT(EWBounceFloor), false);
				// v06 (oordeel v05 L3/L5): een kamer ziet de hele hof, niet alleen de strook voor de boog; aan een gevel in de
				// schaduw lag 1-5 m altijd in de schaduw (lamp op 10 %, kamer 08 om 16.40 0,49) terwijl de hof verderop in de zon lag
				// v08 (oordeel v07 L5: ZW-vleugel om 16.40 grijskoel): de kamers zien ook de zonnige overkant van de hof; met 13 m
				// lag de hele strook voor de ZW-vleugel in de eigen schaduw. Nu door de hof heen (25 m).
				for (const float D : {120.f, 260.f, 400.f, 540.f, 750.f, 1000.f, 1300.f, 1650.f, 2000.f, 2500.f})
				{
					const FVector P = Loc - Fwd * D;
					FHitResult Hit;
					const bool bFloor = World->LineTraceSingleByChannel(Hit, P + FVector(0.f, 0.f, 150.f), P - FVector(0.f, 0.f, 600.f),
						ECC_Visibility, DownParams);
					B.FloorPoints.Add(bFloor ? Hit.ImpactPoint + FVector(0.f, 0.f, 20.f) : P + FVector(0.f, 0.f, 20.f));
				}
				BounceLights.Add(B);
				BounceTraceTimer = 0.f;
			}
		}
		BounceLights.RemoveAll([](const FEWBounceLight& B) { return !B.Light.IsValid(); });
	}
	if (BounceLights.Num() == 0 || !World)
	{
		return;
	}
	const UDirectionalLightComponent* SC = Sun.IsValid() ? Cast<UDirectionalLightComponent>(Sun->GetLightComponent()) : nullptr;
	const float SunFrac = SC && SunBaseIntensity > 0.f ? SC->Intensity / SunBaseIntensity : 0.f;
	const float SinEl = FMath::Sin(FMath::DegreesToRadians(SunElevationDeg));
	// zonnige vloer: verlichtingssterkte ~ sin(stand), hier sin^0,25 (v05b: met sqrt bleef de kamer om 16.40 op 0,48 van de
	// gevel; lage zon schijnt verder naar binnen en op de overkant; eerder sqrt) (v04a: met sin 13.00 te licht en 16.40 te donker; de
	// lage zon schijnt ook op de verlichte overkant en dieper de kamer in); per lamp maal het zonnige deel van de vloer vóór de boog (stralen naar
	// de zon, twee keer per seconde); een hof in de schaduw kaatst nog een beetje (hemel + zonnige overkant): 0,1
	BounceTraceTimer -= DeltaTime;
	const bool bTrace = BounceTraceTimer <= 0.f;
	if (bTrace)
	{
		BounceTraceTimer = 0.5f;
	}
	FCollisionQueryParams Params(SCENE_QUERY_STAT(EWBounce), false);
	for (FEWBounceLight& B : BounceLights)
	{
		ULocalLightComponent* L = B.Light.Get();
		if (!L)
		{
			continue;
		}
		if (bTrace && SinEl > 0.f && !LastSunDir.IsNearlyZero())
		{
			int32 Lit = 0;
			for (const FVector& P : B.FloorPoints)
			{
				Lit += World->LineTraceTestByChannel(P, P + LastSunDir * 60000.f, ECC_Visibility, Params) ? 0 : 1;
			}
			B.Lit = B.FloorPoints.Num() > 0 ? float(Lit) / B.FloorPoints.Num() : 1.f;
		}
		if (bTrace && CVarEWKaatsDebug.GetValueOnGameThread() > 0)
		{
			UE_LOG(LogEWTimeWeather, Display, TEXT("[EW] kaats: %s lit %.2f basis %.0f sterkte %.0f temp %.0f zon %.1f gr, vloer z %.0f..%.0f"),
				L->GetOwner() ? *L->GetOwner()->GetActorNameOrLabel() : TEXT("?"), B.Lit, B.Base, L->Intensity, L->Temperature,
				SunElevationDeg, B.FloorPoints.Num() ? B.FloorPoints[0].Z : 0.f, B.FloorPoints.Num() ? B.FloorPoints.Last().Z : 0.f);
		}
		const float Scale = SinEl <= 0.f ? 0.f
			: FMath::RoundToFloat(SunFrac * FMath::Pow(SinEl, CVarEWKaatsExp.GetValueOnGameThread()) * FMath::Lerp(0.1f, 1.f, B.Lit) * 100.f) / 100.f;
		if (FMath::Abs(Scale - B.LastScale) < 0.01f)
		{
			continue;
		}
		B.LastScale = Scale;
		L->SetIntensity(B.Base * Scale);
		// v04c5: kaatslicht = zonlicht via de grond, dus dezelfde kleurtemperatuur als de zon (bij lage zon goudgeel;
		// met een vaste lampkleur bleven de bogen om 16.40-17.30 blauwig naast de gouden gevels)
		if (SC && SC->bUseTemperature)
		{
			if (!L->bUseTemperature)
			{
				L->SetUseTemperature(true);
			}
			// v11 (oordeel v10 L5): met een vaste lampkleur was de N-vleugel 's middags te warm of om 17.30 te koel
			const float KaatsK = FMath::Max(1500.f, SC->Temperature - CVarEWKaatsWarmK.GetValueOnGameThread() * (1.f - FMath::Clamp(SinEl, 0.f, 1.f)));
			if (FMath::Abs(L->Temperature - KaatsK) > 20.f)
			{
				L->SetTemperature(KaatsK);
			}
		}
		L->SetVisibility(Scale > 0.f);
	}
}

void UEWTimeWeatherSubsystem::ApplyExposure()
{
	APostProcessVolume* PP = PostProcess.Get();
	if (!PP)
	{
		return;
	}
	// Automatische belichting (histogram) binnen grenzen: EV100 -3..16. De ondergrens houdt nachten bewust donker:
	// maanlicht zou 'juist' rond EV100 -6 belicht worden, wij stoppen op -3 (ongeveer 3 stops te donker, wel speelbaar;
	// bij EV100 1 was het beeld zwart). Bewolking iets compenseren.
	FPostProcessSettings& S = PP->Settings;
	S.bOverride_AutoExposureMethod = true;      S.AutoExposureMethod = EAutoExposureMethod::AEM_Histogram;
	// Overdag mag het oog verder openen (2026-11-27, feedback 10/11 "het is nog te donker in de huizen": binnen bleef het
	// beeld op -1,5 hangen, bijna zwart). 's Nachts blijft de ondergrens -1,5 (donkere nachten); overdag (Daglicht -> 1)
	// ew.ExposureMinEVDag (-3: A/B -1,5/-3/-4/-5 in een huis zonder ramen aan de zonkant: 39/56/66/73, -3 natuurlijk).
	const float DayW = FMath::Clamp((Daylight - 0.2f) / 0.6f, 0.f, 1.f);
	S.bOverride_AutoExposureMinBrightness = true;
	S.AutoExposureMinBrightness = FMath::Lerp(CVarEWExposureMinEV.GetValueOnGameThread() + NightEV, CVarEWExposureMinEVDay.GetValueOnGameThread(), DayW);
	S.bOverride_AutoExposureMaxBrightness = true; S.AutoExposureMaxBrightness = 16.0f;
	S.bOverride_HistogramLogMin = true;         S.HistogramLogMin = -8.f;
	S.bOverride_HistogramLogMax = true;         S.HistogramLogMax = 18.f;
	// 3,5 (2026-11-27): met 2 was het beeld 7 s na binnenkomen nog zwart, pas na ~20 s goed (feedback 11 "te donker in de huizen")
	S.bOverride_AutoExposureSpeedUp = true;     S.AutoExposureSpeedUp = 3.5f;
	S.bOverride_AutoExposureSpeedDown = true;   S.AutoExposureSpeedDown = 1.5f;
	S.bOverride_BloomIntensity = true;          S.BloomIntensity = CVarEWBloomIntensity.GetValueOnGameThread();
	// binnen bij een dichte deur en een klein raam kwam er in Lumen bijna geen licht (helderheid 5, ook met EV -5;
	// feedback 2026-11-27 (11)): een beetje hemellicht 'lekt' binnen (Lumen Skylight Leaking), warm getint
	S.bOverride_LumenSkylightLeaking = true;     S.LumenSkylightLeaking = SkyLeak >= 0.f ? SkyLeak : CVarEWSkyLeak.GetValueOnGameThread();
	S.bOverride_LumenSkylightLeakingTint = true; S.LumenSkylightLeakingTint = FLinearColor(1.f, 0.85f, 0.7f);
	S.bOverride_BloomThreshold = true;          S.BloomThreshold = CVarEWBloomThreshold.GetValueOnGameThread();
	S.bOverride_LensFlareIntensity = true;      S.LensFlareIntensity = CVarEWLensFlare.GetValueOnGameThread();
	S.bOverride_LocalExposureHighlightContrastScale = true; S.LocalExposureHighlightContrastScale = CVarEWLocalExposureHighlight.GetValueOnGameThread();
	S.bOverride_LocalExposureShadowContrastScale = true;    S.LocalExposureShadowContrastScale =
		FMath::Lerp(CVarEWLocalExposureShadow.GetValueOnGameThread(),
			LocalExposureShadowDay >= 0.f ? LocalExposureShadowDay : CVarEWLocalExposureShadowDay.GetValueOnGameThread(), DayW);

	// Nachtzicht: tussen -4 en -12 graden zonnestand verdwijnt de kleur grotendeels en krijgt het beeld een lichte
	// blauwe zweem (zoals het oog in maanlicht ziet), in plaats van 'dag met minder licht'.
	const float Night = FMath::Clamp((-SunElevationDeg - 4.f) / 8.f, 0.f, 1.f);
	// < 0: somberder bij slecht weer, maar alleen overdag: 's nachts haalt de bewolking het maanlicht al weg, en de extra
	// -1,2 (regen) / -1,6 (storm) bovenop de nachtgrens maakte straten zonder fakkel pikzwart (2026-11-25, "Regennacht pikzwart")
	S.bOverride_AutoExposureBias = true;        S.AutoExposureBias = (Current.ExposureOffset + MapExposureBias * DayW) * (1.f - Night);
	// schemering: driehoek van +3 tot -11 graden met de piek bij -4 (eerste proef +3..-9 liet zon -6,5 nog roze); de
	// sterkste van schemering en nachtzicht geldt
	const float Twi = FMath::Clamp(1.f - FMath::Abs(SunElevationDeg + 4.f) / 7.f, 0.f, 1.f);
	const float Sat = FMath::Min(FMath::Lerp(1.f, TwilightSaturation >= 0.f ? TwilightSaturation : CVarEWTwilightSaturation.GetValueOnGameThread(), Twi),
		FMath::Lerp(1.f, CVarEWNightSaturation.GetValueOnGameThread(), Night));
	const float Dm = (TwilightDemagenta >= 0.f ? TwilightDemagenta : CVarEWTwilightDemagenta.GetValueOnGameThread()) * Twi;
	// nachtzicht alleen in schaduwen en middentonen: heldere delen (vuur, kaarsen, maan op water) houden hun kleur,
	// zoals het oog dichtbij een vlam weer kleur ziet (anders worden vlammen en vuurlicht bleek-roze)
	const FVector4 NightGain(FMath::Lerp(1.f, 1.f - 0.12f * NightCool, Night) - Dm, FMath::Lerp(1.f, 1.f - 0.05f * NightCool, Night) + 0.5f * Dm,
		FMath::Lerp(1.f, 1.f + 0.12f * NightCool, Night) - 0.5f * Dm, 1.f);
	// licht v04c7: droge stoflucht dempt de kleuren (karavaanland refs: zonnige leem verz. 0,28-0,38); per kaart, 1 = Hadem
	S.bOverride_ColorSaturation = true;          S.ColorSaturation = FVector4(DaySaturation, DaySaturation, DaySaturation, 1.f);
	S.bOverride_ColorSaturationShadows = true;   S.ColorSaturationShadows = FVector4(Sat, Sat, Sat, 1.f);
	S.bOverride_ColorSaturationMidtones = true;  S.ColorSaturationMidtones = FVector4(Sat, Sat, Sat, 1.f);
	S.bOverride_ColorSaturationHighlights = true; S.ColorSaturationHighlights = FVector4(1.f, 1.f, 1.f, 1.f);
	S.bOverride_ColorGain = true;                S.ColorGain = FVector4(1.f, 1.f, 1.f, 1.f);
	S.bOverride_ColorGainShadows = true;         S.ColorGainShadows = NightGain;
	// middentonen maar 40 % van het blauwe nachtfilter: vuurlicht valt in de middentonen en werd anders roze (verfijnronde 3)
	S.bOverride_ColorGainMidtones = true;        S.ColorGainMidtones = FMath::Lerp(FVector4(1.f, 1.f, 1.f, 1.f), NightGain, 0.4f);
	S.bOverride_ColorCorrectionHighlightsMin = true; S.ColorCorrectionHighlightsMin = 0.25f;
}

void UEWTimeWeatherSubsystem::ApplyWind(float DeltaTime)
{
	UWorld* World = GetWorld();
	static UClass* WindClass = FindObject<UClass>(nullptr, TEXT("/Script/DynamicWind.DynamicWindSubsystem"));
	if (!World || !WindClass)
	{
		return;
	}
	UObject* WindSys = World->GetSubsystemBase(WindClass);
	static UFunction* UpdateFunc = WindClass->FindFunctionByName(TEXT("UpdateWindParameters"));
	if (!WindSys || !UpdateFunc)
	{
		return;
	}
	// Schokkerige bomen (feedback 2026-11-07, "boom beweegt 1 beeld per seconde"): de DynamicWind-shader rekent de fase
	// als Time * WindSpeed (DynamicWindEval.usf: FlowSpeed, GustSpeed * Time), niet als opgetelde fase. Elke verandering
	// van WindSpeed laat dus alle bomen verspringen, en meer naarmate de wereld langer draait (Time). Voorheen zetten we
	// elke 0,25 s een snelheid met vlagen erin, op de spelklok (bij tempo 30 trilde de vlaag ~5x per seconde en werd
	// hij op 4 Hz bemonsterd) -> 4x per seconde een sprong. Nu:
	// - snelheid alleen die van het doelweer: verandert alleen bij een weerwissel (dan een keer een sprong);
	// - vlagen alleen in de amplitude (vermenigvuldigt de uitslag, geen fase) op wereldtijd (los van het tempo);
	// - elke frame doorgeven (een render-commando met een struct), zodat ook de amplitude vloeiend verloopt.
	const float Speed = To.WindSpeed;
	const float T = World->GetTimeSeconds();
	const float Gust = 1.f + 0.25f * FMath::Sin(T * 0.37f) + 0.15f * FMath::Sin(T * 1.13f + 1.7f);
	FDynamicWindParameters P;
	P.WindDirection = Current.WindDirection;
	P.WindSpeed = Speed;
	// de overgang tussen twee weertypes zit in de amplitude (Current loopt vloeiend van From naar To)
	P.WindAmplitude = Current.WindAmplitude * Gust * (Speed > 0.f ? FMath::Clamp(Current.WindSpeed / Speed, 0.25f, 4.f) : 1.f);
	struct { FDynamicWindParameters Parameters; } Args{P};
	WindSys->ProcessEvent(UpdateFunc, &Args);
}

void UEWTimeWeatherSubsystem::LoadWeatherAssets()
{
	UWorld* World = GetWorld();
	WeatherMPC = LoadObject<UMaterialParameterCollection>(nullptr, EWWeatherAssets::MPC);
	PackageMPC = LoadObject<UMaterialParameterCollection>(nullptr, EWWeatherAssets::GeneralMPC, nullptr, LOAD_Quiet | LOAD_NoWarn);
	RainSystem = LoadObject<UNiagaraSystem>(nullptr, EWWeatherAssets::RainNS, nullptr, LOAD_Quiet | LOAD_NoWarn);
	UStaticMesh* Mesh = LoadObject<UStaticMesh>(nullptr, EWWeatherAssets::Shell);
	UMaterialInterface* NearMat = LoadObject<UMaterialInterface>(nullptr, EWWeatherAssets::Near);
	UMaterialInterface* FarMat = LoadObject<UMaterialInterface>(nullptr, EWWeatherAssets::Far);
	if (World && Mesh && NearMat && FarMat)
	{
		// regenkoker: twee open cilinders om de camera met een doorschijnend strepenmateriaal
		FActorSpawnParameters P;
		P.ObjectFlags |= RF_Transient;
		RainActor = World->SpawnActor<AActor>(AActor::StaticClass(), FTransform::Identity, P);
		USceneComponent* Root = NewObject<USceneComponent>(RainActor, TEXT("Root"));
		Root->SetMobility(EComponentMobility::Movable);
		RainActor->SetRootComponent(Root);
		Root->RegisterComponent();
		const FBoxSphereBounds B = Mesh->GetBounds();   // engine-cilinder: 100 x 100 cm
		auto MakeShell = [&](const TCHAR* Name, UMaterialInterface* Mat, float RadiusCm, float HeightCm)
		{
			UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(RainActor, Name);
			C->SetMobility(EComponentMobility::Movable);
			C->SetStaticMesh(Mesh);
			C->SetMaterial(0, Mat);
			C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
			C->SetGenerateOverlapEvents(false);
			C->SetCastShadow(false);
			C->bReceivesDecals = false;
			C->bAffectDistanceFieldLighting = false;
			C->bAffectDynamicIndirectLighting = false;
			C->bVisibleInReflectionCaptures = false;
			C->bVisibleInRealTimeSkyCaptures = false;
			C->bVisibleInRayTracing = false;
			const FVector Scale(RadiusCm / B.BoxExtent.X, RadiusCm / B.BoxExtent.Y, 0.5f * HeightCm / B.BoxExtent.Z);
			C->SetRelativeScale3D(Scale);
			C->SetRelativeLocation(-B.Origin * Scale);      // midden van de koker op de camera
			C->SetupAttachment(Root);
			C->RegisterComponent();
			C->SetVisibility(false);
			return C;
		};
		RainNear = MakeShell(TEXT("RegenDichtbij"), NearMat, 300.f, 2000.f);
		RainFar = MakeShell(TEXT("RegenVer"), FarMat, 900.f, 3000.f);
	}
	UE_LOG(LogEWTimeWeather, Display, TEXT("[EW] weer-assets: MPC %s, regenkoker %s, Niagara-regen %s, GeneralMPC %s"),
		WeatherMPC ? TEXT("ja") : TEXT("NEE (setup_weather_assets.py)"), RainActor ? TEXT("ja") : TEXT("NEE"),
		RainSystem ? TEXT("ja") : TEXT("nee (Import-WeatherSystem.ps1)"), PackageMPC ? TEXT("ja") : TEXT("nee"));
}

void UEWTimeWeatherSubsystem::ApplySurfaces(float DeltaTime)
{
	const float Dt = DeltaTime * FMath::Max(TimeScale, 1.f);   // spelseconden (ook bij stilstaande tijd)
	if (Current.Rain > 0.05f)
	{
		// nat in ~15 spelminuten bij flinke regen; motregen maakt minder nat (plafond 0,35..1)
		const float Cap = 0.35f + 0.65f * Current.Rain;
		Wetness = FMath::Min(Wetness + Dt * Current.Rain / 900.f, FMath::Max(Wetness, Cap));
	}
	else
	{
		// opdrogen: ~3 speluren bewolkt, ~1,3 uur in volle zon; in mist en 's nachts veel trager
		const float SunDry = FMath::Clamp(SunElevationDeg / 30.f, 0.f, 1.f) * Current.SunScale;
		const float Air = Current.FogDensity > 0.1f ? 0.2f : 1.f;
		Wetness = FMath::Max(Wetness - Dt * (0.33f + 2.f * SunDry) * Air / 10800.f, 0.f);
	}
	Daylight = FMath::Lerp(0.06f, 1.f, FMath::Clamp((SunElevationDeg + 6.f) / 16.f, 0.f, 1.f)) * FMath::Lerp(1.f, 0.7f, Current.CloudCoverage);
	UWorld* World = GetWorld();
	if (UMaterialParameterCollectionInstance* P = (WeatherMPC && World) ? World->GetParameterCollectionInstance(WeatherMPC) : nullptr)
	{
		P->SetScalarParameterValue(TEXT("Nat"), Wetness);
		P->SetScalarParameterValue(TEXT("Regen"), Current.Rain);
		// wind 0..1 (storm = 28 m/s) voor wapperend doek (M_EW_Surface "Wapperen", 2026-11-25)
		P->SetScalarParameterValue(TEXT("Wind"), FMath::Clamp(Current.WindSpeed / 28.f, 0.f, 1.f));
		P->SetScalarParameterValue(TEXT("Daglicht"), Daylight);
	}
	if (UMaterialParameterCollectionInstance* P = (PackageMPC && World) ? World->GetParameterCollectionInstance(PackageMPC) : nullptr)
	{
		P->SetScalarParameterValue(TEXT("Humidity"), Wetness);
	}
}

void UEWTimeWeatherSubsystem::ApplyRain()
{
	if (!RainActor || !RainNear || !RainFar)
	{
		return;
	}
	const bool bVisible = Current.Rain > 0.01f;
	APlayerController* PC = GetWorld() ? GetWorld()->GetFirstPlayerController() : nullptr;
	const FVector CamLoc = (PC && PC->PlayerCameraManager) ? PC->PlayerCameraManager->GetCameraLocation() : FVector::ZeroVector;

	// Niagara-regen (pakket van de gebruiker): echte druppels rond de camera; de koker blijft alleen als verre laag
	const bool bParticles = RainSystem != nullptr && CVarEWRainParticles.GetValueOnGameThread();
	if (bParticles)
	{
		if (bVisible && !RainParticles && PC)
		{
			RainParticles = UNiagaraFunctionLibrary::SpawnSystemAtLocation(GetWorld(), RainSystem, CamLoc, FRotator::ZeroRotator,
				FVector(1.f), false, true, ENCPoolMethod::None, false);
		}
		if (RainParticles)
		{
			if (bVisible)
			{
				// schuin vallen met de wind: zelfde valrichting als de regenkoker; het systeem staat bovenwinds zodat de
				// druppels schuin naar de camera toe vallen (werkt als het emitter in lokale ruimte rekent)
				const float LeanP = FMath::Min(Current.WindSpeed * 0.25f, 5.6f);
				const FVector FallP = (FVector(Current.WindDirection.X, Current.WindDirection.Y, 0.f).GetSafeNormal() * LeanP + FVector(0.f, 0.f, -8.f)).GetSafeNormal();
				const float Height = CVarEWRainHeight.GetValueOnGameThread();
				RainParticles->SetWorldLocationAndRotation(CamLoc - FallP * Height, FRotationMatrix::MakeFromZ(-FallP).Rotator());
				// overdekt (dak, luifel, poort): recht omhoog vanaf de camera iets geraakt? dan bijna geen druppels rond de
				// camera (de verre laag blijft). Zacht overvloeien, en niet elke frame tracen.
				RoofCheckTimer -= GetWorld()->GetDeltaSeconds();
				if (RoofCheckTimer <= 0.f)
				{
					RoofCheckTimer = 0.2f;
					FCollisionQueryParams Q(SCENE_QUERY_STAT(EWRainRoof), false, PC->GetPawn());
					FHitResult Hit;
					const bool bWasCovered = bCovered;
					const bool bWasEnclosed = bEnclosed;
					bCovered = GetWorld()->LineTraceSingleByChannel(Hit, CamLoc, CamLoc + FVector(0.f, 0.f, 3000.f), ECC_Visibility, Q);
					// binnen (feedback 8-11-2026: het regende in de holle toren): ook 2,5 m rondom een dak. Onder een luifel of
					// in een poort is dat niet zo; daar blijft 10% van de druppels (de open lucht ernaast blijft zichtbaar nat).
					bEnclosed = bCovered;
					for (int32 i = 0; i < 4 && bEnclosed; ++i)
					{
						// eerst opzij: staat daar een muur, dan is die kant dicht; anders daar recht omhoog naar een dak zoeken
						const FVector Side = CamLoc + FRotator(0.f, 90.f * i, 0.f).Vector() * 250.f;
						FHitResult SideHit;
						bEnclosed = GetWorld()->LineTraceSingleByChannel(SideHit, CamLoc, Side, ECC_Visibility, Q)
							|| GetWorld()->LineTraceSingleByChannel(SideHit, Side, Side + FVector(0.f, 0.f, 3000.f), ECC_Visibility, Q);
					}
					if (bCovered != bWasCovered || bEnclosed != bWasEnclosed)
					{
						UE_LOG(LogEWTimeWeather, Display, TEXT("[EW] regen: %s (camera %s%s)"),
							bEnclosed ? TEXT("binnen") : (bCovered ? TEXT("overdekt") : TEXT("open lucht")),
							*CamLoc.ToCompactString(), bCovered ? *FString::Printf(TEXT(", dak %s"), *GetNameSafe(Hit.GetActor())) : TEXT(""));
					}
				}
				RoofCover = FMath::FInterpTo(RoofCover, bEnclosed ? 1.f : (bCovered ? 0.9f : 0.f), GetWorld()->GetDeltaSeconds(), 3.f);
				RainParticles->SetVariableFloat(FName(TEXT("SpawnRateMultiplyer")),
					Current.Rain / 0.8f * CVarEWRainDensity.GetValueOnGameThread() * (1.f - RoofCover));   // Regen = 1x, Storm = 1,25x
				if (!RainParticles->IsActive())
				{
					RainParticles->Activate(true);
				}
			}
			else if (RainParticles->IsActive())
			{
				RainParticles->Deactivate();   // vallende druppels lopen nog uit
			}
		}
	}
	RainNear->SetVisibility(bVisible && !bParticles && RoofCover < 0.95f);
	// binnen (dicht dak + muren rondom, zie RoofCover) ook de verre laag weg: de cilinders rond de camera tekenden zich dwars
	// door de muren heen (2026-11-25, regen in een boerderij); onder een luifel of in een poort blijft hij zichtbaar
	RainFar->SetVisibility(bVisible && CVarEWRainShell.GetValueOnGameThread() && RoofCover < 0.95f);
	if (!bVisible || !PC || !PC->PlayerCameraManager)
	{
		return;
	}
	// valsnelheid ~8 m/s; wind blaast schuin (hoogstens ~35 graden)
	const float Lean = FMath::Min(Current.WindSpeed * 0.25f, 5.6f);
	const FVector Fall = (FVector(Current.WindDirection.X, Current.WindDirection.Y, 0.f).GetSafeNormal() * Lean + FVector(0.f, 0.f, -8.f)).GetSafeNormal();
	RainActor->SetActorLocationAndRotation(PC->PlayerCameraManager->GetCameraLocation(), FRotationMatrix::MakeFromZ(-Fall).Rotator());
}

void UEWTimeWeatherSubsystem::HandleDebugKeys()
{
	// Tijd en weer bedienen zonder console (gebruiker 2026-11-04). Later vervangen door rusten/wachten in het spel.
	APlayerController* PC = GetWorld() ? GetWorld()->GetFirstPlayerController() : nullptr;
	// eerste seconden overslaan: bij het starten gaven alle toetsen eenmalig 'net ingedrukt' (2026-11-04)
	if (!PC || !CVarEWTimeKeys.GetValueOnGameThread() || GameClock < 2.0)
	{
		return;
	}
	if (PC->WasInputKeyJustPressed(EKeys::PageUp))
	{
		SetTimeOfDay(TimeOfDay + 1.f);
		ShowStatus(TEXT("+1 uur"));
	}
	else if (PC->WasInputKeyJustPressed(EKeys::PageDown))
	{
		SetTimeOfDay(TimeOfDay + 23.f);
		ShowStatus(TEXT("-1 uur"));
	}
	else if (PC->WasInputKeyJustPressed(EKeys::Home))
	{
		const EEWWeather Next = static_cast<EEWWeather>((static_cast<uint8>(TargetWeather) + 1) % (static_cast<uint8>(EEWWeather::Storm) + 1));
		SetAutoWeather(false);
		SetWeather(Next, 8.f);
		ShowStatus(TEXT("weer gewisseld (8 s overgang)"));
	}
	else if (PC->WasInputKeyJustPressed(EKeys::End))
	{
		SetTimeScale(TimeScale > 30.f ? 30.f : 900.f);
		ShowStatus(TimeScale > 30.f ? TEXT("tijd snel (1 uur per 4 s)") : TEXT("tijd normaal (dag = 48 min)"));
	}
}

void UEWTimeWeatherSubsystem::ShowStatus(const FString& What) const
{
	static const TCHAR* Names[] = {TEXT("Helder"), TEXT("Bewolkt"), TEXT("Mist"), TEXT("Regen"), TEXT("Storm")};
	const FString Line = FString::Printf(TEXT("%s  |  %02d:%02d  |  %s  |  PgUp/PgDn uur, Home weer, End snel"), *What,
		static_cast<int32>(TimeOfDay), static_cast<int32>(FMath::Fmod(TimeOfDay, 1.f) * 60.f), Names[static_cast<int32>(TargetWeather)]);
	if (GEngine)
	{
		GEngine->AddOnScreenDebugMessage(0x45570001, 4.f, FColor(255, 230, 160), Line);
	}
	UE_LOG(LogEWTimeWeather, Display, TEXT("[EW] %s"), *Line);
}

void UEWTimeWeatherSubsystem::DebugCloudParam(FName Name, float Value)
{
	bFreezeClouds = true;   // het weer laat het wolkenmateriaal nu met rust
	if (CloudMID)
	{
		CloudMID->SetScalarParameterValue(Name, Value);
		UE_LOG(LogEWTimeWeather, Display, TEXT("[EW] wolkenmateriaal: %s = %.3f"), *Name.ToString(), Value);
	}
}

const TCHAR* UEWTimeWeatherSubsystem::WeekdayName(int32 Weekday)
{
	static const TCHAR* Days[] = {TEXT("zondag"), TEXT("maandag"), TEXT("dinsdag"), TEXT("woensdag"), TEXT("donderdag"),
		TEXT("vrijdag"), TEXT("zaterdag")};
	return Days[((Weekday % 7) + 7) % 7];
}

FString UEWTimeWeatherSubsystem::Describe() const
{
	static const TCHAR* Names[] = {TEXT("Helder"), TEXT("Bewolkt"), TEXT("Mist"), TEXT("Regen"), TEXT("Storm")};
	// controle: wat het windsysteem echt gebruikt en wat er in het wolkenmateriaal staat
	float Blended = -1.f;
	static UClass* WindClass = FindObject<UClass>(nullptr, TEXT("/Script/DynamicWind.DynamicWindSubsystem"));
	if (UObject* WindSys = (WindClass && GetWorld()) ? GetWorld()->GetSubsystemBase(WindClass) : nullptr)
	{
		if (UFunction* F = WindClass->FindFunctionByName(TEXT("GetBlendedWindAmplitude")))
		{
			struct { float ReturnValue = -1.f; } R;
			WindSys->ProcessEvent(F, &R);
			Blended = R.ReturnValue;
		}
	}
	float Coverage = -99.f;
	if (CloudMID)
	{
		CloudMID->GetScalarParameterValue(FName(TEXT("Cloud_GlobalCoverage")), Coverage);
	}
	return FString::Printf(TEXT("dag %d (%s), %02d:%02d, zon %.1f graden hoog (azimut %.0f), weer %s (wolken %.2f -> materiaal %.2f, mist %.3f, wind %.0f/%.2f, cvar-override amplitude %.2f (-1 = geen, dan geldt onze wind)), tempo x%.0f"),
		DayOfYear, WeekdayName(GetWeekday()), static_cast<int32>(TimeOfDay), static_cast<int32>(FMath::Fmod(TimeOfDay, 1.f) * 60.f), SunElevationDeg, SunAzimuthDeg,
		Names[static_cast<int32>(TargetWeather)], Current.CloudCoverage, Coverage, Current.FogDensity, Current.WindSpeed, Current.WindAmplitude, Blended, TimeScale);
}

// ------------------------------------------------------------------------------------------------ commando's
namespace EWTimeWeatherCommands
{
	static UEWTimeWeatherSubsystem* Get(UWorld* World)
	{
		UEWTimeWeatherSubsystem* S = World ? World->GetSubsystem<UEWTimeWeatherSubsystem>() : nullptr;
		if (!S)
		{
			UE_LOG(LogEWTimeWeather, Warning, TEXT("[EW] tijd/weer: geen spelwereld"));
		}
		return S;
	}

	static FAutoConsoleCommandWithWorldAndArgs TimeCmd(TEXT("ew.Time"),
		TEXT("ew.Time <uur 0-24> [tempo]: zet de tijd (zonnetijd); tempo = spelseconden per seconde (30 = dag van 48 min, 0 = stil)"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			if (UEWTimeWeatherSubsystem* S = Get(World))
			{
				if (Args.Num() > 0) S->SetTimeOfDay(FCString::Atof(*Args[0]));
				if (Args.Num() > 1) S->SetTimeScale(FCString::Atof(*Args[1]));
				UE_LOG(LogEWTimeWeather, Display, TEXT("[EW] %s"), *S->Describe());
			}
		}));

	static FAutoConsoleCommandWithWorldAndArgs DayCmd(TEXT("ew.Day"), TEXT("ew.Day <1-365>: dag van het jaar (zonnestand en daglengte)"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			if (UEWTimeWeatherSubsystem* S = Get(World); S && Args.Num() > 0)
			{
				S->SetDayOfYear(FCString::Atoi(*Args[0]));
				UE_LOG(LogEWTimeWeather, Display, TEXT("[EW] %s"), *S->Describe());
			}
		}));

	static FAutoConsoleCommandWithWorldAndArgs WeekdayCmd(TEXT("ew.Weekday"),
		TEXT("ew.Weekday [zondag..zaterdag | 0-6 (0 = zondag)]: naar die dag in dezelfde week (bv. ew.Weekday zondag voor de schutters); zonder argument: welke dag het is"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			UEWTimeWeatherSubsystem* S = Get(World);
			if (!S)
			{
				return;
			}
			if (Args.Num() > 0)
			{
				int32 Want = INDEX_NONE;
				if (Args[0].IsNumeric())
				{
					Want = FCString::Atoi(*Args[0]) % 7;
				}
				for (int32 i = 0; i < 7 && Want == INDEX_NONE; ++i)
				{
					if (FString(UEWTimeWeatherSubsystem::WeekdayName(i)).StartsWith(Args[0], ESearchCase::IgnoreCase))
					{
						Want = i;
					}
				}
				if (Want == INDEX_NONE)
				{
					UE_LOG(LogEWTimeWeather, Warning, TEXT("[EW] onbekende dag '%s'"), *Args[0]);
					return;
				}
				int32 Day = S->GetDayOfYear() + (Want - S->GetWeekday());
				if (Day < 1) Day += 7;
				if (Day > 365) Day -= 7;
				S->SetDayOfYear(Day);
			}
			UE_LOG(LogEWTimeWeather, Display, TEXT("[EW] %s"), *S->Describe());
		}));

	static FAutoConsoleCommandWithWorldAndArgs WeatherCmd(TEXT("ew.Weather"),
		TEXT("ew.Weather <Helder|Bewolkt|Mist|Regen|Storm> [overgang_s=60] | ew.Weather auto [1|0]: weer zetten (zet wisselen uit) of vanzelf laten wisselen"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			UEWTimeWeatherSubsystem* S = Get(World);
			if (!S || Args.Num() == 0)
			{
				return;
			}
			if (Args[0].Equals(TEXT("auto"), ESearchCase::IgnoreCase))
			{
				S->SetAutoWeather(Args.Num() < 2 || FCString::Atoi(*Args[1]) != 0);
				UE_LOG(LogEWTimeWeather, Display, TEXT("[EW] weer wisselt vanzelf: %s"), S->IsAutoWeather() ? TEXT("aan") : TEXT("uit"));
				return;
			}
			const UEnum* Enum = StaticEnum<EEWWeather>();
			const int64 Value = Enum->GetValueByNameString(Args[0]);
			if (Value == INDEX_NONE)
			{
				UE_LOG(LogEWTimeWeather, Warning, TEXT("[EW] onbekend weer: %s"), *Args[0]);
				return;
			}
			S->SetAutoWeather(false);   // handmatig gekozen weer blijft staan
			S->SetWeather(static_cast<EEWWeather>(Value), Args.Num() > 1 ? FCString::Atof(*Args[1]) : 60.f);
			UE_LOG(LogEWTimeWeather, Display, TEXT("[EW] weer -> %s"), *Args[0]);
		}));

	static FAutoConsoleCommandWithWorldAndArgs CloudParamCmd(TEXT("ew.CloudParam"),
		TEXT("ew.CloudParam <parameter> <waarde>: zet een scalar van het wolkenmateriaal (afstellen; het weer overschrijft het weer met ew.Weather)"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			UEWTimeWeatherSubsystem* S = Get(World);
			if (S && Args.Num() > 1)
			{
				S->DebugCloudParam(FName(*Args[0]), FCString::Atof(*Args[1]));
			}
		}));

	static FAutoConsoleCommandWithWorldAndArgs WetCmd(TEXT("ew.Wet"), TEXT("ew.Wet <0..1>: natheid direct zetten (opnames)"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			UEWTimeWeatherSubsystem* S = Get(World);
			if (S && Args.Num() > 0)
			{
				S->DebugSetWetness(FCString::Atof(*Args[0]));
				UE_LOG(LogEWTimeWeather, Display, TEXT("[EW] natheid -> %.2f"), S->GetWetness());
			}
		}));

	static FAutoConsoleCommandWithWorld InfoCmd(TEXT("ew.TimeInfo"), TEXT("ew.TimeInfo: tijd, zonnestand en weer in het log"),
		FConsoleCommandWithWorldDelegate::CreateLambda([](UWorld* World)
		{
			if (UEWTimeWeatherSubsystem* S = Get(World))
			{
				UE_LOG(LogEWTimeWeather, Display, TEXT("[EW] %s"), *S->Describe());
			}
		}));
}
