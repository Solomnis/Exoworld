#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "EWAppearanceComponent.generated.h"

class UAnimInstance;
class USkeletalMeshComponent;

/** Een uiterlijk voor een personage: een MetaHuman-blueprint plus de AnimBP die zijn lichaam aan het spelskelet koppelt. */
USTRUCT(BlueprintType)
struct FEWAppearance
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Appearance")
	FName Name;

	/** Blueprint van het uiterlijk (bv. een geassembleerde MetaHuman, BP_<naam>). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Appearance")
	TSoftClassPtr<AActor> ActorClass;

	/** AnimBP op het lichaam: "Retarget Pose From Mesh" vanaf de (onzichtbare) mesh van het personage. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Appearance")
	TSoftClassPtr<UAnimInstance> BodyAnimClass;

	/** Naam van het lichaamscomponent in ActorClass (MetaHumans: Body). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Appearance")
	FName BodyComponentName = TEXT("Body");
};

/**
 * Wisselt het zichtbare uiterlijk van een personage zonder het spelskelet te veranderen.
 * De mesh van het personage (de mannequin met de gameplay-AnimBP) blijft de bron van alle animaties en sockets,
 * maar wordt onzichtbaar; het lichaam van het gekozen uiterlijk hangt eronder en volgt via retargeting.
 * Bruikbaar voor de speler en straks voor NPC's. Console: ew.Appearance [index|naam] (zonder argument: volgende).
 */
UCLASS(ClassGroup = Exoworld, meta = (BlueprintSpawnableComponent))
class EXOWORLDGAMEPLAY_API UEWAppearanceComponent : public UActorComponent
{
	GENERATED_BODY()

public:
	UEWAppearanceComponent();

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Appearance")
	TArray<FEWAppearance> Appearances;

	/** Uiterlijk bij BeginPlay; -1 = de mesh van het personage zelf (mannequin). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Appearance")
	int32 DefaultAppearance = -1;

	/** Zet het uiterlijk; -1 = mannequin. Geeft false als het uiterlijk niet geladen kon worden. */
	UFUNCTION(BlueprintCallable, Category = "Appearance")
	bool SetAppearance(int32 Index);

	UFUNCTION(BlueprintPure, Category = "Appearance")
	int32 GetCurrentAppearance() const { return Current; }

	UFUNCTION(BlueprintPure, Category = "Appearance")
	int32 FindAppearance(FName Name) const;

protected:
	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;

private:
	USkeletalMeshComponent* GetOwnerMesh() const;

	UPROPERTY(Transient)
	TObjectPtr<AActor> SpawnedActor;

	int32 Current = -1;
};
