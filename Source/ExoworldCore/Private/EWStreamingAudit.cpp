#include "EWStreamingAudit.h"

#include "Components/StaticMeshComponent.h"
#include "ContentStreaming.h"
#include "Containers/Ticker.h"
#include "Engine/Level.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "ExoworldCore.h"
#include "GameFramework/Actor.h"
#include "HAL/IConsoleManager.h"
#include "HAL/PlatformTime.h"
#include "Streaming/RenderAssetOwnerStreamingState.h"

/**
 * Texture streaming herstellen na het laden van een level (roadmap 3b, 2026-11-17).
 *
 * Engine-fout (UE 5.8): als een level (World Partition-cel) laadt, noteert de streaming-manager één keer per texture
 * dat dit level hem gebruikt (FRenderAssetStreamingManager, LevelIndexUsage in StreamingManagerTexture.cpp). Een
 * texture die op dat moment nog niet bij de streamer bekend is (in een editor-build laden textures asynchroon), wordt
 * overgeslagen en daarna nooit meer voor dat level meegeteld. Alle statische meshes in dat level vragen voor die
 * texture dan niets: hij blijft op de laagste mip als niets dynamisch in de buurt hem gebruikt. Zo bleef de bakstenen
 * put op de Markt een roze vlek (64x64), en misten huizen en muren in een meting de helft van hun textures.
 * (Bewijs: `ew.StreamDebug SM_Markt_Waterput refresh` maakte de put meteen scherp.)
 *
 * Oplossing: 6 s nadat een level zichtbaar is geworden, melden we zijn statische meshcomponenten opnieuw aan
 * (NotifyPrimitiveUpdated); ze gaan dan als dynamisch door de streaming-manager, die hun textures per component bijhoudt.
 * Werkt in stukjes van hoogstens ~1 ms per beeld. Uit met `ew.StreamAudit 0`.
 * (Een gerichtere controle via GetAssetComponents kan niet veilig: die faalt op een check() voor textures die net
 * aangemeld zijn en nog in de wachtrij van de streamer staan.)
 */
static TAutoConsoleVariable<int32> CVarEWStreamAudit(
	TEXT("ew.StreamAudit"), 1,
	TEXT("1 = statische meshes van een net geladen level na 6 s opnieuw aanmelden bij texture streaming (engine-fout: anders kunnen textures op de laagste mip blijven)."));

namespace
{
	struct FAuditJob
	{
		TWeakObjectPtr<ULevel> Level;
		double DueTime = 0.0;
	};

	TArray<FAuditJob> GJobs;
	FAuditJob GCurrent;
	bool GHasCurrent = false;
	int32 GActorIndex = 0;
	int32 GChecked = 0;
	int32 GRefreshed = 0;
	FTSTicker::FDelegateHandle GTickerHandle;
	FDelegateHandle GLevelAddedHandle;
	FDelegateHandle GActorsInitHandle;

	void Queue(ULevel* Level)
	{
		if (!Level || CVarEWStreamAudit.GetValueOnGameThread() == 0)
		{
			return;
		}
		const UWorld* World = Level->GetWorld();
		if (!World || !World->IsGameWorld())
		{
			return;
		}
		const double Now = FPlatformTime::Seconds();
		GJobs.Add({ Level, Now + 6.0 });
	}

	void CheckComponent(UStaticMeshComponent* Comp)
	{
		if (!Comp->IsRegistered() || Comp->Mobility != EComponentMobility::Static || !Comp->GetStaticMesh())
		{
			return;
		}
		++GChecked;
		const FRenderAssetOwnerStreamingState& State = Comp->GetStreamingState();
		if (State.IsAttachedToStreamingManagerAsStatic() && !State.IsHandledByStreamingManagerAsDynamic())
		{
			IStreamingManager::Get().NotifyPrimitiveUpdated(Comp);
			++GRefreshed;
		}
	}

	bool Tick(float)
	{
		if (CVarEWStreamAudit.GetValueOnGameThread() == 0)
		{
			GJobs.Reset();
			GHasCurrent = false;
			return true;
		}
		const double Start = FPlatformTime::Seconds();
		if (!GHasCurrent)
		{
			const int32 Index = GJobs.IndexOfByPredicate([Start](const FAuditJob& Job) { return Job.DueTime <= Start; });
			if (Index == INDEX_NONE)
			{
				return true;
			}
			GCurrent = GJobs[Index];
			GJobs.RemoveAt(Index);
			GHasCurrent = true;
			GActorIndex = 0;
			GChecked = 0;
			GRefreshed = 0;
		}
		ULevel* Level = GCurrent.Level.Get();
		if (!Level || !Level->bIsVisible)
		{
			GHasCurrent = false;
			return true;
		}
		while (GActorIndex < Level->Actors.Num())
		{
			if (AActor* Actor = Level->Actors[GActorIndex++])
			{
				Actor->ForEachComponent<UStaticMeshComponent>(false, [](UStaticMeshComponent* Comp)
				{
					CheckComponent(Comp);
				});
			}
			if (FPlatformTime::Seconds() - Start > 0.001)
			{
				return true;     // volgende beeld verder
			}
		}
		if (GRefreshed > 0)
		{
			UE_LOG(LogExoworld, Log, TEXT("ew.StreamAudit: %s: %d van %d statische meshes opnieuw aangemeld bij texture streaming"),
				*GetNameSafe(Level->GetOuter()), GRefreshed, GChecked);
		}
		GHasCurrent = false;
		return true;
	}
}

namespace EWStreamingAudit
{
	void Startup()
	{
		GLevelAddedHandle = FWorldDelegates::LevelAddedToWorld.AddLambda([](ULevel* Level, UWorld*) { Queue(Level); });
		GActorsInitHandle = FWorldDelegates::OnWorldInitializedActors.AddLambda([](const FActorsInitializedParams& Params)
		{
			if (Params.World)
			{
				Queue(Params.World->PersistentLevel);
			}
		});
		GTickerHandle = FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateStatic(&Tick));
	}

	void Shutdown()
	{
		FWorldDelegates::LevelAddedToWorld.Remove(GLevelAddedHandle);
		FWorldDelegates::OnWorldInitializedActors.Remove(GActorsInitHandle);
		FTSTicker::RemoveTicker(GTickerHandle);
		GJobs.Reset();
		GHasCurrent = false;
	}
}
