#pragma once

#include "CoreMinimal.h"
#include "Engine/DeveloperSettings.h"
#include "EWRenderProfileSettings.generated.h"

/** Eén renderingprofiel: een naam en een lijst console-variabelen ("naam waarde"). */
USTRUCT()
struct FEWRenderProfile
{
	GENERATED_BODY()

	UPROPERTY(Config, EditAnywhere, Category = "Profile")
	FName Name;

	UPROPERTY(Config, EditAnywhere, Category = "Profile")
	FString Description;

	/** Regels in console-vorm, bijv. "sg.ShadowQuality 2" of "r.ScreenPercentage 67". */
	UPROPERTY(Config, EditAnywhere, Category = "Profile")
	TArray<FString> CVars;
};

/**
 * Renderingprofielen (Ultra / Hoog / Doel-PC), data in Config/DefaultGame.ini.
 * Wisselen in de console: ew.RenderProfile <Naam>; zonder naam toont het de lijst.
 * Opstarten met een profiel: -EWRenderProfile=<Naam>. De game-build (niet de editor) start
 * standaard met DefaultProfile.
 */
UCLASS(Config = Game, DefaultConfig, meta = (DisplayName = "Exoworld Render Profiles"))
class EXOWORLDCORE_API UEWRenderProfileSettings : public UDeveloperSettings
{
	GENERATED_BODY()

public:
	UPROPERTY(Config, EditAnywhere, Category = "Profiles")
	FName DefaultProfile;

	UPROPERTY(Config, EditAnywhere, Category = "Profiles")
	TArray<FEWRenderProfile> Profiles;

	const FEWRenderProfile* FindProfile(FName ProfileName) const;

	/** Zet alle console-variabelen van het profiel. Geeft false als het profiel niet bestaat. */
	static bool ApplyProfile(FName ProfileName);
};
