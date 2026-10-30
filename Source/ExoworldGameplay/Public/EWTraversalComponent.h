#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "EWTraversalComponent.generated.h"

class ACharacter;
class UAnimMontage;
class UPrimitiveComponent;

UENUM(BlueprintType)
enum class EEWTraversalType : uint8
{
	None,
	/** Rennend over een laag, dun obstakel, zonder handen. */
	Hurdle,
	/** Met de handen over een dun obstakel. */
	Vault,
	/** Op een obstakel van ~0,5-1,6 m klimmen. */
	Mantle,
	/** Op een richel tot ~2,6 m klimmen. */
	HighMantle
};

/** Montages voor één soort beweging, per tempo. */
USTRUCT(BlueprintType)
struct FEWTraversalMontageSet
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Traversal")
	TObjectPtr<UAnimMontage> Stand = nullptr;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Traversal")
	TObjectPtr<UAnimMontage> Walk = nullptr;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Traversal")
	TObjectPtr<UAnimMontage> Run = nullptr;
};

/** Uitkomst van de obstakelscan. */
USTRUCT(BlueprintType)
struct FEWTraversalCheck
{
	GENERATED_BODY()

	UPROPERTY(BlueprintReadOnly, Category = "Traversal")
	EEWTraversalType Type = EEWTraversalType::None;

	/** Bovenrand aan de voorkant (op het oppervlak, hoogte = bovenkant). */
	UPROPERTY(BlueprintReadOnly, Category = "Traversal")
	FVector FrontLedge = FVector::ZeroVector;

	/** Normaal van de voorkant (horizontaal, naar de speler toe). */
	UPROPERTY(BlueprintReadOnly, Category = "Traversal")
	FVector FrontNormal = FVector::ZeroVector;

	UPROPERTY(BlueprintReadOnly, Category = "Traversal")
	float Height = 0.f;

	UPROPERTY(BlueprintReadOnly, Category = "Traversal")
	bool bHasBackLedge = false;

	UPROPERTY(BlueprintReadOnly, Category = "Traversal")
	FVector BackLedge = FVector::ZeroVector;

	UPROPERTY(BlueprintReadOnly, Category = "Traversal")
	bool bHasBackFloor = false;

	UPROPERTY(BlueprintReadOnly, Category = "Traversal")
	FVector BackFloor = FVector::ZeroVector;

	/** Diepte van de bovenkant (voor- tot achterrand). */
	UPROPERTY(BlueprintReadOnly, Category = "Traversal")
	float Depth = 0.f;

	TWeakObjectPtr<UPrimitiveComponent> Obstacle;
};

/**
 * Parkour/traversal op willekeurige geometrie: scant het obstakel vóór de speler (traces), kiest hurdle,
 * vault, mantle of hoge mantle, zet de Motion Warping-doelen (FrontLedge, BackLedge, BackFloor) en speelt
 * de passende montage (animaties uit het Game Animation Sample). Tijdens de beweging vliegt de
 * CharacterMovement (root motion bepaalt de baan) en negeert de capsule het obstakel.
 */
UCLASS(ClassGroup = (Exoworld), meta = (BlueprintSpawnableComponent))
class EXOWORLDGAMEPLAY_API UEWTraversalComponent : public UActorComponent
{
	GENERATED_BODY()

public:
	UEWTraversalComponent();

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Traversal|Montages")
	FEWTraversalMontageSet Hurdle;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Traversal|Montages")
	FEWTraversalMontageSet Vault;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Traversal|Montages")
	FEWTraversalMontageSet Mantle;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Traversal|Montages")
	FEWTraversalMontageSet HighMantle;

	/** Lager dan dit stap je er gewoon op/over (de CharacterMovement doet het). */
	UPROPERTY(EditAnywhere, Category = "Traversal|Limits", meta = (Units = "cm"))
	float MinHeight = 50.f;

	/** Tot deze hoogte een gewone mantle/vault, daarboven een hoge mantle. */
	UPROPERTY(EditAnywhere, Category = "Traversal|Limits", meta = (Units = "cm"))
	float MaxMantleHeight = 160.f;

	UPROPERTY(EditAnywhere, Category = "Traversal|Limits", meta = (Units = "cm"))
	float MaxHighMantleHeight = 260.f;

	/** Hurdle alleen tot deze hoogte. */
	UPROPERTY(EditAnywhere, Category = "Traversal|Limits", meta = (Units = "cm"))
	float MaxHurdleHeight = 110.f;

	/** Dunner dan dit = je kunt er overheen (vault/hurdle); dikker = je klimt erop (mantle). */
	UPROPERTY(EditAnywhere, Category = "Traversal|Limits", meta = (Units = "cm"))
	float MaxVaultDepth = 60.f;

	/** Hoe ver vooruit gekeken wordt (plus een deel van de snelheid). */
	UPROPERTY(EditAnywhere, Category = "Traversal|Limits", meta = (Units = "cm"))
	float BaseReach = 75.f;

	/** Snelheid (cm/s) vanaf welke de "run"-montages en hurdles gebruikt worden. */
	UPROPERTY(EditAnywhere, Category = "Traversal|Limits", meta = (Units = "cm/s"))
	float RunSpeed = 350.f;

	/** Na zoveel seconden negeert de capsule het obstakel (eerder zou hij erin schieten). */
	UPROPERTY(EditAnywhere, Category = "Traversal|Limits", meta = (ClampMin = 0, Units = "s"))
	float IgnoreCollisionDelay = 0.2f;

	UPROPERTY(EditAnywhere, Category = "Traversal|Debug")
	bool bDrawDebug = false;

	/** Probeert een traversal; false = niets geschikts (dan gewoon springen). */
	UFUNCTION(BlueprintCallable, Category = "Traversal")
	bool TryTraversal();

	UFUNCTION(BlueprintCallable, Category = "Traversal")
	bool CheckTraversal(FEWTraversalCheck& OutCheck) const;

	UFUNCTION(BlueprintPure, Category = "Traversal")
	bool IsTraversing() const { return ActiveMontage != nullptr; }

private:
	UAnimMontage* PickMontage(EEWTraversalType Type, float Speed) const;

	/**
	 * Startmoment in de montage zodat de root motion tot het einde van het FrontLedge-warpvenster precies
	 * de huidige afstand tot de rand aflegt (anders loopt de aanloop het obstakel in).
	 */
	static float FindStartTime(const UAnimMontage* Montage, float DistanceToLedge);
	void OnMontageEnded(UAnimMontage* Montage, bool bInterrupted);
	ACharacter* GetCharacter() const;

	UPROPERTY(Transient)
	TObjectPtr<UAnimMontage> ActiveMontage;

	TWeakObjectPtr<UPrimitiveComponent> IgnoredObstacle;
	FTimerHandle IgnoreTimer;
};
