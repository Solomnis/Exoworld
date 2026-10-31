#pragma once

#include "CoreMinimal.h"
#include "Kismet/BlueprintFunctionLibrary.h"
#include "EWEditorBlueprintLibrary.generated.h"

class UBlueprint;
class UMaterialInterface;
class ALandscape;

/**
 * Editor-hulpfuncties voor scripts (Python: unreal.EWEditorBlueprintLibrary) die de engine zelf
 * niet aan Python of de MCP blootstelt.
 */
UCLASS()
class EXOWORLDEDITOR_API UEWEditorBlueprintLibrary : public UBlueprintFunctionLibrary
{
	GENERATED_BODY()

public:
	/** Laat een Blueprint een (Blueprint- of C++-)interface implementeren; maakt de functiegrafen aan. */
	UFUNCTION(BlueprintCallable, Category = "Exoworld|Editor")
	static bool AddInterfaceToBlueprint(UBlueprint* Blueprint, TSubclassOf<UInterface> InterfaceClass);

	/** True als de Blueprint de interface al implementeert. */
	UFUNCTION(BlueprintPure, Category = "Exoworld|Editor")
	static bool BlueprintImplementsInterface(const UBlueprint* Blueprint, TSubclassOf<UInterface> InterfaceClass);

	/**
	 * Maakt een landschap uit een 16-bit RAW-hoogtekaart (little endian, rij 0 = -Y). Componenten van
	 * 127 quads (1 sectie), dus (SizeX - 1) en (SizeY - 1) moeten veelvouden van 127 zijn.
	 * Location = hoek (0,0) van de hoogtekaart; Scale in cm per quad (X/Y) en de Z-schaal
	 * (hoogte = (waarde - 32768) / 128 * Scale.Z). In een World Partition-kaart wordt het landschap
	 * verdeeld in streaming-proxies van GridSize x GridSize componenten.
	 */
	UFUNCTION(BlueprintCallable, Category = "Exoworld|Editor|Landscape")
	static ALandscape* CreateLandscapeFromRaw(const FString& RawFile, int32 SizeX, int32 SizeY, FVector Location, FVector Scale,
		UMaterialInterface* Material, const FString& Label, int32 GridSize = 4);
};
