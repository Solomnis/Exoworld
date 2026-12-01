#include "EWStreetGraphSubsystem.h"

#include "Dom/JsonObject.h"
#include "Engine/World.h"
#include "EWTimeWeatherSubsystem.h"
#include "ExoworldCore.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"

UEWStreetGraphSubsystem* UEWStreetGraphSubsystem::Get(const UObject* WorldContext)
{
	const UWorld* World = WorldContext ? WorldContext->GetWorld() : nullptr;
	return World ? World->GetSubsystem<UEWStreetGraphSubsystem>() : nullptr;
}

bool UEWStreetGraphSubsystem::ShouldCreateSubsystem(UObject* Outer) const
{
	const UWorld* World = Cast<UWorld>(Outer);
	return World && World->IsGameWorld();
}

void UEWStreetGraphSubsystem::EnsureLoaded()
{
	if (bLoaded)
	{
		return;
	}
	bLoaded = true;
	// alleen op de kaart van Hattem (de graaf ligt in Hattem-coördinaten)
	if (!GetWorld() || !GetWorld()->GetMapName().Contains(TEXT("Hattem")))
	{
		return;
	}
	const FString Path = FPaths::Combine(FPaths::ProjectDir(), TEXT("Art/Terrain/Hattem_1535/stratengraaf.json"));
	FString Text;
	TSharedPtr<FJsonObject> Root;
	if (!FFileHelper::LoadFileToString(Text, *Path) || !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), Root) || !Root)
	{
		UE_LOG(LogExoworld, Warning, TEXT("[EW] stratengraaf: %s niet gelezen"), *Path);
		return;
	}
	for (const TSharedPtr<FJsonValue>& V : Root->GetArrayField(TEXT("nodes")))
	{
		const TArray<TSharedPtr<FJsonValue>>& P = V->AsArray();
		Nodes.Add(FVector2D(P[0]->AsNumber(), P[1]->AsNumber()));
	}
	Adjacent.SetNum(Nodes.Num());
	int32 Id = 0;
	for (const TSharedPtr<FJsonValue>& V : Root->GetArrayField(TEXT("edges")))
	{
		const TArray<TSharedPtr<FJsonValue>>& E = V->AsArray();
		const int32 A = static_cast<int32>(E[0]->AsNumber());
		const int32 B = static_cast<int32>(E[1]->AsNumber());
		if (!Nodes.IsValidIndex(A) || !Nodes.IsValidIndex(B))
		{
			continue;
		}
		const bool bGate = E[3]->AsString() == TEXT("poort");
		FEdge AB;
		AB.To = B;
		AB.Length = static_cast<float>(E[2]->AsNumber());
		AB.bGate = bGate;
		AB.bBridge = E[3]->AsString() == TEXT("brug");
		AB.Id = Id;
		FEdge BA = AB;
		BA.To = A;
		Adjacent[A].Add(AB);
		Adjacent[B].Add(BA);
		++Id;
	}
	UE_LOG(LogExoworld, Display, TEXT("[EW] stratengraaf: %d knopen, %d verbindingen"), Nodes.Num(), Id);
}

int32 UEWStreetGraphSubsystem::Nearest(const FVector& P, float& OutDist) const
{
	int32 Best = INDEX_NONE;
	float BestD = TNumericLimits<float>::Max();
	const FVector2D Q(P.X, P.Y);
	for (int32 i = 0; i < Nodes.Num(); ++i)
	{
		const float D = FVector2D::DistSquared(Nodes[i], Q);
		if (D < BestD && Adjacent[i].Num() > 0)
		{
			BestD = D;
			Best = i;
		}
	}
	OutDist = FMath::Sqrt(BestD);
	return Best;
}

float UEWStreetGraphSubsystem::GroundZ(const FVector2D& P, float Fallback) const
{
	FHitResult Hit;
	FCollisionQueryParams Params(SCENE_QUERY_STAT(EWStreetGround), false);
	if (GetWorld()->LineTraceSingleByChannel(Hit, FVector(P.X, P.Y, Fallback + 3000.f), FVector(P.X, P.Y, Fallback - 3000.f),
		ECC_WorldStatic, Params))
	{
		return static_cast<float>(Hit.ImpactPoint.Z) + 90.f;
	}
	return Fallback;
}

bool UEWStreetGraphSubsystem::FindRoute(const FVector& From, const FVector& To, uint32 Seed, TArray<FVector>& OutPoints, float MinSpacing)
{
	EnsureLoaded();
	OutPoints.Reset();
	if (Nodes.Num() == 0)
	{
		return false;
	}
	float DFrom = 0.f, DTo = 0.f;
	const int32 S = Nearest(From, DFrom);
	const int32 G = Nearest(To, DTo);
	constexpr float MaxOff = 15000.f;   // 150 m van de straat: dan niet (open veld, eigen erf)
	if (S == INDEX_NONE || G == INDEX_NONE || S == G || DFrom > MaxOff || DTo > MaxOff)
	{
		return false;
	}
	const UEWTimeWeatherSubsystem* TW = GetWorld()->GetSubsystem<UEWTimeWeatherSubsystem>();
	const float Hour = TW ? TW->GetTimeOfDay() : 12.f;
	const bool bNight = Hour >= 21.f || Hour < 5.f;

	auto Noise = [Seed](int32 EdgeId)
	{
		const uint32 H = HashCombine(Seed, static_cast<uint32>(EdgeId) * 2654435761u);
		return static_cast<float>(H % 1000) / 1000.f;            // 0..1
	};

	// A* (afstand in een rechte lijn als schatting; ruis is >= 0,7 x lengte, dus 0,7 x hemelsbreed blijft onderschat)
	TArray<float> Cost;
	TArray<int32> Prev;
	TArray<bool> PrevCrossing;                                     // laatste stuk was een poort of brug
	Cost.Init(TNumericLimits<float>::Max(), Nodes.Num());
	Prev.Init(INDEX_NONE, Nodes.Num());
	PrevCrossing.Init(false, Nodes.Num());
	struct FOpen
	{
		float F;
		int32 Node;
		bool operator<(const FOpen& O) const { return F < O.F; }
	};
	TArray<FOpen> Open;
	Cost[S] = 0.f;
	Open.HeapPush({ 0.f, S });
	while (Open.Num() > 0)
	{
		FOpen Cur;
		Open.HeapPop(Cur);
		if (Cur.Node == G)
		{
			break;
		}
		for (const FEdge& E : Adjacent[Cur.Node])
		{
			float W = E.Length * (0.7f + 0.6f * Noise(E.Id));
			if (E.bGate && bNight)
			{
				W += 200000.f;                                     // poort 's nachts dicht: alleen als het echt moet
			}
			const float C = Cost[Cur.Node] + W;
			if (C < Cost[E.To])
			{
				Cost[E.To] = C;
				Prev[E.To] = Cur.Node;
				PrevCrossing[E.To] = E.bGate || E.bBridge;
				Open.HeapPush({ C + 0.7f * static_cast<float>(FVector2D::Distance(Nodes[E.To], Nodes[G])), E.To });
			}
		}
	}
	if (Prev[G] == INDEX_NONE)
	{
		return false;
	}
	TArray<int32> Path;
	for (int32 N = G; N != INDEX_NONE; N = Prev[N])
	{
		Path.Insert(N, 0);
	}
	// 2026-12-01: de metselaar woont 74 m van zijn kerkplek, maar liep via het net ~316 m (437 s; gewoon over de navmesh
	// 176 s): bij zijn huis lopen twee straten dood. Dichtbij en een grote omweg: dan geen straatroute. Niet als de route
	// door een poort of over een brug gaat: dan zit er waarschijnlijk een muur of water tussen.
	{
		const float Direct = static_cast<float>(FVector::Dist2D(From, To));
		float Length = DFrom + DTo;
		bool bCrossing = false;
		for (int32 i = 1; i < Path.Num(); ++i)
		{
			Length += static_cast<float>(FVector2D::Distance(Nodes[Path[i - 1]], Nodes[Path[i]]));
			bCrossing |= PrevCrossing[Path[i]];
		}
		constexpr float NearDistance = 12000.f;
		constexpr float MaxDetour = 2.5f;
		if (!bCrossing && Direct < NearDistance && Length > MaxDetour * Direct)
		{
			UE_LOG(LogExoworld, Display, TEXT("[EW] stratengraaf: %.0f m via straten voor %.0f m hemelsbreed (van %s), dus zonder straatroute"),
				Length / 100.f, Direct / 100.f, *From.ToCompactString());
			return false;
		}
	}
	// uitdunnen; het eerste stuk (naar de straat) en het laatste (van de straat naar de stop) loopt de navmesh zelf
	FVector2D Last(From.X, From.Y);
	const float Z0 = static_cast<float>(From.Z);
	for (int32 i = 0; i < Path.Num(); ++i)
	{
		const FVector2D P = Nodes[Path[i]];
		const bool bEnd = i == Path.Num() - 1;
		if (FVector2D::Distance(P, Last) >= MinSpacing || (bEnd && FVector2D::Distance(P, Last) > 500.f))
		{
			const float Ref = OutPoints.Num() ? static_cast<float>(OutPoints.Last().Z) : Z0;
			OutPoints.Add(FVector(P.X, P.Y, GroundZ(P, Ref)));
			Last = P;
		}
	}
	return OutPoints.Num() > 0;
}

static FAutoConsoleCommandWithWorldAndArgs GEWRouteCommand(
	TEXT("ew.Route"),
	TEXT("ew.Route <x> <y> [seed] - route over de stratengraaf van de speler naar dat punt (tussenpunten in de log)."),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		UEWStreetGraphSubsystem* G = UEWStreetGraphSubsystem::Get(World);
		const APlayerController* PC = World ? World->GetFirstPlayerController() : nullptr;
		const APawn* Pawn = PC ? PC->GetPawn() : nullptr;
		if (!G || !Pawn || Args.Num() < 2)
		{
			UE_LOG(LogExoworld, Display, TEXT("[EW] route: gebruik ew.Route <x> <y> [seed]"));
			return;
		}
		const FVector To(FCString::Atof(*Args[0]), FCString::Atof(*Args[1]), Pawn->GetActorLocation().Z);
		const uint32 Seed = Args.Num() > 2 ? static_cast<uint32>(FCString::Atoi(*Args[2])) : 1u;
		TArray<FVector> Pts;
		const bool bOk = G->FindRoute(Pawn->GetActorLocation(), To, Seed, Pts);
		FString S;
		for (const FVector& P : Pts)
		{
			S += FString::Printf(TEXT(" (%.0f %.0f %.0f)"), P.X, P.Y, P.Z);
		}
		UE_LOG(LogExoworld, Display, TEXT("[EW] route %s: %d tussenpunten%s"), bOk ? TEXT("gevonden") : TEXT("geen"), Pts.Num(), *S);
	}));
