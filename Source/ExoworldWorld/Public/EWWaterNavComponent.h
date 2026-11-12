#pragma once

#include "CoreMinimal.h"
#include "NavRelevantComponent.h"
#include "EWWaterNavComponent.generated.h"

/**
 * Maakt een watervlak onbegaanbaar voor de navmesh (roadmap: "Geen navmesh in het water"; de boer waadde door de
 * slotgracht). Het watervlak zelf heeft geen botsing, dus de navmesh lag gewoon op de bodem. UEWWaterSubsystem hangt dit
 * onderdeel bij het aanmelden aan de water-actor en geeft het een lijst dozen (samengevoegde cellen van het watermasker);
 * elke doos wordt een NavArea_Null-modifier. De dozen reiken tot vlak boven het peil, zodat bruggen begaanbaar blijven.
 */
UCLASS()
class EXOWORLDWORLD_API UEWWaterNavComponent : public UNavRelevantComponent
{
	GENERATED_BODY()

public:
	UEWWaterNavComponent(const FObjectInitializer& ObjectInitializer);

	void SetBoxes(TArray<FBox>&& InBoxes);
	int32 GetNumBoxes() const { return Boxes.Num(); }

	virtual void GetNavigationData(FNavigationRelevantData& Data) const override;
	virtual void CalcAndCacheBounds() const override;

private:
	TArray<FBox> Boxes;
};
