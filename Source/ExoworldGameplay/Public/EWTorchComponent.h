#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "EWTorchComponent.generated.h"

class UStaticMesh;
class UStaticMeshComponent;
class UEWFlickerLightComponent;

/**
 * Fakkel in de hand (roadmap fase 2 "Fakkel in de hand", besluit gebruiker 2026-11-25: de nacht blijft donker, een fakkel
 * is een must). Op elk AEWCharacter (speler nu, NPC's later 's nachts buiten).
 *
 * - Aan: SM_Prop_Fakkel_Hand (props_1535.py, greep in de oorsprong, steel langs +Z) volgt elk beeld de handpalm (tussen
 *   HandBone en FingerBone) en blijft rechtop, iets naar voren gekanteld (zo houdt een mens een fakkel; de handrotatie van
 *   de loopanimatie zou hem laten zwaaien en de vlam scheef zetten).
 * - De arm: hand-IK van UEWAnimInstance (SetHandIK, linkerhand) naar een punt voor de borst, iets opzij en omhoog.
 * - Licht: UEWFlickerLightComponent op de vlam (~2100 K zoals de vuurlichten in setup_hattem_lights.py), schaduw aan.
 * Toets: TorchAction op AEWCharacter (T / D-pad links, setup_torch_input.py). Console: ew.Torch.
 */
UCLASS(ClassGroup = Exoworld, meta = (BlueprintSpawnableComponent))
class EXOWORLDGAMEPLAY_API UEWTorchComponent : public UActorComponent
{
	GENERATED_BODY()

public:
	UEWTorchComponent();

	UFUNCTION(BlueprintCallable, Category = "Fakkel")
	void SetLit(bool bOn);

	UFUNCTION(BlueprintCallable, Category = "Fakkel")
	void Toggle() { SetLit(!IsLit()); }

	UFUNCTION(BlueprintPure, Category = "Fakkel")
	bool IsLit() const { return bLit; }

	UPROPERTY(EditAnywhere, Category = "Fakkel")
	TSoftObjectPtr<UStaticMesh> TorchMesh;

	UPROPERTY(EditAnywhere, Category = "Fakkel")
	FName HandBone = TEXT("hand_l");

	/** Bot aan het begin van de middelvinger: de greep ligt tussen HandBone en dit bot (GripAlpha). */
	UPROPERTY(EditAnywhere, Category = "Fakkel")
	FName FingerBone = TEXT("middle_01_l");

	UPROPERTY(EditAnywhere, Category = "Fakkel", meta = (ClampMin = 0, ClampMax = 1))
	float GripAlpha = 0.5f;

	/** Zo ver vóór de handpalm loopt de as van de steel (cm): straal van de steel + dikte van de vingers. */
	UPROPERTY(EditAnywhere, Category = "Fakkel")
	float PalmOffset = 2.5f;

	/** Kanteling naar voren (graden): de vlam iets voor het gezicht, niet erboven. */
	UPROPERTY(EditAnywhere, Category = "Fakkel")
	float ForwardTilt = 12.f;

	/** Waar de linkerhand heen gaat t.o.v. het capsulemidden: X vooruit, Y rechts (negatief = links), Z omhoog (cm). */
	UPROPERTY(EditAnywhere, Category = "Fakkel")
	// 2026-11-28 (roadmap "arm te gestrekt naar voren, aanbieden"): opzij naast het lichaam, elleboog omlaag, vlam naast het
	// hoofd i.p.v. ervoor; was (38, -26, 15) = onderarm recht vooruit, vlam voor het gezicht
	FVector HandTarget = FVector(20.f, -36.f, 8.f);

	/** Hoogte van het licht boven de greep (cm, langs de steel): midden in de vlam. */
	UPROPERTY(EditAnywhere, Category = "Fakkel")
	float FlameHeight = 44.f;

	UPROPERTY(EditAnywhere, Category = "Fakkel|Licht")
	float LightIntensity = 30.f;

	UPROPERTY(EditAnywhere, Category = "Fakkel|Licht")
	float LightRadius = 1200.f;

	UPROPERTY(EditAnywhere, Category = "Fakkel|Licht")
	bool bLightShadows = true;

	virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;
	virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;

private:
	void UpdatePose();

	/** Eén keer gemaakt en daarna aan/uit (opnieuw maken met dezelfde naam gaf een hapering van ~13 ms). */
	bool bLit = false;
	void EnsureComponents();

	UPROPERTY(Transient)
	TObjectPtr<UStaticMeshComponent> Mesh;

	UPROPERTY(Transient)
	TObjectPtr<UEWFlickerLightComponent> Light;
};
