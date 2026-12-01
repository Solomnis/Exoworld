#include "EWFeelingsComponent.h"

#include "EWDailyRoutineComponent.h"
#include "EWEconomySubsystem.h"
#include "EWPopulationSubsystem.h"
#include "EWSaveGame.h"
#include "EWSaveSubsystem.h"
#include "EWTimeWeatherSubsystem.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "ExoworldCore.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "Dom/JsonObject.h"
#include "EWSubtitleSubsystem.h"
#include "EWShopComponent.h"
#include "EWTalkComponent.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"

static TAutoConsoleVariable<bool> CVarEWNPCFeelWalk(TEXT("ew.NPCFeelWalk"), true,
	TEXT("Wandeltempo van NPC's volgt hun energy en stemming (+-8 %%)."));
static TAutoConsoleVariable<int32> CVarEWNPCChat(TEXT("ew.NPCChat"), 1,
	TEXT("Praatjes tussen NPC's die vlakbij elkaar op hun plek iets doen (0 = uit, 1 = aan, 2 = altijd, voor tests)."));
static TAutoConsoleVariable<bool> CVarEWNPCBarks(TEXT("ew.NPCBarks"), true,
	TEXT("NPC's zeggen soms een zinnetje naar hun gevoel als de speler langsloopt."));

namespace EWFeelLines
{
	TMap<FString, TArray<FString>> Lines;
	/** Zinnenbank (Config/EWZinnenBank.json, Tools/AI/npc_zinnenbank.py, 2026-11-26): sleutel -> beroep of _algemeen ->
	 *  zinnen, vooraf gemaakt door een taalmodel en nagekeken. */
	TMap<FString, TMap<FString, TArray<FString>>> Bank;
	/** Naam -> (basisstemming, Über-Ich, rustniveau). */
	TMap<FString, FVector> Personalities;
	/** Naamdelen van wie zelf brood bakt (boeren, bakker): de voorraad vult thuis aan, niet naar de kraam (2026-11-26). */
	TArray<FString> BakesOwn;
	bool bLoaded = false;
	/** Echte tijd van het laatste zinnetje in het hele dorp (niet iedereen tegelijk). */
	double LastAnyBark = -100.0;

	void Load()
	{
		bLoaded = true;
		Lines.Reset();
		FString Json;
		const FString Path = FPaths::Combine(FPaths::ProjectConfigDir(), TEXT("EWGevoelensZinnen.json"));
		TSharedPtr<FJsonObject> Root;
		if (!FFileHelper::LoadFileToString(Json, *Path) || !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Json), Root) || !Root.IsValid())
		{
			UE_LOG(LogExoworld, Warning, TEXT("[EW] gevoelens: %s niet gelezen"), *Path);
			return;
		}
		Personalities.Reset();
		const TSharedPtr<FJsonObject>* Pers = nullptr;
		if (Root->TryGetObjectField(TEXT("persoonlijkheid"), Pers))
		{
			for (const auto& Pair : (*Pers)->Values)
			{
				const FString Key(Pair.Key);
				const TArray<TSharedPtr<FJsonValue>>* Arr = nullptr;
				if (!Key.StartsWith(TEXT("_")) && Pair.Value->TryGetArray(Arr) && Arr->Num() == 3)
				{
					Personalities.Add(Key, FVector((*Arr)[0]->AsNumber(), (*Arr)[1]->AsNumber(), (*Arr)[2]->AsNumber()));
				}
			}
		}
		BakesOwn.Reset();
		Root->TryGetStringArrayField(TEXT("bakt_zelf"), BakesOwn);
		Lines.Reset();
		for (const TCHAR* Group : { TEXT("kwadranten"), TEXT("noden") })
		{
			const TSharedPtr<FJsonObject>* Obj = nullptr;
			if (!Root->TryGetObjectField(Group, Obj))
			{
				continue;
			}
			for (const auto& Pair : (*Obj)->Values)
			{
				TArray<FString>& Out = Lines.FindOrAdd(FString(Pair.Key));
				for (const TSharedPtr<FJsonValue>& V : Pair.Value->AsArray())
				{
					Out.Add(V->AsString());
				}
			}
		}
		Bank.Reset();
		int32 BankCount = 0;
		FString BankJson;
		TSharedPtr<FJsonObject> BankRoot;
		const TSharedPtr<FJsonObject>* BankLines = nullptr;
		if (FFileHelper::LoadFileToString(BankJson, *FPaths::Combine(FPaths::ProjectConfigDir(), TEXT("EWZinnenBank.json")))
			&& FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(BankJson), BankRoot) && BankRoot.IsValid()
			&& BankRoot->TryGetObjectField(TEXT("zinnen"), BankLines))
		{
			for (const auto& KeyPair : (*BankLines)->Values)
			{
				const TSharedPtr<FJsonObject>* Roles = nullptr;
				if (!KeyPair.Value->TryGetObject(Roles))
				{
					continue;
				}
				for (const auto& RolePair : (*Roles)->Values)
				{
					TArray<FString>& Out = Bank.FindOrAdd(FString(KeyPair.Key)).FindOrAdd(FString(RolePair.Key));
					for (const TSharedPtr<FJsonValue>& V : RolePair.Value->AsArray())
					{
						Out.Add(V->AsString());
						++BankCount;
					}
				}
			}
		}
		UE_LOG(LogExoworld, Display, TEXT("[EW] gevoelens: %d soorten zinnen, %d persoonlijkheden, zinnenbank %d zinnen"), Lines.Num(), Personalities.Num(), BankCount);
	}
}

// ---- groet naar het uur (2026-11-26: 's avonds zeiden NPC's nog "Goeiendag.") ----
static FString EWTimeGreeting(const UWorld* World, const FString& Line)
{
	TArray<FString> Words;
	Line.ParseIntoArrayWS(Words);
	const bool bDayGreeting = Words.Num() <= 3 && Line.Contains(TEXT("dag"));
	const UEWTimeWeatherSubsystem* TW = World ? World->GetSubsystem<UEWTimeWeatherSubsystem>() : nullptr;
	const TArray<FString>* Evening = EWFeelLines::Lines.Find(TEXT("groet_avond"));
	if (!bDayGreeting || !TW || TW->GetSunElevation() > -4.f || !Evening || Evening->IsEmpty())
	{
		return Line;
	}
	const bool bReply = Line.StartsWith(TEXT("Ook"));
	TArray<FString> Pick = Evening->FilterByPredicate([bReply](const FString& E) { return E.StartsWith(TEXT("Ook")) == bReply; });
	return Pick.Num() ? Pick[FMath::RandRange(0, Pick.Num() - 1)] : (*Evening)[0];
}

// ---- warmtebronnen buiten (2026-11-26, uit het gedachtenlogboek: "koud | buiten, geen vuur") ----
namespace EWWarmth
{
	/** Actors met de tag EW_Warmte (vuurkorf bij de poortwacht, voetstoof bij de kraam; setup_npcs.py). */
	static TArray<TWeakObjectPtr<AActor>> GSources;
	static TWeakObjectPtr<UWorld> GWorld;
	static double GFound = -1000.0;

	static bool Near(const AActor* Who, float Radius)
	{
		UWorld* World = Who ? Who->GetWorld() : nullptr;
		if (!World)
		{
			return false;
		}
		const double T = World->GetTimeSeconds();
		if (GWorld.Get() != World || T - GFound > 30.0 || T < GFound)
		{
			GWorld = World;
			GFound = T;
			GSources.Reset();
			for (TActorIterator<AActor> It(World); It; ++It)
			{
				if (It->ActorHasTag(TEXT("EW_Warmte")))
				{
					GSources.Add(*It);
				}
			}
		}
		const FVector P = Who->GetActorLocation();
		for (const TWeakObjectPtr<AActor>& A : GSources)
		{
			if (A.IsValid() && FVector::DistSquared2D(A->GetActorLocation(), P) < FMath::Square(Radius)
				&& FMath::Abs(A->GetActorLocation().Z - P.Z) < 250.0)
			{
				return true;
			}
		}
		return false;
	}
}

// ---- gedachtenlogboek (2026-11-26) ----
namespace EWThoughts
{
	/** "behoefte | wat ontbreekt" -> aantal; wie het dacht (laatste paar namen). Bewaard in Saved/EWGedachten.json. */
	struct FEntry
	{
		int32 Count = 0;
		TArray<FString> Who;
	};
	static TMap<FString, FEntry> GThoughtLog;
	static bool GLoaded = false;
	static double GLastWrite = 0.0;

	static FString FilePath()
	{
		return FPaths::ProjectSavedDir() / TEXT("EWGedachten.json");
	}

	static void Load()
	{
		GLoaded = true;
		FString Text;
		TSharedPtr<FJsonObject> Root;
		if (!FFileHelper::LoadFileToString(Text, *FilePath()) || !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), Root) || !Root)
		{
			return;
		}
		for (const TPair<FString, TSharedPtr<FJsonValue>>& P : Root->Values)
		{
			const TSharedPtr<FJsonObject>* O = nullptr;
			if (P.Value->TryGetObject(O) && O)
			{
				FEntry& E = GThoughtLog.FindOrAdd(FString(P.Key));
				E.Count = static_cast<int32>((*O)->GetNumberField(TEXT("aantal")));
				(*O)->TryGetStringArrayField(TEXT("wie"), E.Who);
			}
		}
	}

	static void Save()
	{
		TSharedRef<FJsonObject> Root = MakeShared<FJsonObject>();
		for (const TPair<FString, FEntry>& P : GThoughtLog)
		{
			TSharedRef<FJsonObject> O = MakeShared<FJsonObject>();
			O->SetNumberField(TEXT("aantal"), P.Value.Count);
			TArray<TSharedPtr<FJsonValue>> Who;
			for (const FString& W : P.Value.Who)
			{
				Who.Add(MakeShared<FJsonValueString>(W));
			}
			O->SetArrayField(TEXT("wie"), Who);
			Root->SetObjectField(FString(P.Key), O);
		}
		FString Text;
		FJsonSerializer::Serialize(Root, TJsonWriterFactory<>::Create(&Text));
		FFileHelper::SaveStringToFile(Text, *FilePath(), FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
	}
}

void UEWFeelingsComponent::AddThought(const FString& Need, const FString& Missing)
{
	if (bSimulating || !GetWorld() || !GetWorld()->IsGameWorld())
	{
		return;
	}
	if (!EWThoughts::GLoaded)
	{
		EWThoughts::Load();
	}
	const FString Key = Need + TEXT(" | ") + Missing;
	EWThoughts::FEntry& E = EWThoughts::GThoughtLog.FindOrAdd(Key);
	++E.Count;
	// naam zoals boven de ondertitel (2026-11-26: de actornaam "BP_EW_NPC_C_UAID_..." zei niets)
	const FString Who = SpeakerName.IsEmpty() ? GetOwner()->GetName().Right(10) : SpeakerName.ToString();
	E.Who.Remove(Who);
	E.Who.Add(Who);
	if (E.Who.Num() > 5)
	{
		E.Who.RemoveAt(0);
	}
	UE_LOG(LogExoworld, Display, TEXT("[EW] gedachte %s: %s (%d keer)"), *Who, *Key, E.Count);
	const double Now = FPlatformTime::Seconds();
	if (Now - EWThoughts::GLastWrite > 5.0)
	{
		EWThoughts::GLastWrite = Now;
		EWThoughts::Save();
	}
}

static FAutoConsoleCommand GEWThoughtsCommand(TEXT("ew.NPCThoughts"),
	TEXT("ew.NPCThoughts - gedachtenlogboek: behoeftes die NPC's niet konden vervullen (meest genoemd eerst); schrijft Saved/EWGedachten.json."),
	FConsoleCommandDelegate::CreateLambda([]()
	{
		if (!EWThoughts::GLoaded)
		{
			EWThoughts::Load();
		}
		TArray<TPair<FString, EWThoughts::FEntry>> Sorted = EWThoughts::GThoughtLog.Array();
		Sorted.Sort([](const TPair<FString, EWThoughts::FEntry>& A, const TPair<FString, EWThoughts::FEntry>& B)
		{
			return A.Value.Count > B.Value.Count;
		});
		for (const TPair<FString, EWThoughts::FEntry>& P : Sorted)
		{
			UE_LOG(LogExoworld, Display, TEXT("[EW] gedachten %4d x %s (o.a. %s)"), P.Value.Count, *P.Key, *FString::Join(P.Value.Who, TEXT(", ")));
		}
		UE_LOG(LogExoworld, Display, TEXT("[EW] gedachten: %d soorten"), Sorted.Num());
		EWThoughts::Save();
	}));

static FAutoConsoleCommand GEWReloadFeelLinesCommand(TEXT("ew.ReloadGevoelensZinnen"),
	TEXT("Leest Config/EWGevoelensZinnen.json opnieuw in."), FConsoleCommandDelegate::CreateLambda([]() { EWFeelLines::Load(); }));

namespace
{
	FEWFeelingActivity MakeAct(const TCHAR* Name, EEWNeed Need)
	{
		FEWFeelingActivity A;
		A.Activity = FName(Name);
		A.Need = Need;
		return A;
	}

	/** Deel van het verschil dat na Dt uur weg is, als per uur Rate van het verschil verdwijnt. */
	float Approach(float Rate, float Dt)
	{
		return 1.f - FMath::Pow(1.f - FMath::Clamp(Rate, 0.f, 1.f), Dt);
	}

	const TCHAR* NeedName(EEWNeed Need)
	{
		switch (Need)
		{
		case EEWNeed::Fullness: return TEXT("fullness");
		case EEWNeed::NeedEnergy: return TEXT("energy");
		case EEWNeed::Wonder: return TEXT("wonder");
		case EEWNeed::Joy: return TEXT("joy");
		case EEWNeed::NeedCalm: return TEXT("calm");
		default: return TEXT("-");
		}
	}
}

UEWFeelingsComponent::UEWFeelingsComponent()
{
	PrimaryComponentTick.bCanEverTick = true;
	PrimaryComponentTick.TickInterval = 1.f;

	// Startwaarden per activiteit uit het dagritme (GEVOELENS_NPC.md §3.1); per speluur, *OnStart eenmalig.
	auto Add = [this](FEWFeelingActivity A) { Activities.Add(A); return &Activities.Last(); };
	{
		FEWFeelingActivity* A = Add(MakeAct(TEXT("Slapen"), EEWNeed::NeedEnergy));
		A->Rest = 0.12f; A->bSleep = true; A->bIndoors = true; A->BaseReward = 0.1f;
	}
	{
		// thuis = ook ontbijt of avondeten (de meeste dagritmes hebben maar één of geen eetstop; test 2026-11-25: om 23 uur
		// gemiddeld honger 0,08)
		FEWFeelingActivity* A = Add(MakeAct(TEXT("Thuis"), EEWNeed::NeedCalm));
		A->HungerOnStart = 0.3f; A->Rest = 0.02f; A->Calm = 0.05f; A->bIndoors = true; A->BaseReward = 0.1f;
	}
	{
		FEWFeelingActivity* A = Add(MakeAct(TEXT("Eten"), EEWNeed::Fullness));
		A->HungerOnStart = 0.6f; A->Company = 0.05f; A->bIndoors = true; A->BaseReward = 0.3f;
	}
	{
		FEWFeelingActivity* A = Add(MakeAct(TEXT("Drinken"), EEWNeed::Joy));
		A->HungerOnStart = 0.15f; A->Company = 0.15f; A->bIndoors = true; A->BaseReward = 0.3f;
	}
	{
		FEWFeelingActivity* A = Add(MakeAct(TEXT("Praten"), EEWNeed::Joy));
		A->Company = 0.15f; A->BaseReward = 0.3f;
	}
	{
		FEWFeelingActivity* A = Add(MakeAct(TEXT("Rondhangen"), EEWNeed::Joy));
		A->Company = 0.05f; A->BaseReward = 0.1f;
	}
	for (const TCHAR* Name : { TEXT("Markt"), TEXT("Kopen") })
	{
		FEWFeelingActivity* A = Add(MakeAct(Name, EEWNeed::Wonder));
		A->Company = 0.1f; A->NewThings = 0.05f; A->BaseReward = 0.2f;
	}
	{
		FEWFeelingActivity* A = Add(MakeAct(TEXT("Verkopen"), EEWNeed::Joy));
		A->Company = 0.1f; A->Make = 0.05f; A->WorkReward = 0.3f;
	}
	// "Mis" (2026-12-01) = de zondagsmis: zelfde gevoel als "Kerk", maar geen openbare plek (BuildOptions), zodat niemand in zijn
	// vrije tijd naar het altaar loopt
	for (const TCHAR* Name : { TEXT("Kerk"), TEXT("Mis") })
	{
		FEWFeelingActivity* A = Add(MakeAct(Name, EEWNeed::NeedCalm));
		A->bDuty = true; A->CalmOnStart = 0.05f; A->Calm = 0.1f; A->Company = 0.05f; A->bIndoors = true; A->BaseReward = 0.2f;
	}
	{
		FEWFeelingActivity* A = Add(MakeAct(TEXT("Werken"), EEWNeed::Joy));
		A->Make = 0.2f; A->WorkReward = 0.5f;
	}
	{
		FEWFeelingActivity* A = Add(MakeAct(TEXT("Smeden"), EEWNeed::Joy));
		A->Make = 0.2f; A->bHeavy = true; A->bIndoors = true; A->WorkReward = 0.5f;   // het smidsvuur houdt warm
	}
	for (const TCHAR* Name : { TEXT("Zagen"), TEXT("Schoffelen"), TEXT("Scheppen"), TEXT("Metselen") })
	{
		FEWFeelingActivity* A = Add(MakeAct(Name, EEWNeed::Joy));
		A->Make = 0.2f; A->bHeavy = true; A->WorkReward = 0.5f;
	}
	{
		FEWFeelingActivity* A = Add(MakeAct(TEXT("Vegen"), EEWNeed::Joy));
		A->Make = 0.1f; A->Calm = 0.02f; A->WorkReward = 0.3f;
	}
	{
		FEWFeelingActivity* A = Add(MakeAct(TEXT("Wacht"), EEWNeed::NeedCalm));
		A->bDuty = true; A->Company = 0.02f; A->WorkReward = 0.2f;
	}
	{
		FEWFeelingActivity* A = Add(MakeAct(TEXT("Schieten"), EEWNeed::Joy));
		A->Make = 0.1f; A->Company = 0.1f; A->NewThings = 0.05f; A->BaseReward = 0.3f;
	}
	{
		FEWFeelingActivity* A = Add(MakeAct(TEXT("Wandelen"), EEWNeed::Wonder));
		A->NewThings = 0.1f; A->BaseReward = 0.2f;
	}
	{
		FEWFeelingActivity* A = Add(MakeAct(TEXT("Kijken"), EEWNeed::Wonder));
		A->NewThings = 0.05f; A->Company = 0.05f; A->BaseReward = 0.2f;
	}
	{
		FEWFeelingActivity* A = Add(MakeAct(TEXT("Pauze"), EEWNeed::Joy));
		A->Rest = 0.02f; A->Company = 0.05f; A->BaseReward = 0.1f;
	}
	// zwaar werk op de boerderij en de werf
	for (const TCHAR* Name : { TEXT("Mest"), TEXT("Hout"), TEXT("Stenen"), TEXT("Balken"), TEXT("Kraan"), TEXT("Timmeren") })
	{
		FEWFeelingActivity* A = Add(MakeAct(Name, EEWNeed::Joy));
		A->Make = 0.2f; A->bHeavy = true; A->WorkReward = 0.5f;
	}
	// licht werk
	for (const TCHAR* Name : { TEXT("Wieden"), TEXT("Water"), TEXT("Voeren"), TEXT("Deel"), TEXT("Hoeden"), TEXT("Fruit") })
	{
		FEWFeelingActivity* A = Add(MakeAct(Name, EEWNeed::Joy));
		A->Make = 0.15f; A->WorkReward = 0.4f;
	}
	// wacht en tol: plicht
	for (const TCHAR* Name : { TEXT("Tol"), TEXT("Dijkpoort"), TEXT("Molentoren") })
	{
		FEWFeelingActivity* A = Add(MakeAct(Name, EEWNeed::NeedCalm));
		A->bDuty = true; A->Company = 0.02f; A->WorkReward = 0.2f;
	}
	// vrije tijd: hier mag het dagritme iets anders kiezen (stap 3)
	for (FEWFeelingActivity& A : Activities)
	{
		static const FName Free[] = { TEXT("Thuis"), TEXT("Rondhangen"), TEXT("Wandelen"), TEXT("Pauze"), TEXT("Kijken"), TEXT("Markt"),
			TEXT("Kopen"), TEXT("Drinken"), TEXT("Praten"), TEXT("Eten") };
		for (const FName& F : Free)
		{
			A.bFree |= A.Activity == F;
		}
	}
	DefaultActivity = MakeAct(TEXT("Overig"), EEWNeed::Joy);
	DefaultActivity.Make = 0.1f;
	DefaultActivity.WorkReward = 0.3f;
}

const FEWFeelingActivity* UEWFeelingsComponent::FindActivity(FName Activity) const
{
	if (Activity.IsNone())
	{
		return nullptr;
	}
	const FEWFeelingActivity* Found = Activities.FindByPredicate([Activity](const FEWFeelingActivity& A) { return A.Activity == Activity; });
	return Found ? Found : &DefaultActivity;
}

float UEWFeelingsComponent::GetNeed(EEWNeed Need) const
{
	const FEWFeelingsState& S = State;
	switch (Need)
	{
	case EEWNeed::Fullness: return S.Hunger;
	case EEWNeed::NeedEnergy: return 0.65f * S.Rest + 0.2f * S.Hunger + 0.15f * S.Warmth;
	case EEWNeed::Wonder: return S.NewThings;
	case EEWNeed::Joy: return 0.45f * S.JoyStock + 0.2f * S.Company + 0.2f * S.Make + 0.15f * S.Esteem;
	case EEWNeed::NeedCalm: return FMath::Min3(S.FactorCalm, S.Safety, 0.5f + 0.5f * S.Warmth);
	default: return 0.f;
	}
}

const TCHAR* UEWFeelingsComponent::MoodLabel(float Mood)
{
	return Mood < 0.2f ? TEXT("grumpy") : Mood < 0.4f ? TEXT("knorrig") : Mood < 0.6f ? TEXT("gewoon") : Mood < 0.8f ? TEXT("tevreden") : TEXT("chuffed");
}

const TCHAR* UEWFeelingsComponent::EnergyLabel(float Energy)
{
	return Energy < 0.2f ? TEXT("flat") : Energy < 0.4f ? TEXT("moe") : Energy < 0.6f ? TEXT("gewoon") : Energy < 0.8f ? TEXT("wakker") : TEXT("buzzing");
}

FName UEWFeelingsComponent::MakeMemoryKey(EEWNeed Need, FName Activity, FName Zone, FName CompanyKind)
{
	return FName(*FString::Printf(TEXT("%s|%s|%s|%s"), NeedName(Need), *Activity.ToString(), *Zone.ToString(), *CompanyKind.ToString()));
}

float UEWFeelingsComponent::GetRepeatFactor(FName Key, double NowHour, float Calm) const
{
	const FEWDopamineMemory* Mem = State.Memory.FindByPredicate([Key](const FEWDopamineMemory& M) { return M.Key == Key; });
	if (!Mem || NowHour - Mem->LastHour >= OriginalAfterHours)
	{
		// origineel: tot OriginalFactor, maar alleen als de NPC rustig genoeg is (Berlyne-rem: bang = geen nieuwsgierigheid)
		return 1.f + (OriginalFactor - 1.f) * FMath::Clamp((Calm - 0.2f) / 0.4f, 0.f, 1.f);
	}
	const float H = Mem->H * FMath::Pow(0.5f, static_cast<float>(FMath::Max(NowHour - Mem->LastHour, 0.0)) / RecoveryHalfLifeHours);
	const float S = 1.f - FMath::Exp(-H / FMath::Max(RepeatScale, 0.01f));
	return 1.f - (1.f - RepeatMinFactor) * S;
}

float UEWFeelingsComponent::GetExpectedDopamine(FName Activity, FName Zone, FName CompanyKind) const
{
	const FEWFeelingActivity* A = FindActivity(Activity);
	if (!A)
	{
		return 0.f;
	}
	const float Base = FMath::Max(A->BaseReward, A->WorkReward);
	return Base * GetRepeatFactor(MakeMemoryKey(A->Need, Activity, Zone, CompanyKind), State.LastHour, GetNeed(EEWNeed::NeedCalm));
}

float UEWFeelingsComponent::Reward(EEWNeed Need, FName Activity, float Base, double NowHour)
{
	const FName Key = MakeMemoryKey(Need, Activity, CurrentZone, CurrentCompany);
	const float Calm = GetNeed(EEWNeed::NeedCalm);
	const float M = GetRepeatFactor(Key, NowHour, Calm);

	FEWDopamineMemory* Mem = State.Memory.FindByPredicate([Key](const FEWDopamineMemory& X) { return X.Key == Key; });
	const bool bOriginal = !Mem || NowHour - Mem->LastHour >= OriginalAfterHours;
	if (!Mem)
	{
		Mem = &State.Memory.AddDefaulted_GetRef();
		Mem->Key = Key;
	}
	else
	{
		Mem->H *= FMath::Pow(0.5f, static_cast<float>(FMath::Max(NowHour - Mem->LastHour, 0.0)) / RecoveryHalfLifeHours);
	}
	Mem->H += 1.f;
	Mem->LastHour = NowHour;

	// De need zelf is al gevuld (HungerOnStart enz., onafhankelijk van m). Dopamine: joy-voorraad, energy-piek, nieuwheid.
	const float D = Base * M;
	State.JoyStock = FMath::Clamp(State.JoyStock + 0.5f * D, 0.f, 1.f);
	State.RecentDopamine = FMath::Clamp(State.RecentDopamine + D, 0.f, 2.f);
	if (bOriginal)
	{
		State.NewThings = FMath::Clamp(State.NewThings + 0.3f, 0.f, 1.f);
	}
	LastDopamine = D;
	LastFactor = M;
	PruneMemory(NowHour);
	return D;
}

void UEWFeelingsComponent::PruneMemory(double NowHour)
{
	State.Memory.RemoveAll([this, NowHour](const FEWDopamineMemory& M)
	{
		const double Age = NowHour - M.LastHour;
		return Age > 336.0 && M.H * FMath::Pow(0.5f, static_cast<float>(Age) / RecoveryHalfLifeHours) < 0.05f;
	});
	constexpr int32 MaxKeys = 60;
	if (State.Memory.Num() > MaxKeys)
	{
		State.Memory.Sort([](const FEWDopamineMemory& A, const FEWDopamineMemory& B) { return A.LastHour > B.LastHour; });
		State.Memory.SetNum(MaxKeys);
	}
}

void UEWFeelingsComponent::BeginActivity(FName Activity, FName Zone, FName CompanyKind, double NowHour)
{
	// vorige activiteit afsluiten: werk dat lang genoeg duurde is "af" (beloning + wat aanzien)
	if (const FEWFeelingActivity* Prev = FindActivity(CurrentActivity))
	{
		if (Prev->WorkReward > 0.f && NowHour - ActivityStartHour >= MinHoursForWork)
		{
			Reward(Prev->Need, CurrentActivity, Prev->WorkReward, NowHour);
			State.Esteem = FMath::Clamp(State.Esteem + EsteemPerWork, 0.f, 1.f);
			State.Coins += CoinsPerWork;                         // loon voor een afgemaakt stuk werk

		}
	}

	CurrentActivity = Activity;
	CurrentZone = Zone;
	CurrentCompany = CompanyKind;
	ActivityStartHour = NowHour;
	LastDopamine = 0.f;
	LastFactor = 1.f;

	const FEWFeelingActivity* A = FindActivity(Activity);
	if (!A)
	{
		return;
	}
	// productieketen (2026-11-26): bij het begin van het werk (bakken bij dageraad, malen, oogsten); het loon volgt als
	// het werk af is
	if (A->WorkReward > 0.f)
	{
		if (UEWEconomySubsystem* Eco = bSimulating ? nullptr : UEWEconomySubsystem::Get(this))
		{
			FString Missing;
			const FString Who = SpeakerName.IsEmpty() ? GetOwner()->GetName() : SpeakerName.ToString();
			if (Eco->Produce(Who, Missing) == 0 && !Missing.IsEmpty())
			{
				AddThought(TEXT("werken"), FString::Printf(TEXT("geen %s"), *Missing));
			}
		}
	}
	// zelf bakken (boer, bakker): thuis is er brood (2026-11-26)
	if (bBakesOwnBread && (Activity == TEXT("Thuis") || Activity == TEXT("Slapen") || Activity == TEXT("Eten")) && State.Bread < 3)
	{
		State.Bread = 3;
	}
	// voorwerpen (2026-11-26): kopen aan de kraam vult de broodvoorraad, eten gebruikt brood of een stuiver
	bool bFood = true;
	if (Activity == TEXT("Kopen"))
	{
		if (State.Bread < BreadStockMax)
		{
			UEWEconomySubsystem* Eco = bSimulating ? nullptr : UEWEconomySubsystem::Get(this);
			// prijs naar de voorraad (2026-11-26): 1 stuiver, 2 als het brood schaars is
			const int32 Price = Eco ? Eco->GetBreadPrice() : 1;
			if (State.Coins >= Price && Eco && !Eco->TakeBread())
			{
				AddThought(TEXT("brood kopen"), TEXT("geen brood bij de kraam"));   // de bakker had niets meer
			}
			else if (State.Coins >= Price)
			{
				State.Coins -= Price;
				++State.Bread;
				// omzet naar de bakker (2026-11-26: het geld verdween); hij is de enige broodverkoper
				for (TActorIterator<APawn> It(GetWorld()); It; ++It)
				{
					UEWFeelingsComponent* Seller = It->FindComponentByClass<UEWFeelingsComponent>();
					TArray<FString> Words;
					if (Seller && Seller != this)
					{
						Seller->SpeakerName.ToString().ParseIntoArrayWS(Words);
						if (Words.Contains(TEXT("Bakker")))
						{
							Seller->State.Coins += Price;
							UE_LOG(LogExoworld, Display, TEXT("[EW] kopen %s: brood voor %d stuiver(s), de bakker heeft er nu %d"),
								*SpeakerName.ToString(), Price, Seller->State.Coins);
							break;
						}
					}
				}
			}
			else
			{
				AddThought(TEXT("brood kopen"), State.Coins > 0 ? TEXT("brood te duur") : TEXT("geen geld"));
			}
		}
	}
	else if (A->HungerOnStart >= 0.3f)
	{
		if (State.Bread > 0)
		{
			--State.Bread;
		}
		else if (State.Coins > 0)
		{
			--State.Coins;                                       // maaltijd gekocht (herberg) of brood onderweg
		}
		else
		{
			bFood = false;
			AddThought(TEXT("honger"), TEXT("geen brood in huis en geen geld"));
		}
	}
	if (bFood)
	{
		State.Hunger = FMath::Clamp(State.Hunger + A->HungerOnStart, 0.f, 1.f);
		if (A->HungerOnStart >= 0.3f)
		{
			State.LastMealHour = NowHour;
		}
	}
	const float DutyScale = A->bDuty ? 2.f * UberIch : 1.f;
	State.FactorCalm = FMath::Clamp(State.FactorCalm + A->CalmOnStart * DutyScale, 0.f, 1.f);
	if (A->BaseReward > 0.f)
	{
		Reward(A->Need, Activity, A->BaseReward, NowHour);
	}
}

void UEWFeelingsComponent::MaybeImplicitMeal(float HourOfDay, double NowHour)
{
	if (State.LastMealHour > NowHour)
	{
		State.LastMealHour = 0.0;   // klok teruggezet (ew.Time): een maaltijd "in de toekomst" telt niet
	}
	const FEWFeelingActivity* A = FindActivity(CurrentActivity);
	const float H = HourOfDay;
	const bool bEvening = H >= 17.f && H < 20.f;
	// "Slapen" vanaf de markt-sluiting (~17 uur) = eerst thuis het avondbrood, dan vroeg naar bed
	if (!bImplicitMeals || !A || (A->bSleep && !bEvening) || State.Hunger >= ImplicitMealBelow || NowHour - State.LastMealHour < 3.0)
	{
		return;
	}
	if (!((H >= 6.f && H < 9.f) || (H >= 11.5f && H < 13.5f) || bEvening))
	{
		return;
	}
	if (State.Bread > 0)
	{
		--State.Bread;                                           // tussendoor: een stuk brood uit de voorraad
	}
	else
	{
		State.LastMealHour = NowHour;                            // niet elke seconde opnieuw denken
		AddThought(TEXT("honger tussendoor"), TEXT("geen brood in huis"));
		return;
	}
	State.Hunger = FMath::Clamp(State.Hunger + ImplicitMealGain, 0.f, 1.f);
	State.LastMealHour = NowHour;
	Reward(EEWNeed::Fullness, TEXT("Brood"), 0.2f, NowHour);
}

float UEWFeelingsComponent::ScoreActivity(FName Activity, FName Zone, FName CompanyKind, bool bScheduled, int32 Weekday) const
{
	const FEWFeelingActivity* A = FindActivity(Activity);
	if (!A)
	{
		return 0.f;
	}
	const FEWFeelingsState& S = State;
	constexpr float Stay = 2.f;   // ongeveer zo lang blijft hij (speluren)
	// plicht telt alleen als het ook de bedoeling is (gepland); een kerkbezoek in vrije tijd is een bezoek, geen dienst
	// (weeksim 2026-11-25: de smid liet 4x zijn avondeten schieten voor de kerk)
	const bool bDutyNow = A->bDuty && bScheduled;
	const float Duty = bDutyNow ? 2.f * UberIch : 1.f;
	const float Warm = A->bIndoors ? FMath::Min(1.f - S.Warmth, WarmthIndoorGain * Stay) : 0.f;

	// winst per need over het verblijf (zelfde gewichten als GetNeed)
	const float GainF = A->HungerOnStart;
	const float GainE = 0.65f * FMath::Max(A->Rest, 0.f) * Stay + 0.15f * Warm;
	const float GainW = A->NewThings * Stay;
	const float GainJ = 0.2f * A->Company * Stay + 0.2f * A->Make * Stay;
	const float GainC = (A->Calm * Duty + RoutineCalm) * Stay + A->CalmOnStart * Duty + 0.5f * Warm;

	auto Press = [](float Need) { const float D = 1.f - FMath::Clamp(Need, 0.f, 1.f); return D * D; };
	const float Es = Press(GetNeed(EEWNeed::Fullness)) * GainF + Press(GetNeed(EEWNeed::NeedEnergy)) * GainE
		+ Press(GetNeed(EEWNeed::Wonder)) * GainW + Press(GetNeed(EEWNeed::Joy)) * GainJ + Press(GetNeed(EEWNeed::NeedCalm)) * GainC
		+ 0.5f * GetExpectedDopamine(Activity, Zone, CompanyKind);

	// Über-Ich (§3.3, 1535): gewoonte/plan, plicht en geloof, eer en schaamte
	float Ub = 0.f;
	if (bScheduled)
	{
		Ub += 0.1f * UberIch;
	}
	if (bDutyNow)
	{
		Ub += 0.15f * UberIch;
	}
	if (Activity == FName(TEXT("Drinken")))
	{
		Ub -= 1.2f * FMath::Max(UberIch - 0.5f, 0.f);   // koster (0,9): -0,48; marktvrouw (0,6): -0,12; smid (0,5): 0
		// (weeksim 2026-11-25: met -0,6 ging de koster 5x en de pastoor 7x per week naar de herberg)
	}
	if (Activity == FName(TEXT("Kopen")))
	{
		// voorraad (2026-11-26): bijna op en geld in de buidel -> naar de kraam; vol of blut -> niet
		if (bBakesOwnBread || S.Coins <= 0 || S.Bread >= BreadStockMax)
		{
			Ub -= 0.6f;
		}
		else if (S.Bread <= 1 && GetNeed(EEWNeed::Fullness) >= 0.4f)   // echte honger: eerst eten, dan pas inkopen
		{
			Ub += S.Bread == 0 ? 0.25f : 0.08f;   // weeksim 2026-11-26: met 0,5/0,25 liet men 6x per week de maaltijd schieten
		}
	}
	if (Weekday == 0 && (Activity == FName(TEXT("Markt")) || Activity == FName(TEXT("Kopen"))))
	{
		Ub -= 0.3f * UberIch;   // zondag: geen handel
	}
	return Es + Ub;
}

void UEWFeelingsComponent::ApplyFright(float Amount)
{
	State.Safety = FMath::Clamp(State.Safety - Amount, 0.f, 1.f);
	State.FactorCalm = FMath::Clamp(State.FactorCalm - 0.5f * Amount, 0.f, 1.f);
}

void UEWFeelingsComponent::Advance(double Hours, float Light, float Wet)
{
	while (Hours > 1e-4)
	{
		const float Dt = static_cast<float>(FMath::Min(Hours, 1.0));
		Step(Dt, Light, Wet);
		Hours -= Dt;
	}
}

void UEWFeelingsComponent::Step(float Dt, float Light, float Wet)
{
	FEWFeelingsState& S = State;
	const FEWFeelingActivity* A = FindActivity(CurrentActivity);
	const bool bSleep = A && A->bSleep;
	const float DutyScale = A && A->bDuty ? 2.f * UberIch : 1.f;

	// ---- factoren (§3.1) ----
	S.Hunger -= (bSleep ? HungerDecayAsleep : HungerDecayAwake) * Dt;
	S.Rest += (A && A->Rest > 0.f ? A->Rest : -(A && A->bHeavy ? RestDecayHeavy : RestDecayAwake)) * Dt;
	S.Company += (A && A->Company > 0.f ? A->Company : -CompanyDecay) * Dt;
	S.NewThings += (A && A->NewThings > 0.f ? A->NewThings : -NewDecay) * Dt;
	S.Make += (A && A->Make > 0.f ? A->Make : -MakeDecay) * Dt;
	S.FactorCalm += FMath::Clamp(CalmBase - S.FactorCalm, -CalmRecovery * Dt, CalmRecovery * Dt);
	if (A)
	{
		S.FactorCalm += (RoutineCalm + A->Calm * DutyScale) * Dt;
	}
	if (A && A->bIndoors)
	{
		S.Warmth += WarmthIndoorGain * Dt;
	}
	else if (bNearWarmth && !bSimulating)
	{
		S.Warmth += WarmthFireGain * Dt;   // buiten bij een vuurkorf of voetstoof
	}
	else
	{
		const float Night = Light < 0.1f ? 0.02f : 0.f;
		// seizoen (2026-11-26): midwinter x1,6, midzomer x0,4 (zonder dit koelde men in juli even snel af als in januari)
		const UEWTimeWeatherSubsystem* TWs = GetWorld() ? GetWorld()->GetSubsystem<UEWTimeWeatherSubsystem>() : nullptr;
		const float Season = TWs ? 1.f + 0.6f * FMath::Cos(2.f * PI * (TWs->GetDayOfYear() - 15) / 365.f) : 1.f;
		S.Warmth -= (FMath::Lerp(WarmthOutdoorDecay, WarmthRainDecay, FMath::Clamp(Wet, 0.f, 1.f)) + Night) * Season * Dt;
	}
	S.Safety += SafetyRecovery * Dt;
	S.Esteem -= EsteemDecay * Dt;
	S.JoyStock += (JoyBase - S.JoyStock) * Approach(JoyStockDecay, Dt);
	S.RecentDopamine *= FMath::Pow(0.5f, Dt / FMath::Max(RecentDopamineHalfLife, 0.01f));

	for (float* F : { &S.Hunger, &S.Rest, &S.FactorCalm, &S.Company, &S.NewThings, &S.Make, &S.Warmth, &S.Safety, &S.Esteem, &S.JoyStock })
	{
		*F = FMath::Clamp(*F, 0.f, 1.f);
	}

	// gedachtenlogboek (2026-11-26, verfijnronde): ook kou, eenzaamheid en verveling, met wat er in het spel ontbreekt;
	// per soort hoogstens één keer per speldag per NPC
	auto Think = [this](const TCHAR* Need, const TCHAR* Missing)
	{
		const double Now = GetNowHour();
		double& Last = LastThoughtHour.FindOrAdd(FString(Need));
		if (Last <= 0.0 || Now - Last >= 24.0)
		{
			Last = Now;
			AddThought(Need, Missing);
		}
	};
	if (S.Warmth < 0.15f && !(A && A->bIndoors) && !bNearWarmth)
	{
		Think(TEXT("koud"), Wet > 0.3f ? TEXT("nat buiten, geen schuilplek of mantel") : TEXT("buiten, geen vuur of warme plek onderweg"));
	}
	if (S.Company < 0.1f)
	{
		Think(TEXT("eenzaam"), TEXT("niemand in de buurt om mee te praten"));
	}
	if (S.NewThings < 0.1f)
	{
		Think(TEXT("verveeld"), TEXT("niets nieuws te zien of te doen in de stad"));
	}

	// ---- mood en energy (§3.2) ----
	const float F = GetNeed(EEWNeed::Fullness);
	const float E = GetNeed(EEWNeed::NeedEnergy);
	const float W = GetNeed(EEWNeed::Wonder);
	const float J = GetNeed(EEWNeed::Joy);
	const float C = GetNeed(EEWNeed::NeedCalm);

	float TargetMood = 0.25f * F + 0.2f * E + 0.15f * W + 0.2f * J + 0.2f * C
		- 0.5f * FMath::Max(0.f, 0.3f - FMath::Min3(F, E, C))     // Maslow: een lege basisbehoefte trekt hard omlaag
		+ 0.2f * MoodBase;   // weeksim 2026-11-25: met 0,1 was de sombere koster vrolijker dan de smid
	TargetMood = FMath::Clamp(TargetMood, 0.f, 1.f);
	S.Mood += (TargetMood - S.Mood) * Approach(MoodRate, Dt);

	float TargetEnergy = 0.5f * E + 0.2f * (1.f - C) + 0.2f * FMath::Min(S.RecentDopamine, 1.f) + 0.1f * FMath::Clamp(Light, 0.f, 1.f);
	if (bSleep)
	{
		TargetEnergy = 0.05f;   // slapend: plat, hoe uitgerust ook
	}
	S.AxisEnergy += (FMath::Clamp(TargetEnergy, 0.f, 1.f) - S.AxisEnergy) * Approach(EnergyRate, Dt);
	S.Mood = FMath::Clamp(S.Mood, 0.f, 1.f);
	S.AxisEnergy = FMath::Clamp(S.AxisEnergy, 0.f, 1.f);
}

double UEWFeelingsComponent::GetNowHour() const
{
	const UEWTimeWeatherSubsystem* TW = GetWorld() ? GetWorld()->GetSubsystem<UEWTimeWeatherSubsystem>() : nullptr;
	return TW ? TW->GetDayOfYear() * 24.0 + TW->GetTimeOfDay() : 0.0;
}

FName UEWFeelingsComponent::ComputeZone() const
{
	// grove plek: de stop (als hij daar is), anders waar hij staat, op een wereldraster
	FVector P = GetOwner()->GetActorLocation();
	if (const UEWDailyRoutineComponent* R = Routine.Get())
	{
		if (R->HasArrived() && R->Stops.IsValidIndex(R->GetActiveStop()))
		{
			P = R->Stops[R->GetActiveStop()].Location;
		}
	}
	const int32 X = FMath::FloorToInt(P.X / ZoneCellSize);
	const int32 Y = FMath::FloorToInt(P.Y / ZoneCellSize);
	return FName(*FString::Printf(TEXT("Z%d_%d"), X, Y));
}

FName UEWFeelingsComponent::ComputeCompany() const
{
	const FVector P = GetOwner()->GetActorLocation();
	bool bOthers = false;
	for (TActorIterator<APawn> It(GetWorld()); It; ++It)
	{
		if (*It == GetOwner() || FVector::DistSquared(It->GetActorLocation(), P) > FMath::Square(CompanyRadius))
		{
			continue;
		}
		if (It->IsPlayerControlled())
		{
			return TEXT("speler");
		}
		bOthers = true;
	}
	return bOthers ? FName(TEXT("anderen")) : FName(TEXT("alleen"));
}

void UEWFeelingsComponent::RandomizeStart()
{
	if (!bRandomizeStart)
	{
		return;
	}
	FRandomStream Rng(static_cast<int32>(GetTypeHash(GetOwner()->GetName())));
	FEWFeelingsState& S = State;
	for (float* F : { &S.Hunger, &S.Rest, &S.Company, &S.NewThings, &S.Make, &S.JoyStock })
	{
		*F = FMath::Clamp(*F + Rng.FRandRange(-0.15f, 0.15f), 0.f, 1.f);
	}
	S.FactorCalm = CalmBase;
	S.Mood = FMath::Clamp(0.5f + 0.2f * MoodBase + Rng.FRandRange(-0.1f, 0.1f), 0.f, 1.f);
}

void UEWFeelingsComponent::SeedRoutineMemory(double NowHour)
{
	const UEWDailyRoutineComponent* R = Routine.Get();
	if (!R)
	{
		return;
	}
	// ~1x per dag hetzelfde: evenwicht h ~ 3,9 (m ~ 0,54, GEVOELENS_NPC.md §3.4); gezelschap onbekend: beide soorten
	for (const FEWRoutineStop& Stop : R->Stops)
	{
		const FEWFeelingActivity* A = Stop.bOptionOnly ? nullptr : FindActivity(Stop.Activity);
		if (!A)
		{
			continue;
		}
		const FName Zone(*FString::Printf(TEXT("Z%d_%d"), FMath::FloorToInt(Stop.Location.X / ZoneCellSize), FMath::FloorToInt(Stop.Location.Y / ZoneCellSize)));
		for (const TCHAR* Company : { TEXT("alleen"), TEXT("anderen") })
		for (int32 Pass = 0; Pass < 2; ++Pass)   // de activiteit zelf, en brood tussendoor op die plek
		{
			const FName Key = Pass == 0 ? MakeMemoryKey(A->Need, Stop.Activity, Zone, FName(Company))
				: MakeMemoryKey(EEWNeed::Fullness, TEXT("Brood"), Zone, FName(Company));
			if (!State.Memory.ContainsByPredicate([Key](const FEWDopamineMemory& M) { return M.Key == Key; }))
			{
				FEWDopamineMemory& M = State.Memory.AddDefaulted_GetRef();
				M.Key = Key;
				M.H = 3.9f;
				M.LastHour = NowHour - 20.0;
			}
		}
	}
}

void UEWFeelingsComponent::SeedPlaceMemory(FName Activity, const FVector& Location, float H, double HoursAgo)
{
	const FEWFeelingActivity* A = FindActivity(Activity);
	if (!A)
	{
		return;
	}
	const double Now = GetNowHour();
	const FName Zone(*FString::Printf(TEXT("Z%d_%d"), FMath::FloorToInt(Location.X / ZoneCellSize), FMath::FloorToInt(Location.Y / ZoneCellSize)));
	for (const TCHAR* Company : { TEXT("alleen"), TEXT("anderen") })
	{
		const FName Key = MakeMemoryKey(A->Need, Activity, Zone, FName(Company));
		if (!State.Memory.ContainsByPredicate([Key](const FEWDopamineMemory& M) { return M.Key == Key; }))
		{
			FEWDopamineMemory& M = State.Memory.AddDefaulted_GetRef();
			M.Key = Key;
			M.H = H;
			M.LastHour = Now - HoursAgo;
		}
	}
}

float UEWFeelingsComponent::GetWalkSpeedScale() const
{
	if (!CVarEWNPCFeelWalk.GetValueOnGameThread() || !bStarted)
	{
		return 1.f;
	}
	return 0.92f + 0.16f * State.AxisEnergy + 0.04f * (State.Mood - 0.5f);
}

FString UEWFeelingsComponent::GetLineKey() const
{
	// eerst een grote nood (die hoor je eerder), dan het kwadrant (Russell)
	if (State.Safety < 0.5f) return TEXT("bang");
	if (GetNeed(EEWNeed::Fullness) < 0.2f) return TEXT("honger");
	if (GetNeed(EEWNeed::NeedEnergy) < 0.25f) return TEXT("moe");
	if (State.Warmth < 0.2f) return TEXT("koud");
	if (State.Company < 0.12f) return TEXT("eenzaam");
	if (State.NewThings < 0.12f) return TEXT("verveeld");
	const bool bAwake = State.AxisEnergy >= 0.5f;
	if (State.Mood >= 0.6f) return bAwake ? TEXT("blij_wakker") : TEXT("blij_rustig");
	if (State.Mood < 0.4f) return bAwake ? TEXT("boos_wakker") : TEXT("boos_moe");
	return TEXT("gewoon");
}

FString UEWFeelingsComponent::PickLine() const
{
	if (!EWFeelLines::bLoaded)
	{
		EWFeelLines::Load();
	}
	const FString Key = GetLineKey();
	// zinnenbank (2026-11-26): eerst de zinnen voor het eigen beroep (een heel woord van de naam, "Zandkamp Boerin" ->
	// Boerin), anders algemeen; de vaste zinnen uit EWGevoelensZinnen.json blijven erbij als terugval
	TArray<FString> Own, General;
	if (const TMap<FString, TArray<FString>>* Roles = EWFeelLines::Bank.Find(Key))
	{
		TArray<FString> Words;
		SpeakerName.ToString().ParseIntoArray(Words, TEXT(" "));
		for (const FString& W : Words)
		{
			if (const TArray<FString>* R = Roles->Find(W))
			{
				Own.Append(*R);
			}
		}
		if (const TArray<FString>* G = Roles->Find(TEXT("_algemeen")))
		{
			General.Append(*G);
		}
	}
	if (const TArray<FString>* Fixed = EWFeelLines::Lines.Find(Key))
	{
		General.Append(*Fixed);
	}
	// eigen zinnen 70 %; is er maar één eigen zin en zei hij die net, dan algemeen (pie-test 2026-11-26: metselaar zei
	// twee keer achter elkaar hetzelfde)
	const bool bOwnUsedUp = Own.Num() == 1 && Own[0] == LastLine && General.Num() > 0;
	// situatie (2026-11-26): regen, nacht, werk, markt, thuis; ~35 % van de keren een zin daarover (als er een is)
	TArray<FString> Context;
	{
		FString Ctx;
		const UEWTimeWeatherSubsystem* TW = GetWorld() ? GetWorld()->GetSubsystem<UEWTimeWeatherSubsystem>() : nullptr;
		const FEWFeelingActivity* A = FindActivity(CurrentActivity);
		// buiten = geen dak boven hem (lijn 8 m omhoog), los van de activiteit (2026-11-26: de waard aan het werk in de
		// herberg zei "De regen wil me wegspoelen.")
		bool bOutside = !(A && A->bIndoors);
		if (bOutside && GetWorld())
		{
			const FVector Head = GetOwner()->GetActorLocation() + FVector(0.f, 0.f, 80.f);
			FCollisionQueryParams Q(SCENE_QUERY_STAT(EWRoofCheck), false, GetOwner());
			FHitResult Hit;
			bOutside = !GetWorld()->LineTraceSingleByChannel(Hit, Head, Head + FVector(0.f, 0.f, 800.f), ECC_Visibility, Q);
		}
		if (TW && bOutside && (TW->GetWeather() == EEWWeather::Regen || TW->GetWeather() == EEWWeather::Storm))
		{
			Ctx = TEXT("ctx_regen");
		}
		else if (TW && bOutside && TW->GetSunElevation() < -6.f)
		{
			Ctx = TEXT("ctx_nacht");
		}
		else if (CurrentActivity == TEXT("Markt") || CurrentActivity == TEXT("Verkopen") || CurrentActivity == TEXT("Kopen"))
		{
			Ctx = TEXT("ctx_markt");
		}
		else if (CurrentActivity == TEXT("Thuis") || CurrentActivity == TEXT("Eten"))
		{
			Ctx = TEXT("ctx_thuis");
		}
		else if (A && A->Make > 0.f)
		{
			Ctx = TEXT("ctx_werk");
		}
		const TMap<FString, TArray<FString>>* CtxRoles = Ctx.IsEmpty() ? nullptr : EWFeelLines::Bank.Find(Ctx);
		if (const TArray<FString>* L = CtxRoles ? CtxRoles->Find(TEXT("_algemeen")) : nullptr)
		{
			Context = *L;
		}
	}
	if (Context.Num() && FMath::FRand() < 0.35f)
	{
		FString Line = Context[FMath::RandRange(0, Context.Num() - 1)];
		if (Line != LastLine)
		{
			LastLine = Line;
			return Line;
		}
	}
	const TArray<FString>& From = Own.Num() && !bOwnUsedUp && (General.IsEmpty() || FMath::FRand() < 0.7f) ? Own : General;
	if (From.IsEmpty())
	{
		return FString();
	}
	// past de zin bij het weer? (2026-11-26: in de regen zei de bakker "De zon schijnt, maar het is koel.")
	const UEWTimeWeatherSubsystem* TWx = GetWorld() ? GetWorld()->GetSubsystem<UEWTimeWeatherSubsystem>() : nullptr;
	const bool bWet = TWx && (TWx->GetWeather() == EEWWeather::Regen || TWx->GetWeather() == EEWWeather::Storm);
	const bool bDark = TWx && TWx->GetSunElevation() < -6.f;
	auto Fits = [bWet, bDark](const FString& L)
	{
		const bool bSun = L.Contains(TEXT("zon"));   // zon, zonneschijn, zonnestraal
		return !((bWet || bDark) && bSun) && !(!bWet && (L.Contains(TEXT("regen")) || L.Contains(TEXT("nat "))));
	};
	// niet twee keer achter elkaar hetzelfde
	FString Line = From[FMath::RandRange(0, From.Num() - 1)];
	for (int32 Try = 0; Try < 6 && !Fits(Line); ++Try)
	{
		Line = From[FMath::RandRange(0, From.Num() - 1)];
	}
	if (Line == LastLine && From.Num() > 1)
	{
		Line = From[(From.IndexOfByKey(Line) + 1) % From.Num()];
	}
	LastLine = Line;
	return EWTimeGreeting(GetWorld(), Line);
}

void UEWFeelingsComponent::MaybeServe()
{
	UWorld* World = GetWorld();
	if (!World || bSimulating || CurrentActivity != FName(TEXT("Verkopen")))
	{
		return;
	}
	const double T = World->GetTimeSeconds();
	if (T < NextServeCheck)
	{
		return;
	}
	NextServeCheck = T + 2.5;
	const FVector Here = GetOwner()->GetActorLocation();
	const APawn* Player = World->GetFirstPlayerController() ? World->GetFirstPlayerController()->GetPawn() : nullptr;
	APawn* Customer = nullptr;
	for (TActorIterator<APawn> It(World); It; ++It)
	{
		if (*It == GetOwner() || FVector::DistSquared2D(It->GetActorLocation(), Here) > FMath::Square(250.f)
			|| It->GetVelocity().SizeSquared2D() > FMath::Square(40.f))
		{
			continue;   // te ver, of loopt nog (een koper blijft even staan)
		}
		const UEWFeelingsComponent* F = It->FindComponentByClass<UEWFeelingsComponent>();
		const bool bBuyer = *It == Player
			|| (F && (F->CurrentActivity == FName(TEXT("Markt")) || F->CurrentActivity == FName(TEXT("Kopen"))));
		if (bBuyer && !(LastCustomer.Get() == *It && T - LastServeTime < 40.0))
		{
			Customer = *It;
			break;
		}
	}
	if (!Customer)
	{
		return;
	}
	LastCustomer = Customer;
	LastServeTime = T;
	if (UEWTalkComponent* Talk = GetOwner()->FindComponentByClass<UEWTalkComponent>())
	{
		Talk->FaceFor(Customer, 6.f);
	}
	if (UEWDailyRoutineComponent* R = Routine.Get())
	{
		R->ChatGesture(true, 0.6f);
	}
	if (Customer == Player)
	{
		// de speler: een groet als ondertitel (vaste groeten, geen "Ook ...")
		if (const TArray<FString>* Greet = EWFeelLines::Lines.Find(TEXT("gewoon")))
		{
			TArray<FString> Open = Greet->FilterByPredicate([](const FString& G) { return G.Contains(TEXT("dag")) && !G.StartsWith(TEXT("Ook")); });
			if (Open.Num())
			{
				if (UEWSubtitleSubsystem* Subtitles = UEWSubtitleSubsystem::Get(this))
				{
					Subtitles->ShowLine(SpeakerName, FText::FromString(EWTimeGreeting(World, Open[FMath::RandRange(0, Open.Num() - 1)])));
				}
			}
		}
	}
	const UEWFeelingsComponent* CF = Customer->FindComponentByClass<UEWFeelingsComponent>();
	UE_LOG(LogExoworld, Display, TEXT("[EW] kramer %s helpt %s"), *SpeakerName.ToString(),
		CF ? *CF->SpeakerName.ToString() : TEXT("de speler"));
}

void UEWFeelingsComponent::MaybeGreetPassing()
{
	UWorld* World = GetWorld();
	if (!World || CVarEWNPCChat.GetValueOnGameThread() <= 0 || bSimulating)
	{
		return;
	}
	const double T = World->GetTimeSeconds();
	const AActor* Me = GetOwner();
	if (T < NextGreetTime || Me->GetVelocity().SizeSquared2D() < FMath::Square(50.f))
	{
		return;
	}
	const TArray<FString>* Fixed = EWFeelLines::Lines.Find(TEXT("gewoon"));
	if (!Fixed)
	{
		return;
	}
	TArray<FString> Greets;
	for (const FString& L : *Fixed)
	{
		if (L.Contains(TEXT("dag")))
		{
			Greets.Add(L);
		}
	}
	if (Greets.Num() < 2)
	{
		return;
	}
	const FVector Here = Me->GetActorLocation();
	for (TActorIterator<APawn> It(World); It; ++It)
	{
		UEWFeelingsComponent* F = It->FindComponentByClass<UEWFeelingsComponent>();
		if (!F || F == this || T < F->NextGreetTime || It->GetVelocity().SizeSquared2D() < FMath::Square(50.f)
			|| FVector::DistSquared(It->GetActorLocation(), Here) > FMath::Square(250.f))
		{
			continue;
		}
		// niet iedereen groet iedereen: ~60 %, en dezelfde twee niet steeds opnieuw (90 s)
		NextGreetTime = F->NextGreetTime = T + 90.0;
		if (FMath::FRand() > 0.6f)
		{
			return;
		}
		// wie begint zegt geen "Ook goeiendag." (dat is een antwoord)
		TArray<FString> Openers = Greets.FilterByPredicate([](const FString& G) { return !G.StartsWith(TEXT("Ook")); });
		const FString Line = Openers.Num() ? Openers[FMath::RandRange(0, Openers.Num() - 1)] : Greets[0];
		FString Reply = Greets[FMath::RandRange(0, Greets.Num() - 1)];
		if (Reply == Line)
		{
			Reply = Greets[(Greets.IndexOfByKey(Line) + 1) % Greets.Num()];
		}
		const FString LineT = EWTimeGreeting(World, Line), ReplyT = EWTimeGreeting(World, Reply);
		State.Company = FMath::Clamp(State.Company + 0.04f, 0.f, 1.f);
		F->State.Company = FMath::Clamp(F->State.Company + 0.04f, 0.f, 1.f);
		const APawn* Player = World->GetFirstPlayerController() ? World->GetFirstPlayerController()->GetPawn() : nullptr;
		if (Player && CVarEWNPCBarks.GetValueOnGameThread() && FVector::DistSquared(Player->GetActorLocation(), Here) < FMath::Square(1000.f))
		{
			if (UEWSubtitleSubsystem* Subtitles = UEWSubtitleSubsystem::Get(this))
			{
				Subtitles->ShowLine(SpeakerName, FText::FromString(LineT));
				Subtitles->ShowLine(F->SpeakerName, FText::FromString(ReplyT));
			}
		}
		UE_LOG(LogExoworld, Display, TEXT("[EW] groet %s -> %s: \"%s\" / \"%s\""), *SpeakerName.ToString(), *F->SpeakerName.ToString(), *LineT, *ReplyT);
		return;
	}
}

FString UEWFeelingsComponent::PickReply() const
{
	const FString Key = GetLineKey();
	const TCHAR* Reply = Key == TEXT("blij_wakker") ? TEXT("antwoord_blij")
		: Key == TEXT("blij_rustig") ? TEXT("antwoord_rustig")
		: Key == TEXT("boos_wakker") ? TEXT("antwoord_boos")
		: (Key == TEXT("boos_moe") || Key == TEXT("moe")) ? TEXT("antwoord_moe") : TEXT("antwoord_gewoon");
	const TMap<FString, TArray<FString>>* Roles = EWFeelLines::Bank.Find(Reply);
	const TArray<FString>* Lines = Roles ? Roles->Find(TEXT("_algemeen")) : nullptr;
	return Lines && Lines->Num() ? (*Lines)[FMath::RandRange(0, Lines->Num() - 1)] : FString();
}

// Zacht praten in de kerk (2026-12-02, blok 1.4 f): niet tijdens de mis, wel ervoor (bij "Mis" voor 9.25) en
// erna (zondag "Kerk" 10.5-11.75). Speelwaarden ❓. Daar alleen kerkzinnen, ondertitel pas binnen 6 m en "(zacht)".
static bool EWChurchChatTime(const UWorld* World, FName Activity)
{
	const UEWTimeWeatherSubsystem* TW = World ? World->GetSubsystem<UEWTimeWeatherSubsystem>() : nullptr;
	if (!TW)
	{
		return false;
	}
	const float H = TW->GetTimeOfDay();
	if (Activity == FName(TEXT("Mis")))
	{
		return H < 9.25f;
	}
	return Activity == FName(TEXT("Kerk")) && TW->GetWeekday() == 0 && H >= 10.5f && H < 11.75f;
}

void UEWFeelingsComponent::MaybeChat()
{
	UWorld* World = GetWorld();
	const int32 Mode = CVarEWNPCChat.GetValueOnGameThread();
	if (!World || Mode <= 0 || bSimulating)
	{
		return;
	}
	const double T = World->GetTimeSeconds();
	if (T < NextChatTime || T < ChatBusyUntil)
	{
		return;
	}
	NextChatTime = T + ChatCheckSeconds * FMath::FRandRange(0.7f, 1.3f);
	auto Free = [T, World](const UEWFeelingsComponent* F)
	{
		const FEWFeelingActivity* A = F->FindActivity(F->CurrentActivity);
		const UEWDailyRoutineComponent* R = F->Routine.Get();
		// op de plek bezig (markt, herberg, werk), niet slapend en niet in de kerk (daar is het stil)
		const bool bChurch = F->CurrentActivity == FName(TEXT("Kerk")) || F->CurrentActivity == FName(TEXT("Mis"));
		return A && !A->bSleep && (!bChurch || EWChurchChatTime(World, F->CurrentActivity)) && R && R->IsDoingActivity()
			&& T >= F->ChatBusyUntil;
	};
	if (!Free(this) || (Mode < 2 && FMath::FRand() > ChatChance * (1.5f - State.Company)))
	{
		return;
	}
	const FVector Here = GetOwner()->GetActorLocation();
	UEWFeelingsComponent* Other = nullptr;
	for (TActorIterator<APawn> It(World); It; ++It)
	{
		UEWFeelingsComponent* F = It->FindComponentByClass<UEWFeelingsComponent>();
		if (F && F != this && FVector::DistSquared(It->GetActorLocation(), Here) < FMath::Square(ChatRadius) && Free(F))
		{
			Other = F;
			break;
		}
	}
	if (!Other)
	{
		return;
	}
	FString Line = PickLine();
	if (Line.StartsWith(TEXT("Ook ")))
	{
		Line = Line.RightChop(4);   // "Ook goeiendag." als opening -> "goeiendag."
		Line[0] = FChar::ToUpper(Line[0]);
	}
	FString Reply = Other->PickReply();
	const bool bChurchChat = CurrentActivity == FName(TEXT("Kerk")) || CurrentActivity == FName(TEXT("Mis"));
	if (bChurchChat)
	{
		auto From = [](const TCHAR* Key) -> FString
		{
			const TMap<FString, TArray<FString>>* Roles = EWFeelLines::Bank.Find(Key);
			const TArray<FString>* L = Roles ? Roles->Find(TEXT("_algemeen")) : nullptr;
			return L && L->Num() ? (*L)[FMath::RandRange(0, L->Num() - 1)] : FString();
		};
		const FString A = From(TEXT("ctx_kerk")), B = From(TEXT("antwoord_kerk"));
		if (A.IsEmpty() || B.IsEmpty())
		{
			return;   // geen kerkzinnen: dan liever stil
		}
		Line = A;
		Reply = B;
	}
	// klaagt A over een nood (honger, bang, ...), dan reageert B daar soms op (2026-11-26; zinnenbank antwoord_<nood>)
	if (const TMap<FString, TArray<FString>>* NeedRoles = bChurchChat ? nullptr : EWFeelLines::Bank.Find(TEXT("antwoord_") + GetLineKey()))
	{
		const TArray<FString>* L = NeedRoles->Find(TEXT("_algemeen"));
		if (L && L->Num() && FMath::FRand() < 0.6f)
		{
			Reply = (*L)[FMath::RandRange(0, L->Num() - 1)];
		}
	}
	// op een groet ("Dag.", "Ook goeiendag.") volgt een groet terug, geen "Wat is er dan?" (test 2026-11-26)
	TArray<FString> Words;
	Line.ParseIntoArrayWS(Words);
	const bool bGreeting = Words.Num() <= 5 && Line.Contains(TEXT("dag"));   // "Dag.", "Goeie dag, ik ben hier."
	if (bGreeting)
	{
		if (const TArray<FString>* Greet = EWFeelLines::Lines.Find(TEXT("gewoon")))
		{
			for (int32 Try = 0; Try < 4 && Greet->Num(); ++Try)
			{
				Reply = (*Greet)[FMath::RandRange(0, Greet->Num() - 1)];
				if (Reply != Line)
				{
					break;
				}
			}
		}
	}
	if (Line.IsEmpty() || Reply.IsEmpty())
	{
		return;
	}
	Line = EWTimeGreeting(World, Line);
	Reply = EWTimeGreeting(World, Reply);
	for (UEWFeelingsComponent* F : { this, Other })
	{
		// elkaar aankijken (een paar tellen), niet met gereedschap in de hand (smid aan het aambeeld, metselaar); een
		// kramer draait wel (2026-11-26: met "geen werk" als regel draaide en knikte de visvrouw nooit)
		const UEWDailyRoutineComponent* FR = F->Routine.Get();
		UEWTalkComponent* Talk = F->GetOwner()->FindComponentByClass<UEWTalkComponent>();
		if (Talk && FR && FR->CanGesture())
		{
			Talk->FaceFor((F == this ? Other : this)->GetOwner(), 5.f);
			// handgebaar bij wie praat, knik bij wie luistert (Kimodo), na het omdraaien
			if (UEWDailyRoutineComponent* R = F->Routine.Get())
			{
				R->ChatGesture(F == this, F == this ? 0.8f : 1.6f);
			}
		}
		F->State.Company = FMath::Clamp(F->State.Company + ChatCompany, 0.f, 1.f);
		F->ChatBusyUntil = T + 12.0;
		F->NextChatTime = T + ChatCheckSeconds;
	}
	// hoorbaar (ondertitel) als de speler in de buurt is, anders alleen "op papier"
	const APawn* Player = World->GetFirstPlayerController() ? World->GetFirstPlayerController()->GetPawn() : nullptr;
	if (Player && CVarEWNPCBarks.GetValueOnGameThread() && FVector::DistSquared(Player->GetActorLocation(), Here) < FMath::Square(bChurchChat ? 600.f : 1200.f))
	{
		if (UEWSubtitleSubsystem* Subtitles = UEWSubtitleSubsystem::Get(this))
		{
			const FString Soft = bChurchChat ? TEXT("(zacht) ") : TEXT("");
			Subtitles->ShowLine(SpeakerName, FText::FromString(Soft + Line));
			Subtitles->ShowLine(Other->SpeakerName, FText::FromString(Soft + Reply));
		}
	}
	UE_LOG(LogExoworld, Display, TEXT("[EW] praatje %s -> %s: \"%s\" / \"%s\""), *SpeakerName.ToString(), *Other->SpeakerName.ToString(), *Line, *Reply);
}

void UEWFeelingsComponent::MaybeBark()
{
	const UWorld* World = GetWorld();
	const APawn* Player = World && World->GetFirstPlayerController() ? World->GetFirstPlayerController()->GetPawn() : nullptr;
	const FEWFeelingActivity* A = FindActivity(CurrentActivity);
	if (!Player || !CVarEWNPCBarks.GetValueOnGameThread() || (A && A->bSleep))
	{
		bPlayerNear = false;
		return;
	}
	// wie een eigen gesprek/groet heeft (poortwachter, tolgaarder) groet al zelf
	if (const UEWTalkComponent* Talk = GetOwner()->FindComponentByClass<UEWTalkComponent>())
	{
		if (!Talk->TalkProfile.IsNone())
		{
			return;
		}
	}
	const bool bNear = FVector::DistSquared(Player->GetActorLocation(), GetOwner()->GetActorLocation()) < FMath::Square(BarkRadius);
	const bool bEntered = bNear && !bPlayerNear;
	bPlayerNear = bNear;
	const double T = World->GetRealTimeSeconds();
	if (!bEntered || T < NextBarkTime || T - EWFeelLines::LastAnyBark < 8.0 || FMath::FRand() > BarkChance)
	{
		return;
	}
	const FString Line = PickLine();
	if (Line.IsEmpty())
	{
		return;
	}
	NextBarkTime = T + BarkCooldown;
	EWFeelLines::LastAnyBark = T;
	if (UEWSubtitleSubsystem* Subtitles = UEWSubtitleSubsystem::Get(this))
	{
		Subtitles->ShowLine(SpeakerName, FText::FromString(Line));
	}
	UE_LOG(LogExoworld, Display, TEXT("[EW] gevoel %s zegt (%s): %s"), *SpeakerName.ToString(), *GetLineKey(), *Line);
}

void UEWFeelingsComponent::BeginPlay()
{
	Super::BeginPlay();
	Routine = GetOwner()->FindComponentByClass<UEWDailyRoutineComponent>();
	// kramer: kopen bij de kraam (Config/EWWinkels.json, 2026-11-27)
	if (!SpeakerName.IsEmpty() && !GetOwner()->FindComponentByClass<UEWShopComponent>())
	{
		UEWShopComponent::AttachIfVendor(GetOwner(), SpeakerName);
	}
	// persoonlijkheid op naam uit Config/EWGevoelensZinnen.json (2026-11-25: via setup_npcs.py gezette getallen bleven niet
	// bewaard op de WP-actors; de naam wel)
	if (!EWFeelLines::bLoaded)
	{
		EWFeelLines::Load();
	}
	if (const FVector* P = EWFeelLines::Personalities.Find(SpeakerName.ToString()))
	{
		MoodBase = FMath::Clamp(static_cast<float>(P->X), -1.f, 1.f);
		UberIch = FMath::Clamp(static_cast<float>(P->Y), 0.f, 1.f);
		CalmBase = FMath::Clamp(static_cast<float>(P->Z), 0.f, 1.f);
	}
	// hele woorden, hoofdlettergevoelig (2026-11-26: met Contains bakten ook de Kaasboer en de Eierboerin zelf)
	TArray<FString> Words;
	SpeakerName.ToString().Replace(TEXT("_"), TEXT(" ")).ParseIntoArray(Words, TEXT(" "));
	for (const FString& Part : EWFeelLines::BakesOwn)
	{
		for (const FString& W : Words)
		{
			bBakesOwnBread |= W.Equals(Part, ESearchCase::CaseSensitive);
		}
	}
	// ticks spreiden over de NPC's
	PrimaryComponentTick.TickInterval = FMath::FRandRange(0.8f, 1.2f);
}

void UEWFeelingsComponent::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
	Super::TickComponent(DeltaTime, TickType, ThisTickFunction);
	const UEWTimeWeatherSubsystem* TW = GetWorld()->GetSubsystem<UEWTimeWeatherSubsystem>();
	if (!TW)
	{
		return;
	}
	const double Now = GetNowHour();

	if (!bStarted)
	{
		// net als het dagritme: na ew.Load eerst de klok laten terugzetten (hooguit 5 s)
		const UEWSaveSubsystem* Saves = UEWSaveSubsystem::Get(this);
		StartWait += DeltaTime;
		if (Saves && Saves->HasPendingClock() && StartWait < 5.f)
		{
			return;
		}
		bStarted = true;
		const UEWPopulationSubsystem* Population = UEWPopulationSubsystem::Get(this);
		const FEWSavedNPC* Record = Population ? Population->FindRecord(UEWPopulationSubsystem::MakeKey(GetOwner())) : nullptr;
		if (!bRestored && Record && Record->bHasFeelings)
		{
			SetState(Record->Feelings);
		}
		if (!bRestored || State.LastHour <= 0.0)
		{
			RandomizeStart();
			SeedRoutineMemory(Now);
			State.LastHour = Now;
		}
		UE_LOG(LogExoworld, Verbose, TEXT("[EW] gevoel %s: %s"), *GetOwner()->GetName(), bRestored ? TEXT("teruggezet") : TEXT("nieuw"));
	}

	// welke activiteit: alleen als hij er is (onderweg = geen activiteit)
	const UEWDailyRoutineComponent* R = Routine.Get();
	const FName Activity = R && R->HasArrived() ? R->GetActivity() : NAME_None;
	if (Activity != CurrentActivity)
	{
		BeginActivity(Activity, Activity.IsNone() ? NAME_None : ComputeZone(), Activity.IsNone() ? NAME_None : ComputeCompany(), Now);
	}

	MaybeImplicitMeal(TW->GetTimeOfDay(), Now);
	MaybeBark();
	MaybeChat();
	MaybeGreetPassing();
	MaybeServe();

	double Elapsed = Now - State.LastHour;
	if (Elapsed < -12.0)
	{
		Elapsed += 365.0 * 24.0;   // jaarwisseling
	}
	if (Elapsed < 0.0 || Elapsed > 24.0 * 30.0)
	{
		State.LastHour = Now;      // klok teruggezet of onzin: niet inhalen
		return;
	}
	if (Elapsed >= UpdateStepHours)
	{
		const float Light = FMath::Clamp((TW->GetSunElevation() + 6.f) / 12.f, 0.f, 1.f);
		const EEWWeather Weather = TW->GetWeather();
		const float Wet = Weather == EEWWeather::Storm ? 1.f : Weather == EEWWeather::Regen ? 0.6f : 0.f;
		bNearWarmth = EWWarmth::Near(GetOwner(), WarmthSourceRadius);
		const double Catch = FMath::Min(Elapsed, static_cast<double>(MaxCatchUpHours));
		Advance(Catch, Light, Wet);
		// grote sprong (ew.Time vooruit, lang weg): de maaltijden in die uren tellen mee (2026-11-26: na een sprong van 10
		// uur had iedereen honger); per maaltijdmoment (7, 12.5, 18 uur) een maaltijd, brood uit huis zolang er is
		if (Catch > 2.0 && bImplicitMeals)
		{
			int32 Meals = 0;
			for (double H = Now - Catch; H < Now; H += 0.25)
			{
				const double Day = FMath::Fmod(H, 24.0);
				for (const double M : { 7.0, 12.5, 18.0 })
				{
					Meals += (Day <= M && Day + 0.25 > M) ? 1 : 0;
				}
			}
			if (Meals > 0)
			{
				State.Hunger = FMath::Clamp(State.Hunger + ImplicitMealGain * Meals, 0.f, 1.f);
				State.Bread = FMath::Max(0, State.Bread - Meals);
				State.LastMealHour = Now;
			}
		}
		State.LastHour = Now;
	}
}

void UEWFeelingsComponent::SimulateRoutine(double StartHour, double Hours, double LogEveryHours, bool bKeep, const FString& Label, bool bSimChoose)
{
	UEWDailyRoutineComponent* R = Routine.IsValid() ? Routine.Get() : GetOwner()->FindComponentByClass<UEWDailyRoutineComponent>();
	if (!R || R->Stops.Num() == 0)
	{
		return;
	}
	if (bSimChoose)
	{
		R->EnsureOptions();
	}
	TGuardValue<bool> SimGuard(bSimulating, true);
	const FEWFeelingsState Saved = State;
	const FName SavedActivity = CurrentActivity, SavedZone = CurrentZone, SavedCompany = CurrentCompany;
	const double SavedStart = ActivityStartHour;
	int32 SimPlanned = INDEX_NONE, SimChosen = INDEX_NONE, SimChoices = 0;
	double SimNext = 0.0;
	TMap<FString, int32> SimChoiceLog;

	constexpr double Dt = 0.25;
	double Next = StartHour;
	float MoodSum = 0.f, MoodMin = 1.f, MoodMax = 0.f;
	int32 Samples = 0;
	for (double T = StartHour; T < StartHour + Hours; T += Dt)
	{
		const int32 Day = FMath::FloorToInt(T / 24.0);
		const float Hour = static_cast<float>(T - Day * 24.0);
		const int32 Weekday = UEWTimeWeatherSubsystem::WeekdayOfDay(FMath::Clamp(Day, 1, 365));
		const int32 Planned = R->FindStopForHour(Hour, Weekday);
		int32 Stop = Planned;
		// keuze in de vrije tijd zoals UEWDailyRoutineComponent::ChooseStop, zonder lopen: afstand telt niet (alleen de
		// geplande stop een klein voordeel), openingstijden wel; de beste i.p.v. gewogen uit de top 3 (leesbaar)
		const FEWFeelingActivity* PA = R->Stops.IsValidIndex(Planned) ? FindActivity(R->Stops[Planned].Activity) : nullptr;
		if (bSimChoose && PA && PA->bFree)
		{
			if (Planned != SimPlanned || T >= SimNext)
			{
				float Best = -1.f;
				int32 BestIndex = Planned;
				for (int32 i = 0; i < R->Stops.Num(); ++i)
				{
					const FEWRoutineStop& S = R->Stops[i];
					const FEWFeelingActivity* A = FindActivity(S.Activity);
					if (i != Planned && (!A || (!S.bOptionOnly && !A->bFree) || (S.bOptionOnly && !UEWDailyRoutineComponent::IsPlaceOpen(S.Activity, Hour, Weekday))))
					{
						continue;
					}
					const FName Zone(*FString::Printf(TEXT("Z%d_%d"), FMath::FloorToInt(S.Location.X / ZoneCellSize), FMath::FloorToInt(S.Location.Y / ZoneCellSize)));
					float Score = FMath::Max(0.f, ScoreActivity(S.Activity, Zone, A && A->Company > 0.f ? FName(TEXT("anderen")) : FName(TEXT("alleen")), i == Planned, Weekday));
					Score *= (i == SimChosen ? 1.15f : 1.f) * (i == Planned ? 1.f : 0.85f);
					if (Score > Best)
					{
						Best = Score;
						BestIndex = i;
					}
				}
				SimPlanned = Planned;
				SimChosen = BestIndex;
				SimNext = T + 0.75;
			}
			Stop = SimChosen;
		}
		const FName Activity = R->Stops.IsValidIndex(Stop) ? R->Stops[Stop].Activity : NAME_None;
		if (Stop != Planned && Activity != CurrentActivity)
		{
			++SimChoices;
			SimChoiceLog.FindOrAdd(FString::Printf(TEXT("%s->%s"), *R->Stops[Planned].Activity.ToString(), *Activity.ToString()))++;
		}
		if (Activity != CurrentActivity && R->Stops.IsValidIndex(Stop))
		{
			const FVector P = R->Stops[Stop].Location;
			const FName Zone(*FString::Printf(TEXT("Z%d_%d"), FMath::FloorToInt(P.X / ZoneCellSize), FMath::FloorToInt(P.Y / ZoneCellSize)));
			const FEWFeelingActivity* A = FindActivity(Activity);
			const bool bSocial = A && A->Company > 0.f;
			BeginActivity(Activity, Zone, bSocial ? FName(TEXT("anderen")) : FName(TEXT("alleen")), T);
		}
		MaybeImplicitMeal(Hour, T);
		// licht: grof uit het uur (november: op ~8, onder ~16,75)
		const float Light = FMath::Clamp(FMath::Min(Hour - 7.5f, 17.25f - Hour), 0.f, 1.f);
		Advance(Dt, Light, 0.f);
		State.LastHour = T + Dt;
		MoodSum += State.Mood; MoodMin = FMath::Min(MoodMin, State.Mood); MoodMax = FMath::Max(MoodMax, State.Mood); ++Samples;
		if (LogEveryHours > 0.0 && T + Dt >= Next + LogEveryHours - 1e-3)
		{
			Next += LogEveryHours;
			UE_LOG(LogExoworld, Display, TEXT("[EW] sim %s dag %d %05.2f %-9s mood %.2f %-8s energy %.2f %-7s | F %.2f E %.2f W %.2f J %.2f C %.2f | dop %.2f x%.2f"),
				*Label, Day, Hour + Dt, *(CurrentActivity.ToString() + (Stop != Planned ? TEXT("*") : TEXT(""))), State.Mood, MoodLabel(State.Mood), State.AxisEnergy, EnergyLabel(State.AxisEnergy),
				GetNeed(EEWNeed::Fullness), GetNeed(EEWNeed::NeedEnergy), GetNeed(EEWNeed::Wonder), GetNeed(EEWNeed::Joy), GetNeed(EEWNeed::NeedCalm),
				LastDopamine, LastFactor);
		}
	}
	UE_LOG(LogExoworld, Display, TEXT("[EW] sim %s: %.0f uur, mood gem. %.2f (min %.2f, max %.2f), eind %s/%s"), *Label, Hours,
		Samples ? MoodSum / Samples : 0.f, MoodMin, MoodMax, MoodLabel(State.Mood), EnergyLabel(State.AxisEnergy));
	FString Choices;
	for (const TPair<FString, int32>& C : SimChoiceLog)
	{
		Choices += FString::Printf(TEXT(" %s x%d"), *C.Key, C.Value);
	}
	UE_LOG(LogExoworld, Display, TEXT("[EW] sim %s: %d keer anders dan gepland:%s; %d sleutels in het geheugen"), *Label, SimChoices,
		Choices.IsEmpty() ? TEXT(" -") : *Choices, State.Memory.Num());

	if (!bKeep)
	{
		State = Saved;
		CurrentActivity = SavedActivity; CurrentZone = SavedZone; CurrentCompany = SavedCompany;
		ActivityStartHour = SavedStart;
	}
}

static FAutoConsoleCommandWithWorldAndArgs GEWNPCFeelSimCommand(
	TEXT("ew.NPCFeelSim"),
	TEXT("ew.NPCFeelSim <uren> [naamdeel|*] [logelke uren] [keep] [vast] - rekent de gevoelens door met het dagritme (en keuzes; vast = zonder) zonder te lopen ")
	TEXT("(vanaf nu; zonder keep daarna weer terug). Logt per NPC een samenvatting, met een naamdeel ook het verloop."),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		const double Hours = Args.Num() > 0 ? FCString::Atod(*Args[0]) : 24.0;
		const FString Filter = Args.Num() > 1 && Args[1] != TEXT("*") ? Args[1] : FString();
		const double Every = Args.Num() > 2 ? FCString::Atod(*Args[2]) : (Filter.IsEmpty() ? 0.0 : 2.0);
		const bool bKeep = Args.Contains(TEXT("keep"));
		const bool bChoose = !Args.Contains(TEXT("vast"));
		const UEWTimeWeatherSubsystem* TW = World->GetSubsystem<UEWTimeWeatherSubsystem>();
		const double Now = TW ? TW->GetDayOfYear() * 24.0 + TW->GetTimeOfDay() : 24.0;
		for (TActorIterator<APawn> It(World); It; ++It)
		{
			UEWFeelingsComponent* Fe = It->FindComponentByClass<UEWFeelingsComponent>();
#if WITH_EDITOR
			const FString Name = It->GetActorLabel().IsEmpty() ? It->GetName() : It->GetActorLabel();
#else
			const FString Name = It->GetName();
#endif
			if (Fe && (Filter.IsEmpty() || Name.Contains(Filter)))
			{
				Fe->SimulateRoutine(Now, Hours, Every, bKeep, Name, bChoose);
			}
		}
	}));

static FAutoConsoleCommandWithWorldAndArgs GEWNPCFeelCommand(
	TEXT("ew.NPCFeel"),
	TEXT("ew.NPCFeel [naamdeel] - logt de gevoelens van NPC's: mood/energy, needs, factoren, laatste dopamine, geheugen."),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		const FString Filter = Args.Num() > 0 ? Args[0] : FString();
		int32 N = 0;
		for (TActorIterator<APawn> It(World); It; ++It)
		{
			const UEWFeelingsComponent* Fe = It->FindComponentByClass<UEWFeelingsComponent>();
			if (!Fe || (!Filter.IsEmpty() && !It->GetName().Contains(Filter)
#if WITH_EDITOR
				&& !It->GetActorLabel().Contains(Filter)
#endif
				))
			{
				continue;
			}
			++N;
			const FEWFeelingsState& S = Fe->GetState();
#if WITH_EDITOR
			const FString Name = It->GetActorLabel().IsEmpty() ? It->GetName() : It->GetActorLabel();
#else
			const FString Name = It->GetName();
#endif
			UE_LOG(LogExoworld, Display, TEXT("[EW] gevoel %s: mood %.2f (%s), energy %.2f (%s), bezig: %s, dopamine %.2f (x%.2f), tempo x%.2f, zin: %s, persoonlijkheid %.2f/%.2f/%.2f"),
				*Name, S.Mood, UEWFeelingsComponent::MoodLabel(S.Mood), S.AxisEnergy, UEWFeelingsComponent::EnergyLabel(S.AxisEnergy),
				Fe->GetCurrentActivity().IsNone() ? TEXT("onderweg") : *Fe->GetCurrentActivity().ToString(), Fe->LastDopamine, Fe->LastFactor, Fe->GetWalkSpeedScale(), *Fe->GetLineKey(), Fe->MoodBase, Fe->UberIch, Fe->CalmBase);
			UE_LOG(LogExoworld, Display, TEXT("[EW] gevoel %s:   needs fullness %.2f energy %.2f wonder %.2f joy %.2f calm %.2f | brood %d, stuivers %d%s"), *Name,
				Fe->GetNeed(EEWNeed::Fullness), Fe->GetNeed(EEWNeed::NeedEnergy), Fe->GetNeed(EEWNeed::Wonder), Fe->GetNeed(EEWNeed::Joy),
				Fe->GetNeed(EEWNeed::NeedCalm), Fe->GetBread(), Fe->GetCoins(), Fe->bNearWarmth ? TEXT(" | bij een warmtebron") : TEXT(""));
			UE_LOG(LogExoworld, Display, TEXT("[EW] gevoel %s:   factoren hunger %.2f rest %.2f calm %.2f company %.2f new %.2f make %.2f warmte %.2f veilig %.2f aanzien %.2f joyvoorraad %.2f"),
				*Name, S.Hunger, S.Rest, S.FactorCalm, S.Company, S.NewThings, S.Make, S.Warmth, S.Safety, S.Esteem, S.JoyStock);
			TArray<FEWDopamineMemory> Mem = S.Memory;
			Mem.Sort([](const FEWDopamineMemory& A, const FEWDopamineMemory& B) { return A.LastHour > B.LastHour; });
			for (int32 i = 0; i < FMath::Min(3, Mem.Num()); ++i)
			{
				UE_LOG(LogExoworld, Display, TEXT("[EW] gevoel %s:   geheugen %s h %.1f, x%.2f nu"), *Name, *Mem[i].Key.ToString(), Mem[i].H,
					Fe->GetRepeatFactor(Mem[i].Key, S.LastHour, Fe->GetNeed(EEWNeed::NeedCalm)));
			}
		}
		UE_LOG(LogExoworld, Display, TEXT("[EW] %d NPC's met gevoelens"), N);
	}));

static FAutoConsoleCommandWithWorldAndArgs GEWNPCBarkCommand(
	TEXT("ew.NPCBark"),
	TEXT("ew.NPCBark <naamdeel> - laat de NPC meteen een zinnetje naar zijn gevoel zeggen (ondertitel), zonder wachttijd."),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		const FString Filter = Args.Num() > 0 ? Args[0] : FString();
		for (TActorIterator<APawn> It(World); It; ++It)
		{
			const UEWFeelingsComponent* Fe = It->FindComponentByClass<UEWFeelingsComponent>();
#if WITH_EDITOR
			const FString Name = It->GetActorLabel();
#else
			const FString Name = It->GetName();
#endif
			if (!Fe || Filter.IsEmpty() || !Name.Contains(Filter))
			{
				continue;
			}
			const FString Line = Fe->PickLine();
			if (UEWSubtitleSubsystem* Subtitles = UEWSubtitleSubsystem::Get(World))
			{
				Subtitles->ShowLine(Fe->SpeakerName, FText::FromString(Line), 0.f, true);
			}
			UE_LOG(LogExoworld, Display, TEXT("[EW] gevoel %s zegt (%s): %s"), *Name, *Fe->GetLineKey(), *Line);
			return;
		}
	}));
