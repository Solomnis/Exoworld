#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Engine/StreamableManager.h"
#include "EWModularBuilding.generated.h"

class UInstancedStaticMeshComponent;
class UStaticMesh;

/** Eén bouwset-onderdeel (SM_Kit_*) met al zijn plekken op dit gebouw. */
USTRUCT(BlueprintType)
struct EXOWORLDWORLD_API FEWKitBatch
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Bouwset")
	TSoftObjectPtr<UStaticMesh> Mesh;

	/** Plekken relatief aan de actor (= het draaipunt van het huis-mesh); schaal = rek naar de echte maat (Y/Z). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Bouwset")
	TArray<FTransform> Transforms;
};

/**
 * Bouwset-onderdelen van één huis (kozijnen met glas-in-lood, luiken, deuren) als instanties: één mesh in het geheugen,
 * honderden keren getoond. Staat op dezelfde plek als het huis-actor (Huis_<id>); het huis-mesh zelf heeft dan geen
 * eigen kozijnen/deuren. Gevuld door Tools/Unreal/setup_hattem_kit.py uit Art/Terrain/Hattem_1535/huizen_kit.json
 * (Tools/Blender/generators/hattem_houses.py). Zie docs/DECISIONS.md (2026-11-18, huizen half-modulair).
 * Zelfde patroon als AEWScatterCell: de lijsten worden opgeslagen, de componenten bij het bouwen (editor) en bij
 * BeginPlay gemaakt. Geen botsing (het huis heeft zijn eigen UCX-vormen).
 */
UCLASS()
class EXOWORLDWORLD_API AEWModularBuilding : public AActor
{
	GENERATED_BODY()

public:
	AEWModularBuilding();

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Bouwset")
	TArray<FEWKitBatch> Batches;

	/** Componenten opnieuw maken uit de lijsten (ook vanuit Python aan te roepen). */
	UFUNCTION(BlueprintCallable, CallInEditor, Category = "Bouwset")
	void Rebuild();

	/** Aantal instanties (voor rapporten). */
	UFUNCTION(BlueprintCallable, Category = "Bouwset")
	int32 GetInstanceCount() const;

	virtual void OnConstruction(const FTransform& Transform) override;
	virtual void BeginPlay() override;

private:
	void ClearBuilt();
	/** In het spel: meshes asynchroon laden en daarna bouwen (zie de .cpp, order 002 2026-12-09). */
	void RequestBuild();
	void ApplyDoorCollision();

	TSharedPtr<FStreamableHandle> LoadHandle;

	UPROPERTY(Transient)
	TArray<TObjectPtr<UInstancedStaticMeshComponent>> Built;
};
