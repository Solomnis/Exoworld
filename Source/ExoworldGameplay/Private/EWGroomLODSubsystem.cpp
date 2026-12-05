#include "EWGroomLODSubsystem.h"

#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "Camera/PlayerCameraManager.h"
#include "GroomComponent.h"
#include "GroomAsset.h"
#include "UObject/UObjectIterator.h"
#include "HAL/IConsoleManager.h"

static float GEWGroomSimDist = 300.f;   // v18: manen alleen < 3 m (was 4 m), marge 1% low
static FAutoConsoleVariableRef CVarEWGroomSimDist(TEXT("ew.GroomLOD.Sim"), GEWGroomSimDist,
	TEXT("Afstand (cm) tot waar groom-haar gesimuleerd wordt (LOD0); daarna LOD1."));
static float GEWGroomSimTailDist = 800.f;
static FAutoConsoleVariableRef CVarEWGroomSimTailDist(TEXT("ew.GroomLOD.SimTail"), GEWGroomSimTailDist,
	TEXT("Afstand (cm) tot waar staarten (groom met 'Staart' in de naam) gesimuleerd worden; manen volgen ew.GroomLOD.Sim."));
static float GEWGroomFarDist = 1100.f;
static FAutoConsoleVariableRef CVarEWGroomFarDist(TEXT("ew.GroomLOD.Far"), GEWGroomFarDist,
	TEXT("Afstand (cm) vanaf waar groom-haar LOD2 gebruikt (minder haren)."));
static int32 GEWGroomLODEnable = 1;
static FAutoConsoleVariableRef CVarEWGroomLODEnable(TEXT("ew.GroomLOD.Enable"), GEWGroomLODEnable,
	TEXT("1 = groom-LOD op afstand (UEWGroomLODSubsystem), 0 = de ingebouwde keuze op schermgrootte."));

bool UEWGroomLODSubsystem::DoesSupportWorldType(const EWorldType::Type WorldType) const
{
	return WorldType == EWorldType::Game || WorldType == EWorldType::PIE;
}

TStatId UEWGroomLODSubsystem::GetStatId() const
{
	RETURN_QUICK_DECLARE_CYCLE_STAT(UEWGroomLODSubsystem, STATGROUP_Tickables);
}

void UEWGroomLODSubsystem::Tick(float DeltaTime)
{
	Accum += DeltaTime;
	if (Accum < 0.25f)
	{
		return;
	}
	Accum = 0.f;
	UWorld* World = GetWorld();
	if (!World)
	{
		return;
	}
	if (!GEWGroomLODEnable)
	{
		for (auto& It : Current)
		{
			if (UGroomComponent* G = It.Key.Get())
			{
				G->SetForcedLOD(-1);
			}
		}
		Current.Reset();
		return;
	}
	const APlayerController* PC = World->GetFirstPlayerController();
	if (!PC || !PC->PlayerCameraManager)
	{
		return;
	}
	const FVector Cam = PC->PlayerCameraManager->GetCameraLocation();
	const float Margin = 50.f;    // marge tegen heen-en-weer wisselen op de grens
	for (TObjectIterator<UGroomComponent> It; It; ++It)
	{
		UGroomComponent* G = *It;
		if (!G || G->GetWorld() != World || !G->IsRegistered() || !G->GroomAsset || G->GroomAsset->GetLODCount() < 2)
		{
			continue;
		}
		const float D = FVector::Dist(Cam, G->Bounds.Origin);
		const int32* Prev = Current.Find(G);
		const int32 Old = Prev ? *Prev : -1;
		// v17: staarten verder simuleren (oordeel v16: "middelste staart stijf als vlag" op 4-11 m)
		const bool bTail = G->GroomAsset->GetName().Contains(TEXT("Staart"));
		const float SimLimit = (bTail ? GEWGroomSimTailDist : GEWGroomSimDist) + (Old == 0 ? Margin : -Margin);
		const float FarLimit = GEWGroomFarDist + (Old == 2 ? -Margin : Margin);
		int32 Want = D < SimLimit ? 0 : (D < FarLimit ? 1 : 2);
		Want = FMath::Min(Want, G->GroomAsset->GetLODCount() - 1);
		if (Want != Old)
		{
			G->SetForcedLOD(Want);
			Current.Add(G, Want);
		}
	}
}
