#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Engine/StreamableManager.h"
#include "EWScatterCell.generated.h"

class UTransformProviderData;
class UPrimitiveComponent;

/** Een soort begroeiing in een cel: een mesh met al zijn plekken. */
USTRUCT(BlueprintType)
struct EXOWORLDWORLD_API FEWScatterBatch
{
	GENERATED_BODY()

	/** SkeletalMesh (PVE-boom met wind) of StaticMesh (verre boom, struik, kei, brandnetel ...). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Scatter")
	TSoftObjectPtr<UObject> Mesh;

	/** Plekken relatief aan de cel-actor. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Scatter")
	TArray<FTransform> Transforms;

	/** Alleen voor SkeletalMesh: wind via de DynamicWind-transformprovider. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Scatter")
	bool bWind = true;

	/** Botsing (stammen, keien). Struiken en kruiden hebben geen botsing. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Scatter")
	bool bCollision = false;

	/**
	 * Stamstraal in cm bij schaal 1 (> 0 = onzichtbare cilinder als botsing om de stam, voor meshes zonder eigen
	 * collision zoals de PVE-bomen). Schaalt mee met de instantie (X).
	 */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Scatter")
	float TrunkRadius = 0.f;

	/** Hoogte van die stamcilinder in cm (niet geschaald; hoog genoeg om niet overheen te klimmen). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Scatter")
	float TrunkHeight = 400.f;
};

/**
 * Een vak van de kaart (bijv. 128 x 128 m) met verspreide begroeiing als instanties.
 * Wordt gevuld door Tools/Unreal/setup_hattem_scatter.py uit Art/Terrain/Hattem_1535/scatter.json.
 * Per batch een InstancedSkinnedMeshComponent (wind, dichtbij paden/erven) of InstancedStaticMeshComponent.
 * De componenten worden bij het bouwen (editor) en bij BeginPlay gemaakt en niet opgeslagen; alleen de lijsten wel.
 */
UCLASS()
class EXOWORLDWORLD_API AEWScatterCell : public AActor
{
	GENERATED_BODY()

public:
	AEWScatterCell();

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Scatter")
	TArray<FEWScatterBatch> Batches;

	/** DynamicWind-transformprovider (UDynamicWindData). Leeg = standaard uit DefaultGame.ini / het PVE-voorbeeld. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Scatter")
	TSoftObjectPtr<UTransformProviderData> WindProvider;

	/** Componenten opnieuw maken uit de lijsten (ook vanuit Python aan te roepen). */
	UFUNCTION(BlueprintCallable, CallInEditor, Category = "Scatter")
	void Rebuild();

	/** Componenten weghalen (windkoppeling eerst los). */
	void ClearBuilt();

	/** Aantal instanties in deze cel (voor rapporten). */
	UFUNCTION(BlueprintCallable, Category = "Scatter")
	int32 GetInstanceCount() const;

	virtual void OnConstruction(const FTransform& Transform) override;
	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type Reason) override;

private:
	/** In het spel: meshes en windprovider asynchroon laden en daarna bouwen (zie de .cpp, order 002 2026-12-09). */
	void RequestBuild();

	TSharedPtr<FStreamableHandle> LoadHandle;

	UPROPERTY(Transient)
	TArray<TObjectPtr<UPrimitiveComponent>> Built;
};
