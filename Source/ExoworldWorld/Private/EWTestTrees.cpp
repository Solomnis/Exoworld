// ew.TestTrees [aantal=30] [min_m=20] [max_m=150] [zaadje=1535] [hoek=50] [isk|skel|sm]
// Zet tijdelijk een bosje PVE-bomen (eik, beuk, berk, hazelaar, meidoorn) voor de camera op de grond, om wind en
// prestaties te meten zonder de kaart te veranderen. "ew.TestTrees 0" haalt ze weer weg. Alleen voor tests.
// isk (standaard): een actor met per boomsoort een UInstancedSkinnedMeshComponent + DynamicWind-transformprovider
//   (zo bewegen ze in de wind; een gewone SkeletalMeshActor beweegt NIET, zie SESSION_LOG sessie 12).
// skel: een ASkeletalMeshActor per boom (geen wind; ter vergelijking).
// sm: statische varianten SM_<Soort>_<X> in een UInstancedStaticMeshComponent per soort (geen wind, goedkoopst).

#include "Animation/SkeletalMeshActor.h"
#include "Animation/TransformProviderData.h"
#include "Components/InstancedSkinnedMeshComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/Engine.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "Math/RandomStream.h"

namespace EWTestTrees
{
	static const TCHAR* Base = TEXT("/Game/Exoworld/Era1500/Vegetation/Trees/");
	// naam, gewicht (aantal loten): bomen vaker dan struiken
	static const TPair<const TCHAR*, int32> Kinds[] = {
		{TEXT("SK_Eik_A"), 3}, {TEXT("SK_Eik_B"), 3}, {TEXT("SK_Eik_C"), 3},
		{TEXT("SK_Beuk_A"), 2}, {TEXT("SK_Beuk_B"), 2},
		{TEXT("SK_Berk_A"), 2}, {TEXT("SK_Berk_B"), 2},
		{TEXT("SK_Hazelaar_A"), 2}, {TEXT("SK_Hazelaar_B"), 2},
		{TEXT("SK_Meidoorn_A"), 2}, {TEXT("SK_Meidoorn_B"), 2},
	};
	static const FName Tag(TEXT("EWTestTree"));
	static const TCHAR* WindProvider =
		TEXT("/ProceduralVegetationEditor/SampleAssets/Materials/GlobalFoliageActor/Wind_TransformProvider.Wind_TransformProvider");

	static void Run(const TArray<FString>& Args, UWorld* World)
	{
		if (!World)
		{
			return;
		}
		const int32 Count = Args.Num() > 0 ? FCString::Atoi(*Args[0]) : 30;
		const float MinD = (Args.Num() > 1 ? FCString::Atof(*Args[1]) : 20.f) * 100.f;
		const float MaxD = (Args.Num() > 2 ? FCString::Atof(*Args[2]) : 150.f) * 100.f;
		const int32 Seed = Args.Num() > 3 ? FCString::Atoi(*Args[3]) : 1535;
		const float HalfAngle = Args.Num() > 4 ? FCString::Atof(*Args[4]) : 50.f;
		const bool bSkel = Args.Num() > 5 && Args[5].Equals(TEXT("skel"), ESearchCase::IgnoreCase);
		const bool bStatic = Args.Num() > 5 && Args[5].Equals(TEXT("sm"), ESearchCase::IgnoreCase);

		// oude testbomen weg
		int32 Removed = 0;
		for (TActorIterator<AActor> It(World); It; ++It)
		{
			if (It->Tags.Contains(Tag))
			{
				It->Destroy();
				++Removed;
			}
		}
		if (Count <= 0)
		{
			UE_LOG(LogTemp, Display, TEXT("[EW] TestTrees: %d weggehaald"), Removed);
			return;
		}

		APlayerController* PC = World->GetFirstPlayerController();
		FVector ViewLoc = FVector::ZeroVector;
		FRotator ViewRot = FRotator::ZeroRotator;
		if (PC)
		{
			PC->GetPlayerViewPoint(ViewLoc, ViewRot);
		}

		TArray<USkeletalMesh*> Pool;
		for (const TPair<const TCHAR*, int32>& Kind : Kinds)
		{
			const FString Path = FString::Printf(TEXT("%s%s.%s"), Base, Kind.Key, Kind.Key);
			if (USkeletalMesh* Mesh = LoadObject<USkeletalMesh>(nullptr, *Path))
			{
				for (int32 i = 0; i < Kind.Value; ++i)
				{
					Pool.Add(Mesh);
				}
			}
			else
			{
				UE_LOG(LogTemp, Warning, TEXT("[EW] TestTrees: %s niet gevonden"), *Path);
			}
		}
		TMap<USkeletalMesh*, UStaticMesh*> StaticOf;   // SK_X -> SM_X
		if (bStatic)
		{
			for (USkeletalMesh* Mesh : Pool)
			{
				if (!StaticOf.Contains(Mesh))
				{
					const FString Name = TEXT("SM_") + Mesh->GetName().Mid(3);
					StaticOf.Add(Mesh, LoadObject<UStaticMesh>(nullptr, *FString::Printf(TEXT("%s%s.%s"), Base, *Name, *Name)));
				}
			}
		}
		if (Pool.Num() == 0)
		{
			return;
		}

		FRandomStream Rng(Seed);
		TMap<USkeletalMesh*, TArray<FTransform>> Groups;
		int32 Placed = 0;
		for (int32 i = 0; i < Count * 4 && Placed < Count; ++i)
		{
			const float Yaw = ViewRot.Yaw + Rng.FRandRange(-HalfAngle, HalfAngle);
			// gelijkmatig over de oppervlakte: afstand met wortel verdelen
			const float D = FMath::Sqrt(Rng.FRandRange(MinD * MinD, MaxD * MaxD));
			const FVector XY = ViewLoc + FRotator(0.f, Yaw, 0.f).Vector() * D;
			FHitResult Hit;
			FCollisionQueryParams Params(SCENE_QUERY_STAT(EWTestTrees), true);
			if (!World->LineTraceSingleByChannel(Hit, FVector(XY.X, XY.Y, ViewLoc.Z + 50000.f), FVector(XY.X, XY.Y, ViewLoc.Z - 50000.f),
				ECC_WorldStatic, Params))
			{
				continue;
			}
			const FTransform T(FRotator(0.f, Rng.FRandRange(0.f, 360.f), 0.f), Hit.ImpactPoint - FVector(0, 0, 10.f),
				FVector(Rng.FRandRange(0.85f, 1.15f)));
			USkeletalMesh* Mesh = Pool[Rng.RandRange(0, Pool.Num() - 1)];
			if (bSkel)
			{
				ASkeletalMeshActor* Actor = World->SpawnActor<ASkeletalMeshActor>(ASkeletalMeshActor::StaticClass(), T);
				if (!Actor)
				{
					continue;
				}
				Actor->Tags.Add(Tag);
				Actor->GetSkeletalMeshComponent()->SetSkeletalMeshAsset(Mesh);
			}
			else
			{
				Groups.FindOrAdd(Mesh).Add(T);
			}
			++Placed;
		}

		if (!bSkel && Groups.Num() > 0)
		{
			AActor* Holder = World->SpawnActor<AActor>(AActor::StaticClass(), FTransform::Identity);
			Holder->Tags.Add(Tag);
			USceneComponent* Root = NewObject<USceneComponent>(Holder, TEXT("Root"));
			Holder->SetRootComponent(Root);
			Root->RegisterComponent();
			UTransformProviderData* Wind = bStatic ? nullptr : LoadObject<UTransformProviderData>(nullptr, WindProvider);
			if (!Wind && !bStatic)
			{
				UE_LOG(LogTemp, Warning, TEXT("[EW] TestTrees: windprovider %s niet gevonden (bomen staan stil)"), WindProvider);
			}
			for (const TPair<USkeletalMesh*, TArray<FTransform>>& Group : Groups)
			{
				if (bStatic)
				{
					UStaticMesh* SM = StaticOf.FindRef(Group.Key);
					if (!SM)
					{
						UE_LOG(LogTemp, Warning, TEXT("[EW] TestTrees: geen statische variant voor %s"), *Group.Key->GetName());
						continue;
					}
					UInstancedStaticMeshComponent* ISM = NewObject<UInstancedStaticMeshComponent>(Holder);
					ISM->SetupAttachment(Root);
					ISM->SetStaticMesh(SM);
					ISM->RegisterComponent();
					ISM->AddInstances(Group.Value, false, /*bWorldSpace=*/true);
					continue;
				}
				UInstancedSkinnedMeshComponent* Comp = NewObject<UInstancedSkinnedMeshComponent>(Holder);
				Comp->SetupAttachment(Root);
				Comp->SetSkinnedAssetAndUpdate(Group.Key);
				if (Wind)
				{
					Comp->SetTransformProvider(Wind);
				}
				Comp->RegisterComponent();
				for (const FTransform& T : Group.Value)
				{
					Comp->AddInstance(T, 0, /*bWorldSpace=*/true);
				}
			}
		}
		UE_LOG(LogTemp, Display, TEXT("[EW] TestTrees: %d geplaatst (%s, %d soorten, %.0f-%.0f m, zaadje %d), %d oude weggehaald"),
			Placed, bSkel ? TEXT("skel") : (bStatic ? TEXT("sm") : TEXT("isk+wind")), Groups.Num(), MinD / 100.f, MaxD / 100.f, Seed, Removed);
	}

	static FAutoConsoleCommandWithWorldAndArgs Cmd(
		TEXT("ew.TestTrees"),
		TEXT("ew.TestTrees [aantal=30] [min_m=20] [max_m=150] [zaadje] [hoek=50] [isk|skel|sm]: tijdelijk bosje PVE-bomen voor de camera (0 = weghalen)"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateStatic(&Run));
}


