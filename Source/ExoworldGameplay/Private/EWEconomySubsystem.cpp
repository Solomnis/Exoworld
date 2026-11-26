#include "EWEconomySubsystem.h"

#include "Engine/World.h"
#include "EWSaveSubsystem.h"
#include "Engine/GameInstance.h"
#include "ExoworldCore.h"
#include "HAL/IConsoleManager.h"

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
		{ TEXT("Boer|Boerin|Keuterboer"), NAME_None, Graan, 0, 2 },   // oogst: zakken graan voor de stad
		{ TEXT("Molenaar"), Graan, Meel, 4, 4 },                       // malen
		{ TEXT("Bakker"), Meel, Brood, 2, 12 },                        // bakken: een baksel broden
	};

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
	auto Start = [Save](FName Good, int32 Default)
	{
		const int32 Saved = Save ? Save->GetFact(FName(*(TEXT("Economie.") + Good.ToString())), -1) : -1;
		return Saved >= 0 ? Saved : Default;
	};
	Stock.Add(Graan, Start(Graan, 20));
	Stock.Add(Meel, Start(Meel, 8));
	Stock.Add(Brood, Start(Brood, 30));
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
		Save->SetFact(FName(*(TEXT("Economie.") + P.Key.ToString())), P.Value);
	}
}

int32 UEWEconomySubsystem::Produce(const FString& Who, FString& OutMissing)
{
	Seed();
	for (const FStep& S : Steps)
	{
		if (!HasRole(Who, S.Who))
		{
			continue;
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

void UEWEconomySubsystem::Log() const
{
	UE_LOG(LogExoworld, Display, TEXT("[EW] economie: voorraad graan %d, meel %d, brood %d | gemaakt graan %d, meel %d, brood %d"),
		Stock.FindRef(Graan), Stock.FindRef(Meel), Stock.FindRef(Brood), Made.FindRef(Graan), Made.FindRef(Meel), Made.FindRef(Brood));
}

static FAutoConsoleCommandWithWorldAndArgs GEWEconomyCommand(
	TEXT("ew.Economy"),
	TEXT("ew.Economy - voorraden en productie van de keten graan -> meel -> brood."),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>&, UWorld* World)
	{
		if (const UEWEconomySubsystem* E = UEWEconomySubsystem::Get(World))
		{
			E->Log();
		}
	}));
