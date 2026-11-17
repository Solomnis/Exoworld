#include "ExoworldCore.h"

#include "EWRenderProfileSettings.h"
#include "EWStreamingAudit.h"
#include "Misc/CoreDelegates.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "Modules/ModuleManager.h"
#include "Engine/World.h"

DEFINE_LOG_CATEGORY(LogExoworld);

void FExoworldCoreModule::StartupModule()
{
	EWStreamingAudit::Startup();

	// Profielen pas na de engine-init toepassen: dan bestaan alle render-cvars.
	PostEngineInitHandle = FCoreDelegates::GetOnPostEngineInit().AddLambda([]()
	{
		FString FromCommandLine;
		if (FParse::Value(FCommandLine::Get(), TEXT("EWRenderProfile="), FromCommandLine))
		{
			UEWRenderProfileSettings::ApplyProfile(FName(*FromCommandLine));
		}
		else if (!GIsEditor)
		{
			UEWRenderProfileSettings::ApplyProfile(GetDefault<UEWRenderProfileSettings>()->DefaultProfile);
		}
	});

	// Play in de editor: ook het standaardprofiel, zodat PIE eruitziet als het spel. De editor-scalability zette
	// grass.DensityScale op 0 (geen gras bij Play, wel in -game; gebruiker 2026-11-04).
	PostWorldInitHandle = FWorldDelegates::OnPostWorldInitialization.AddLambda([](UWorld* World, const UWorld::InitializationValues)
	{
		if (GIsEditor && World && World->WorldType == EWorldType::PIE)
		{
			UEWRenderProfileSettings::ApplyProfile(GetDefault<UEWRenderProfileSettings>()->DefaultProfile);
		}
	});
}

void FExoworldCoreModule::ShutdownModule()
{
	EWStreamingAudit::Shutdown();
	FCoreDelegates::GetOnPostEngineInit().Remove(PostEngineInitHandle);
	FWorldDelegates::OnPostWorldInitialization.Remove(PostWorldInitHandle);
}

IMPLEMENT_MODULE(FExoworldCoreModule, ExoworldCore);
