#include "EWEconomySubsystem.h"

#include "Engine/World.h"
#include "EWSaveSubsystem.h"
#include "EWTimeWeatherSubsystem.h"
#include "Engine/GameInstance.h"
#include "ExoworldCore.h"
#include "HAL/IConsoleManager.h"
#include "EngineUtils.h"
#include "Engine/StaticMeshActor.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"

namespace
{
	const FName Graan(TEXT("graan"));
	const FName Meel(TEXT("meel"));
	const FName Brood(TEXT("brood"));

	/** Per beroep (naamdeel): grondstof, product, hoeveel grondstof per stuk werk, hoeveel product. */
	struct FStep
	{
		const TCHAR* Who;
		FName In;
		FName Out;
		int32 InPer;
		int32 OutPer;
	};
	// beroep = een heel woord van de naam (2026-11-26: met Contains bakte de Pottenbakker brood en oogsten Kaasboer en
	// Eierboerin graan); meerdere woorden met '|'
	const FStep Steps[] = {
		// dagtest 2026-11-26: met 6 per keer 60 zakken graan tegen 4 gemalen; boerderijen eten ook zelf, oogst is seizoen
		// oogst alleen in de oogsttijd (2026-11-26, seizoenen): 1 zak per stuk werk (dagtest augustus: ~21 stukken werk per
		// dag -> ~1950 zakken per oogst; de molen gebruikt ~4 per dag = ~1460 per jaar, dus een klein overschot; met 6 per
		// keer was het 126 per dag); de rest van het jaar komt er geen graan bij, de stad leeft van de schuren
		{ TEXT("Boer|Boerin|Keuterboer"), NAME_None, Graan, 0, 1 },
		{ TEXT("Molenaar"), Graan, Meel, 4, 4 },                       // malen
		{ TEXT("Bakker"), Meel, Brood, 2, 12 },                        // bakken: een baksel broden
		// karavaanland (2026-12-03): geen molen; graan wordt thuis met een handmolen gemalen en meteen tot nan gebakken
		{ TEXT("Thuisbakker"), Graan, Brood, 2, 10 },
		// Jalal staat voor de akkers van het hele dorp: 8 zakken per stuk werk, 3 per dag x ~61 oogstdagen = ~1460 zakken,
		// genoeg voor Mahrokh (2 x 2 per dag = ~1460 per jaar) samen met de beginvoorraad (2026-12-03, narekening)
		{ TEXT("Pachter"), NAME_None, Graan, 0, 8 },
	};

	/** Karavaanland: bewoners hebben persoonsnamen, geen beroepsnamen. Beroep per naam (2026-12-03, roadmap 2.9). */
	FString RegionRole(const FString& RegionKey, const FString& Who)
	{
		if (RegionKey == TEXT("karavaan"))
		{
			if (Who.Contains(TEXT("Jalal"))) { return TEXT("Pachter"); }          // pachter op de akkers
			if (Who.Contains(TEXT("Mahrokh"))) { return TEXT("Thuisbakker"); }    // bakt 's ochtends en 's middags voor de serai
		}
		return Who;
	}

	bool HasRole(const FString& Who, const TCHAR* Roles)
	{
		TArray<FString> Words, Wanted;
		Who.ParseIntoArray(Words, TEXT(" "));
		for (FString& W : Words)
		{
			TArray<FString> Parts;
			W.ParseIntoArray(Parts, TEXT("_"));
			W = Parts.Num() ? Parts.Last() : W;
		}
		FString(Roles).ParseIntoArray(Wanted, TEXT("|"));
		for (const FString& W : Words)
		{
			for (const FString& R : Wanted)
			{
				if (W.Equals(R, ESearchCase::CaseSensitive))
				{
					return true;
				}
			}
		}
		return false;
	}
}

UEWEconomySubsystem* UEWEconomySubsystem::Get(const UObject* WorldContext)
{
	const UWorld* World = WorldContext ? WorldContext->GetWorld() : nullptr;
	return World ? World->GetSubsystem<UEWEconomySubsystem>() : nullptr;
}

bool UEWEconomySubsystem::ShouldCreateSubsystem(UObject* Outer) const
{
	const UWorld* World = Cast<UWorld>(Outer);
	return World && World->IsGameWorld();
}

const UEWEconomySubsystem::FRegion& UEWEconomySubsystem::GetRegion() const
{
	if (!bRegionSet)
	{
		bRegionSet = true;
		const FString Map = GetWorld() ? UWorld::RemovePIEPrefix(GetWorld()->GetMapName()) : FString();
		if (Map.Contains(TEXT("Karavaan")))
		{
			// Zagros: graan (gerst, tarwe) van eind mei tot in juli ❓; munt: zilveren shahi ❓ (kenners nakijken)
			Region = FRegion{TEXT("karavaan"), TEXT("Economie.karavaan."), 145, 205, TEXT("shahi"), TEXT("shahi"), 250, 6, 20};
		}
		else
		{
			Region = FRegion{TEXT("hattem"), TEXT("Economie."), 196, 288, TEXT("stuiver"), TEXT("stuivers"), 400, 8, 30};
		}
	}
	return Region;
}

FString UEWEconomySubsystem::CoinText(int32 N) const
{
	const FRegion& R = GetRegion();
	return FString::Printf(TEXT("%d %s"), N, N == 1 ? *R.Coin : *R.Coins);
}

void UEWEconomySubsystem::Seed()
{
	if (bSeeded)
	{
		return;
	}
	bSeeded = true;
	// beginvoorraad (de stad heeft wat in de schuren en bij de bakker), of de bewaarde uit de savegame (feiten
	// "Economie.<goed>", 2026-11-26)
	const UEWSaveSubsystem* Save = GetWorld() && GetWorld()->GetGameInstance() ? GetWorld()->GetGameInstance()->GetSubsystem<UEWSaveSubsystem>() : nullptr;
	const FRegion& R = GetRegion();
	auto Start = [Save, &R](FName Good, int32 Default)
	{
		const int32 Saved = Save ? Save->GetFact(FName(*(R.FactPrefix + Good.ToString())), -1) : -1;
		return Saved >= 0 ? Saved : Default;
	};
	Stock.Add(Graan, Start(Graan, R.StartGrain));   // wintervoorraad in de schuren tot de volgende oogst (2026-11-26)
	Stock.Add(Meel, Start(Meel, R.StartFlour));
	Stock.Add(Brood, Start(Brood, R.StartBread));
	UpdateStallDisplay();
}

void UEWEconomySubsystem::UpdateStallDisplay()
{
	UWorld* World = GetWorld();
	if (!World)
	{
		return;
	}
	// elke keer opnieuw zoeken (World Partition: cellen met kramen laden later; dit gebeurt alleen bij een verandering)
	{
		BreadBaskets.Reset();
		for (TActorIterator<AStaticMeshActor> It(World); It; ++It)
		{
			const UStaticMesh* Mesh = It->GetStaticMeshComponent() ? It->GetStaticMeshComponent()->GetStaticMesh() : nullptr;
			if (Mesh && Mesh->GetName().Contains(TEXT("Mand_Brood")))
			{
				BreadBaskets.Add(*It);
			}
		}
		// vaste, gemengde volgorde (hash van de naam): elke kraam raakt geleidelijk leeg, niet eerst één hele kraam
		// (test 2026-11-26: op naam bleef de bakkerskraam bij 10 brood vol en waren andere kramen al leeg)
		BreadBaskets.Sort([](const TWeakObjectPtr<AActor>& A, const TWeakObjectPtr<AActor>& B)
		{
			return A.IsValid() && B.IsValid() && GetTypeHash(A->GetName()) < GetTypeHash(B->GetName());
		});
	}
	// per kraam (manden binnen 3 m van elkaar): elke kraam toont zijn deel van de voorraad, dus overal raakt het
	// geleidelijk leeg (test 2026-11-26: over alle manden samen bleef de bakkerskraam bij 15 brood vol)
	const float Frac = FMath::Clamp(Stock.FindRef(Brood) / 30.f, 0.f, 1.f);
	TArray<int32> Group;
	Group.Init(-1, BreadBaskets.Num());
	for (int32 i = 0; i < BreadBaskets.Num(); ++i)
	{
		if (Group[i] >= 0 || !BreadBaskets[i].IsValid())
		{
			continue;
		}
		Group[i] = i;
		for (int32 j = i + 1; j < BreadBaskets.Num(); ++j)
		{
			if (Group[j] < 0 && BreadBaskets[j].IsValid()
				&& FVector::Dist2D(BreadBaskets[i]->GetActorLocation(), BreadBaskets[j]->GetActorLocation()) < 300.f)
			{
				Group[j] = i;
			}
		}
	}
	TMap<int32, int32> Size, Seen;
	for (int32 g : Group)
	{
		Size.FindOrAdd(g)++;
	}
	for (int32 i = 0; i < BreadBaskets.Num(); ++i)
	{
		if (AActor* A = BreadBaskets[i].Get())
		{
			const int32 k = Seen.FindOrAdd(Group[i])++;
			A->SetActorHiddenInGame(k >= FMath::CeilToInt(Size[Group[i]] * Frac));
		}
	}
}

void UEWEconomySubsystem::Store()
{
	UEWSaveSubsystem* Save = GetWorld() && GetWorld()->GetGameInstance() ? GetWorld()->GetGameInstance()->GetSubsystem<UEWSaveSubsystem>() : nullptr;
	if (!Save)
	{
		return;
	}
	for (const TPair<FName, int32>& P : Stock)
	{
		Save->SetFact(FName(*(GetRegion().FactPrefix + P.Key.ToString())), P.Value);
	}
	UpdateStallDisplay();
}

int32 UEWEconomySubsystem::Produce(const FString& InWho, FString& OutMissing)
{
	Seed();
	const FString Who = RegionRole(GetRegion().Key, InWho);
	for (const FStep& S : Steps)
	{
		if (!HasRole(Who, S.Who))
		{
			continue;
		}
		if (S.In.IsNone() && !IsHarvest())
		{
			return 0;   // buiten de oogsttijd: geen graan, ook geen gedachte (er ontbreekt niets)
		}
		if (!S.In.IsNone())
		{
			int32& Have = Stock.FindOrAdd(S.In);
			if (Have < S.InPer)
			{
				OutMissing = S.In.ToString();
				return 0;
			}
			Have -= S.InPer;
		}
		Stock.FindOrAdd(S.Out) += S.OutPer;
		Made.FindOrAdd(S.Out) += S.OutPer;
		UE_LOG(LogExoworld, Display, TEXT("[EW] economie: %s maakt %d %s (voorraad %d)"), *Who, S.OutPer, *S.Out.ToString(), Stock[S.Out]);
		Store();
		return S.OutPer;
	}
	return 0;
}

bool UEWEconomySubsystem::IsHarvest() const
{
	const UEWTimeWeatherSubsystem* TW = GetWorld() ? GetWorld()->GetSubsystem<UEWTimeWeatherSubsystem>() : nullptr;
	const int32 Day = TW ? TW->GetDayOfYear() : 135;
	return Day >= GetRegion().HarvestFrom && Day <= GetRegion().HarvestTo;
}

bool UEWEconomySubsystem::TakeBread()
{
	Seed();
	int32& Have = Stock.FindOrAdd(Brood);
	if (Have <= 0)
	{
		return false;
	}
	--Have;
	Store();
	return true;
}

void UEWEconomySubsystem::Log()
{
	Seed();
	UE_LOG(LogExoworld, Display, TEXT("[EW] economie (%s): voorraad graan %d, meel %d, brood %d | gemaakt graan %d, meel %d, brood %d | brood %s, %s (oogst dag %d-%d)"),
		*GetRegion().Key, Stock.FindRef(Graan), Stock.FindRef(Meel), Stock.FindRef(Brood), Made.FindRef(Graan), Made.FindRef(Meel), Made.FindRef(Brood),
		*CoinText(GetBreadPrice()), IsHarvest() ? TEXT("oogsttijd") : TEXT("geen oogst"), GetRegion().HarvestFrom, GetRegion().HarvestTo);
}

static FAutoConsoleCommandWithWorldAndArgs GEWEconomyCommand(
	TEXT("ew.Economy"),
	TEXT("ew.Economy [brood] - voorraden en productie van de keten graan -> meel -> brood; met een getal: zet de broodvoorraad (test kraam)."),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		if (UEWEconomySubsystem* E = UEWEconomySubsystem::Get(World))
		{
			if (Args.Num() >= 1)
			{
				E->SetStockForTest(FName(TEXT("brood")), FCString::Atoi(*Args[0]));   // ew.Economy <brood>: kraam testen
			}
			E->Log();
		}
	}));
