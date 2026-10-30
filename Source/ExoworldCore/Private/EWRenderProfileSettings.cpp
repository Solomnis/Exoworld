#include "EWRenderProfileSettings.h"

#include "ExoworldCore.h"
#include "HAL/IConsoleManager.h"

const FEWRenderProfile* UEWRenderProfileSettings::FindProfile(FName ProfileName) const
{
	return Profiles.FindByPredicate([ProfileName](const FEWRenderProfile& Profile)
	{
		return Profile.Name == ProfileName;
	});
}

bool UEWRenderProfileSettings::ApplyProfile(FName ProfileName)
{
	const FEWRenderProfile* Profile = GetDefault<UEWRenderProfileSettings>()->FindProfile(ProfileName);
	if (!Profile)
	{
		UE_LOG(LogExoworld, Warning, TEXT("Renderingprofiel '%s' bestaat niet"), *ProfileName.ToString());
		return false;
	}

	int32 Applied = 0;
	for (const FString& Line : Profile->CVars)
	{
		FString CVarName, Value;
		if (!Line.TrimStartAndEnd().Split(TEXT(" "), &CVarName, &Value))
		{
			UE_LOG(LogExoworld, Warning, TEXT("Profiel %s: ongeldige regel '%s'"), *ProfileName.ToString(), *Line);
			continue;
		}
		IConsoleVariable* CVar = IConsoleManager::Get().FindConsoleVariable(*CVarName);
		if (!CVar)
		{
			UE_LOG(LogExoworld, Warning, TEXT("Profiel %s: onbekende cvar '%s'"), *ProfileName.ToString(), *CVarName);
			continue;
		}
		// SetByConsole: wint van de ini-waarden, zodat het profiel echt geldt
		CVar->Set(*Value.TrimStartAndEnd(), ECVF_SetByConsole);
		++Applied;
	}

	UE_LOG(LogExoworld, Log, TEXT("Renderingprofiel %s toegepast (%d cvars)"), *ProfileName.ToString(), Applied);
	return true;
}

static FAutoConsoleCommand GEWRenderProfileCommand(
	TEXT("ew.RenderProfile"),
	TEXT("Past een Exoworld-renderingprofiel toe. Zonder argument: lijst van profielen."),
	FConsoleCommandWithArgsDelegate::CreateLambda([](const TArray<FString>& Args)
	{
		const UEWRenderProfileSettings* Settings = GetDefault<UEWRenderProfileSettings>();
		if (Args.Num() == 0)
		{
			for (const FEWRenderProfile& Profile : Settings->Profiles)
			{
				UE_LOG(LogExoworld, Display, TEXT("  %s - %s"), *Profile.Name.ToString(), *Profile.Description);
			}
			return;
		}
		UEWRenderProfileSettings::ApplyProfile(FName(*Args[0]));
	}));
