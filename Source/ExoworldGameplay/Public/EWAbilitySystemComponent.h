#pragma once

#include "CoreMinimal.h"
#include "AbilitySystemComponent.h"
#include "EWAbilitySystemComponent.generated.h"

/**
 * Ability System Component van Exoworld. Nu nog een lege basis; eigen gedrag (bijv. vaardigheden
 * per tijdperk, invoer-binding van abilities) komt hier zodra het gevecht en de magie gebouwd worden.
 */
UCLASS(ClassGroup = (Exoworld), meta = (BlueprintSpawnableComponent))
class EXOWORLDGAMEPLAY_API UEWAbilitySystemComponent : public UAbilitySystemComponent
{
	GENERATED_BODY()
};
