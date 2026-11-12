#include "EWWaterSubsystem.h"

#include "EWWaterNavComponent.h"

#include "Components/StaticMeshComponent.h"
#include "Engine/Level.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "GameFramework/Actor.h"
#include "StaticMeshResources.h"
#include "HAL/IConsoleManager.h"

DEFINE_LOG_CATEGORY_STATIC(LogEWWater, Log, All);

const FName UEWWaterSubsystem::WaterTag(TEXT("EWWater"));

bool UEWWaterSubsystem::ShouldCreateSubsystem(UObject* Outer) const
{
	const UWorld* World = Cast<UWorld>(Outer);
	return World && (World->WorldType == EWorldType::Game || World->WorldType == EWorldType::PIE);
}

void UEWWaterSubsystem::Initialize(FSubsystemCollectionBase& Collection)
{
	Super::Initialize(Collection);
	// World Partition: elke cel is een level dat aan de wereld wordt toegevoegd of eruit gehaald
	LevelAddedHandle = FWorldDelegates::LevelAddedToWorld.AddUObject(this, &UEWWaterSubsystem::HandleLevelAdded);
	LevelRemovedHandle = FWorldDelegates::LevelRemovedFromWorld.AddUObject(this, &UEWWaterSubsystem::HandleLevelRemoved);
}

void UEWWaterSubsystem::Deinitialize()
{
	FWorldDelegates::LevelAddedToWorld.Remove(LevelAddedHandle);
	FWorldDelegates::LevelRemovedFromWorld.Remove(LevelRemovedHandle);
	Surfaces.Reset();
	Super::Deinitialize();
}

void UEWWaterSubsystem::OnWorldBeginPlay(UWorld& InWorld)
{
	Super::OnWorldBeginPlay(InWorld);
	// één keer alles wat al geladen is (persistent level + cellen die vóór BeginPlay geladen zijn)
	for (ULevel* Level : InWorld.GetLevels())
	{
		AddLevel(Level);
	}
	UE_LOG(LogEWWater, Display, TEXT("[EW] water: %d watervlakken bij de start"), Surfaces.Num());
}

void UEWWaterSubsystem::AddLevel(ULevel* Level)
{
	if (!Level)
	{
		return;
	}
	for (AActor* Actor : Level->Actors)
	{
		if (Actor && Actor->ActorHasTag(WaterTag))
		{
			AddActor(Actor);
		}
	}
}

void UEWWaterSubsystem::AddActor(AActor* Actor)
{
	// dubbel aanmelden voorkomen: cellen die vóór BeginPlay geladen zijn, komen ook in de volledige zoektocht
	if (Surfaces.ContainsByPredicate([Actor](const FEWWaterSurface& S) { return S.Actor.Get() == Actor; }))
	{
		return;
	}
	FEWWaterSurface& Surface = Surfaces.AddDefaulted_GetRef();
	Surface.Actor = Actor;
	Surface.Bounds = Actor->GetComponentsBoundingBox(true);   // true: ook zonder botsing (het water heeft er geen)
	Surface.Level = Actor->GetActorLocation().Z;
	if (!BuildMask(Surface))
	{
		UE_LOG(LogEWWater, Warning, TEXT("[EW] water: %s zonder meshdata, alleen de bounds als omtrek"), *Actor->GetName());
	}
	else
	{
		BuildNavBlocker(Surface);
	}
}

static TAutoConsoleVariable<int32> CVarEWWaterNav(
	TEXT("ew.WaterNav"), 1,
	TEXT("1 = watervlakken zijn onbegaanbaar voor de navmesh (NPC's lopen om het water heen of over de brug); 0 = uit. ")
	TEXT("Geldt voor watervlakken die daarna worden aangemeld (kaart opnieuw laden)."));

void UEWWaterSubsystem::BuildNavBlocker(const FEWWaterSurface& S)
{
	AActor* Actor = S.Actor.Get();
	if (!Actor || CVarEWWaterNav.GetValueOnGameThread() == 0 || S.MaskW <= 0 || S.MaskH <= 0)
	{
		return;
	}
	// Aflopend water (de beek, peil per punt): één doos per kolom zou ook de bruggetjes erboven afsluiten -> overslaan.
	if (S.Bounds.Max.Z - S.Bounds.Min.Z > 50.0)
	{
		UE_LOG(LogEWWater, Display, TEXT("[EW] water: %s loopt af (%.0f cm verval), geen navmesh-blokkade"), *Actor->GetName(),
			S.Bounds.Max.Z - S.Bounds.Min.Z);
		return;
	}
	if (Actor->FindComponentByClass<UEWWaterNavComponent>())
	{
		return;
	}
	// Grof rooster van Block x Block maskercellen (2 m): nat als minstens de helft van de cellen water is. Per rij de
	// natte reeksen; gelijke reeksen in opeenvolgende rijen worden één doos.
	constexpr int32 Block = 4;
	const int32 W = FMath::DivideAndRoundUp(S.MaskW, Block);
	const int32 H = FMath::DivideAndRoundUp(S.MaskH, Block);
	auto IsWet = [&S, Block](int32 BX, int32 BY)
	{
		int32 Wet = 0;
		int32 Total = 0;
		for (int32 Y = BY * Block; Y < FMath::Min((BY + 1) * Block, S.MaskH); ++Y)
		{
			for (int32 X = BX * Block; X < FMath::Min((BX + 1) * Block, S.MaskW); ++X)
			{
				++Total;
				Wet += S.Mask[Y * S.MaskW + X] ? 1 : 0;
			}
		}
		return Total > 0 && Wet * 2 >= Total;
	};
	struct FRun { int32 X0; int32 X1; int32 Y0; };
	const double Cell = MaskCell * Block;
	const double ZMin = S.Level - 800.0;
	const double ZMax = S.Level + 15.0;      // tot vlak boven het peil: brugdekken blijven begaanbaar
	TArray<FBox> Boxes;
	TArray<FRun> Open;
	auto Close = [&](const FRun& R, int32 YEnd)
	{
		Boxes.Emplace(FVector(S.Bounds.Min.X + R.X0 * Cell, S.Bounds.Min.Y + R.Y0 * Cell, ZMin),
			FVector(S.Bounds.Min.X + R.X1 * Cell, S.Bounds.Min.Y + YEnd * Cell, ZMax));
	};
	for (int32 Y = 0; Y <= H; ++Y)
	{
		TArray<FRun> Row;
		if (Y < H)
		{
			for (int32 X = 0; X < W; ++X)
			{
				if (!IsWet(X, Y))
				{
					continue;
				}
				const int32 Start = X;
				while (X < W && IsWet(X, Y))
				{
					++X;
				}
				Row.Add({ Start, X, Y });
			}
		}
		TArray<FRun> Next;
		for (const FRun& R : Open)
		{
			const bool bContinues = Row.ContainsByPredicate([&R](const FRun& N) { return N.X0 == R.X0 && N.X1 == R.X1; });
			if (bContinues)
			{
				Next.Add(R);
			}
			else
			{
				Close(R, Y);
			}
		}
		for (const FRun& N : Row)
		{
			if (!Next.ContainsByPredicate([&N](const FRun& R) { return N.X0 == R.X0 && N.X1 == R.X1; }))
			{
				Next.Add(N);
			}
		}
		Open = MoveTemp(Next);
	}
	if (Boxes.Num() == 0)
	{
		return;
	}
	UEWWaterNavComponent* Nav = NewObject<UEWWaterNavComponent>(Actor, TEXT("EWWaterNav"), RF_Transient);
	const int32 Num = Boxes.Num();
	Nav->SetBoxes(MoveTemp(Boxes));
	Nav->RegisterComponent();
	UE_LOG(LogEWWater, Display, TEXT("[EW] water: %s onbegaanbaar voor de navmesh (%d dozen)"), *Actor->GetName(), Num);
}

bool FEWWaterSurface::ContainsXY(const FVector& P) const
{
	if (!Bounds.IsInsideXY(P))
	{
		return false;
	}
	if (MaskW <= 0 || MaskH <= 0)
	{
		return true;
	}
	const int32 X = FMath::Clamp(FMath::FloorToInt32((P.X - Bounds.Min.X) / UEWWaterSubsystem::MaskCell), 0, MaskW - 1);
	const int32 Y = FMath::Clamp(FMath::FloorToInt32((P.Y - Bounds.Min.Y) / UEWWaterSubsystem::MaskCell), 0, MaskH - 1);
	return Mask[Y * MaskW + X];
}

bool UEWWaterSubsystem::BuildMask(FEWWaterSurface& S)
{
	const AActor* Actor = S.Actor.Get();
	if (!Actor || !S.Bounds.IsValid)
	{
		return false;
	}
	const int32 W = FMath::Max(1, FMath::CeilToInt32((S.Bounds.Max.X - S.Bounds.Min.X) / MaskCell));
	const int32 H = FMath::Max(1, FMath::CeilToInt32((S.Bounds.Max.Y - S.Bounds.Min.Y) / MaskCell));
	TBitArray<> Mask(false, W * H);
	int32 Triangles = 0;
	TInlineComponentArray<UStaticMeshComponent*> Components(Actor);
	for (const UStaticMeshComponent* Component : Components)
	{
		const UStaticMesh* Mesh = Component ? Component->GetStaticMesh() : nullptr;
		const FStaticMeshRenderData* RenderData = Mesh ? Mesh->GetRenderData() : nullptr;
		if (!RenderData || RenderData->LODResources.Num() == 0)
		{
			continue;
		}
		// LOD 0: in de editor/PIE staat de CPU-kopie er altijd; gecookt alleen met bAllowCPUAccess (setup_hattem_water.py)
		const FStaticMeshLODResources& LOD = RenderData->LODResources[0];
		const FPositionVertexBuffer& Positions = LOD.VertexBuffers.PositionVertexBuffer;
		const FIndexArrayView Indices = LOD.IndexBuffer.GetArrayView();
		if (Positions.GetNumVertices() == 0 || !Positions.GetVertexData() || Indices.Num() < 3)
		{
			continue;
		}
		const FTransform Transform = Component->GetComponentTransform();
		for (int32 I = 0; I + 2 < Indices.Num(); I += 3)
		{
			// driehoek in rastercoördinaten (cellen), dan elk celmidden in de driehoek aanzetten
			FVector2D V[3];
			for (int32 K = 0; K < 3; ++K)
			{
				const FVector P = Transform.TransformPosition(FVector(Positions.VertexPosition(Indices[I + K])));
				V[K] = FVector2D((P.X - S.Bounds.Min.X) / MaskCell, (P.Y - S.Bounds.Min.Y) / MaskCell);
			}
			const double Area = (V[1].X - V[0].X) * (V[2].Y - V[0].Y) - (V[1].Y - V[0].Y) * (V[2].X - V[0].X);
			if (FMath::Abs(Area) < UE_SMALL_NUMBER)
			{
				continue;
			}
			++Triangles;
			const double Sign = Area > 0.0 ? 1.0 : -1.0;
			const int32 X0 = FMath::Clamp(FMath::FloorToInt32(FMath::Min3(V[0].X, V[1].X, V[2].X)), 0, W - 1);
			const int32 X1 = FMath::Clamp(FMath::CeilToInt32(FMath::Max3(V[0].X, V[1].X, V[2].X)), 0, W - 1);
			const int32 Y0 = FMath::Clamp(FMath::FloorToInt32(FMath::Min3(V[0].Y, V[1].Y, V[2].Y)), 0, H - 1);
			const int32 Y1 = FMath::Clamp(FMath::CeilToInt32(FMath::Max3(V[0].Y, V[1].Y, V[2].Y)), 0, H - 1);
			for (int32 Y = Y0; Y <= Y1; ++Y)
			{
				for (int32 X = X0; X <= X1; ++X)
				{
					const FVector2D C(X + 0.5, Y + 0.5);
					bool bInside = true;
					for (int32 E = 0; E < 3 && bInside; ++E)
					{
						const FVector2D& A = V[E];
						const FVector2D& B = V[(E + 1) % 3];
						const double Edge = ((B.X - A.X) * (C.Y - A.Y) - (B.Y - A.Y) * (C.X - A.X)) * Sign;
						bInside = Edge >= 0.0;
					}
					if (bInside)
					{
						Mask[Y * W + X] = true;
					}
				}
			}
		}
	}
	if (Triangles == 0)
	{
		return false;
	}
	S.Mask = MoveTemp(Mask);
	S.MaskW = W;
	S.MaskH = H;
	UE_LOG(LogEWWater, Display, TEXT("[EW] water: %s masker %dx%d (%d driehoeken, %d wateren cellen)"), *Actor->GetName(), W, H,
		Triangles, S.Mask.CountSetBits());
	return true;
}

void UEWWaterSubsystem::HandleLevelAdded(ULevel* Level, UWorld* World)
{
	if (World != GetWorld())
	{
		return;
	}
	const int32 Before = Surfaces.Num();
	AddLevel(Level);
	if (Surfaces.Num() != Before)
	{
		UE_LOG(LogEWWater, Display, TEXT("[EW] water: %d watervlakken (cel geladen)"), Surfaces.Num());
	}
}

void UEWWaterSubsystem::HandleLevelRemoved(ULevel* Level, UWorld* World)
{
	if (World != GetWorld())
	{
		return;
	}
	// Level == nullptr: alle levels gaan eruit (kaart sluit)
	const int32 Removed = Surfaces.RemoveAll([Level](const FEWWaterSurface& S)
	{
		const AActor* Actor = S.Actor.Get();
		return !Actor || !Level || Actor->GetLevel() == Level;
	});
	if (Removed > 0)
	{
		UE_LOG(LogEWWater, Display, TEXT("[EW] water: %d watervlakken (cel uitgeladen)"), Surfaces.Num());
	}
}

float UEWWaterSubsystem::GetWaterDepth(const FVector& Feet, float GroundZ, float& OutLevel) const
{
	float Depth = 0.f;
	for (const FEWWaterSurface& S : Surfaces)
	{
		// Z ~0 = beek (hoogte per punt): niet waden
		if (S.Level <= GroundZ || S.Level < 1.f || !S.Bounds.IsValid || !S.Actor.IsValid())
		{
			continue;
		}
		if (S.Level - GroundZ > Depth && S.ContainsXY(Feet))
		{
			Depth = S.Level - GroundZ;
			OutLevel = S.Level;
		}
	}
	return Depth;
}

static FAutoConsoleCommandWithWorld GEWWaterInfoCommand(
	TEXT("ew.WaterInfo"),
	TEXT("ew.WaterInfo - logt hoeveel watervlakken (tag EWWater) het water-subsystem kent."),
	FConsoleCommandWithWorldDelegate::CreateLambda([](UWorld* World)
	{
		const UEWWaterSubsystem* Water = World ? World->GetSubsystem<UEWWaterSubsystem>() : nullptr;
		if (!Water)
		{
			UE_LOG(LogEWWater, Warning, TEXT("[EW] water: geen spelwereld"));
			return;
		}
		UE_LOG(LogEWWater, Display, TEXT("[EW] water: %d watervlakken"), Water->GetNumSurfaces());
	}));
