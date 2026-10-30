#pragma once

#include "CoreMinimal.h"
#include "Kismet/BlueprintFunctionLibrary.h"
#include "EWEditorBlueprintLibrary.generated.h"

class UBlueprint;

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
};
