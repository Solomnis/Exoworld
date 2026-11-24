#pragma once

#include "CoreMinimal.h"
#include "Kismet/BlueprintFunctionLibrary.h"
#include "MetaHumanBodyType.h"
#include "EWEditorBlueprintLibrary.generated.h"

class UBlueprint;
class UMaterial;
class UMaterialExpression;
class UMaterialInterface;
class ALandscape;
class UMetaHumanCharacter;

/**
 * Editor-hulpfuncties voor scripts (Python: unreal.EWEditorBlueprintLibrary) die de engine zelf
 * niet aan Python of de MCP blootstelt.
 */
class UAnimBlueprint;
class USkeleton;
class UIKRetargeter;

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
	/**
	 * Zet een vast MetaHuman-lichaamstype (zoals in de Creator onder Body > Fixed) op een MetaHuman Character-asset en
	 * slaat de lichaamsstaat op. De subsystemfunctie is geen UFUNCTION, daarom via C++. Geeft false bij een fout.
	 */
	UFUNCTION(BlueprintCallable, Category = "Exoworld|Editor|MetaHuman")
	static bool SetMetaHumanFixedBodyType(UMetaHumanCharacter* Character, EMetaHumanBodyType BodyType);

	UFUNCTION(BlueprintCallable, Category = "Exoworld|Editor|Landscape")
	static ALandscape* CreateLandscapeFromRaw(const FString& RawFile, int32 SizeX, int32 SizeY, FVector Location, FVector Scale,
		UMaterialInterface* Material, const FString& Label, int32 GridSize = 4);

	/**
	 * Vervangt de hoogtes van een BESTAAND landschap door een 16-bit RAW-hoogtekaart (zelfde formaat als
	 * CreateLandscapeFromRaw: little endian, rij 0 = -Y, SizeX x SizeY hoekpunten = de hele landschapsomvang).
	 * Alle actors (huizen, begroeiing, water) blijven staan; alleen de hoogtes veranderen.
	 *
	 * - Schrijft in edit layer EditLayerIndex (0 = de basislaag waarin CreateLandscapeFromRaw importeerde) en
	 *   laat daarna de edit layers samenvoegen (eindhoogtekaart, normalen, collision) en wacht daarop.
	 * - World Partition: ALLE streaming-proxies moeten geladen zijn (Python: WorldPartitionBlueprintLibrary.load_actors);
	 *   anders weigert de functie (niet-geladen delen zouden de oude hoogtes houden en naden geven).
	 * - Markeert de gewijzigde proxy-pakketten als 'dirty'; opslaan doet de aanroeper (save_dirty_packages).
	 * - bBuildAll: daarna ook grass maps, fysieke materialen en (indien aan) Nanite opnieuw bouwen (Build > Build Landscape).
	 *
	 * @return aantal gewijzigde hoekpunten (0 = niets anders), of -1 bij een fout (zie de log, categorie LogExoworld).
	 */
	UFUNCTION(BlueprintCallable, Category = "Exoworld|Editor|Landscape")
	static int32 ReplaceLandscapeHeightsFromRaw(ALandscape* Landscape, const FString& RawFile, int32 SizeX, int32 SizeY,
		int32 EditLayerIndex = 0, bool bBuildAll = true);

	/**
	 * Bouwt grass maps (en fysieke materialen/Nanite) van alle landschappen in de editorwereld opnieuw en markeert de
	 * proxies dirty (2026-11-16: na een nieuw bodemmasker bleef in het spel het oude gebakken gras staan, bv. riet door
	 * de oprit bij de Dijkpoort). Roep daarna save_dirty_packages aan. @return aantal landschapsproxies, -1 bij een fout.
	 */
	UFUNCTION(BlueprintCallable, Category = "Exoworld|Editor|Landscape")
	static int32 RebuildLandscapeGrassMaps();

	/**
	 * Zet Nanite aan/uit op alle landschappen in de editorwereld (ook de World Partition-proxies, die erven het) en bouwt
	 * de Nanite-meshes opnieuw. Nodig voor displacement (tessellation) in het landschapsmateriaal: alleen een Nanite-landschap
	 * tessellateert (2026-11-24, 3D-grond; Tools/Unreal/setup_landscape_material.py). Roep daarna save_dirty_packages aan.
	 * @return aantal landschapsproxies, -1 bij een fout.
	 */
	UFUNCTION(BlueprintCallable, Category = "Exoworld|Editor|Landscape")
	static int32 SetLandscapeNanite(bool bEnable);

	/**
	 * Maakt een AnimBlueprint (skelet Skeleton) met alleen een "Retarget Pose From Mesh"-node (bron = de skeletal mesh
	 * waaraan dit component hangt) naar de uitvoer. Zo volgt bv. een MetaHuman-lichaam de verborgen speler-mannequin,
	 * met de eigen lichaamsverhoudingen. Bestaat het asset al, dan wordt het vervangen. Compileert en geeft het asset terug.
	 */
	UFUNCTION(BlueprintCallable, Category = "Exoworld|Editor|Animation")
	static UAnimBlueprint* CreateRetargetAnimBlueprint(const FString& PackagePath, const FString& AssetName, USkeleton* Skeleton,
		UIKRetargeter* Retargeter);

	/**
	 * Sluit een expressie aan op de Displacement-ingang van een materiaal (Nanite-tessellation). MP_Displacement is in
	 * Python verborgen (UMETA(Hidden)), dus MaterialEditingLibrary.connect_material_property kan dit niet
	 * (2026-11-18, 3D-baksteen in M_EW_Surface; Tools/Unreal/setup_building_materials.py).
	 */
	UFUNCTION(BlueprintCallable, Category = "Exoworld|Editor|Material")
	static bool ConnectMaterialDisplacement(UMaterial* Material, UMaterialExpression* Expression, int32 OutputIndex = 0);
};
