#pragma once

#include "CoreMinimal.h"
#include "UObject/Interface.h"
#include "EWSaveable.generated.h"

UINTERFACE(MinimalAPI, BlueprintType, meta = (CannotImplementInterfaceInBlueprint))
class UEWSaveable : public UInterface
{
	GENERATED_BODY()
};

/**
 * Actors in een level die hun toestand bewaren. De save-subsystem schrijft en leest automatisch
 * alle UPROPERTY's met de vlag SaveGame; daarna wordt OnStateLoaded aangeroepen om de rest
 * (bijv. de stand van een deur) daaruit af te leiden.
 */
class EXOWORLDGAMEPLAY_API IEWSaveable
{
	GENERATED_BODY()

public:
	virtual void OnStateLoaded() {}
};
