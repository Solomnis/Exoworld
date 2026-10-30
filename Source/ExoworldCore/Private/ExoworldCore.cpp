#include "ExoworldCore.h"

#include "EWRenderProfileSettings.h"
#include "Misc/CoreDelegates.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "Modules/ModuleManager.h"

DEFINE_LOG_CATEGORY(LogExoworld);

void FExoworldCoreModule::StartupModule()
{
	// Profielen pas na de engine-init toepassen: dan bestaan alle render-cvars.
	PostEngineInitHandle = FCoreDelegates::OnPostEngineInit.AddLambda([]()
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
}

void FExoworldCoreModule::ShutdownModule()
{
	FCoreDelegates::OnPostEngineInit.Remove(PostEngineInitHandle);
}

IMPLEMENT_MODULE(FExoworldCoreModule, ExoworldCore);
