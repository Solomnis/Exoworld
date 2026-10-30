#pragma once

#include "CoreMinimal.h"
#include "AbilitySystemComponent.h"
#include "AttributeSet.h"
#include "EWAttributeSet.generated.h"

#define EW_ATTRIBUTE_ACCESSORS(ClassName, PropertyName) \
	GAMEPLAYATTRIBUTE_PROPERTY_GETTER(ClassName, PropertyName) \
	GAMEPLAYATTRIBUTE_VALUE_GETTER(PropertyName) \
	GAMEPLAYATTRIBUTE_VALUE_SETTER(PropertyName) \
	GAMEPLAYATTRIBUTE_VALUE_INITTER(PropertyName)

/**
 * Lichaamstoestand van een personage.
 * Gezondheid en uithoudingsvermogen lopen van 0 tot hun maximum.
 * Honger, kou en angst lopen van 0 (geen last) tot 100 (ernstig); de gevolgen komen in latere systemen.
 * Single-player: geen replicatie.
 */
UCLASS()
class EXOWORLDGAMEPLAY_API UEWAttributeSet : public UAttributeSet
{
	GENERATED_BODY()

public:
	UEWAttributeSet();

	static constexpr float NeedMax = 100.f;

	UPROPERTY(BlueprintReadOnly, Category = "Attributes|Health")
	FGameplayAttributeData Health;
	EW_ATTRIBUTE_ACCESSORS(UEWAttributeSet, Health)

	UPROPERTY(BlueprintReadOnly, Category = "Attributes|Health")
	FGameplayAttributeData MaxHealth;
	EW_ATTRIBUTE_ACCESSORS(UEWAttributeSet, MaxHealth)

	UPROPERTY(BlueprintReadOnly, Category = "Attributes|Stamina")
	FGameplayAttributeData Stamina;
	EW_ATTRIBUTE_ACCESSORS(UEWAttributeSet, Stamina)

	UPROPERTY(BlueprintReadOnly, Category = "Attributes|Stamina")
	FGameplayAttributeData MaxStamina;
	EW_ATTRIBUTE_ACCESSORS(UEWAttributeSet, MaxStamina)

	/** 0 = verzadigd, 100 = uitgehongerd. */
	UPROPERTY(BlueprintReadOnly, Category = "Attributes|Needs")
	FGameplayAttributeData Hunger;
	EW_ATTRIBUTE_ACCESSORS(UEWAttributeSet, Hunger)

	/** 0 = warm, 100 = onderkoeld. */
	UPROPERTY(BlueprintReadOnly, Category = "Attributes|Needs")
	FGameplayAttributeData Cold;
	EW_ATTRIBUTE_ACCESSORS(UEWAttributeSet, Cold)

	/** 0 = kalm, 100 = in paniek. */
	UPROPERTY(BlueprintReadOnly, Category = "Attributes|Needs")
	FGameplayAttributeData Fear;
	EW_ATTRIBUTE_ACCESSORS(UEWAttributeSet, Fear)

	virtual void PreAttributeChange(const FGameplayAttribute& Attribute, float& NewValue) override;
	virtual void PreAttributeBaseChange(const FGameplayAttribute& Attribute, float& NewValue) const override;

private:
	/** Houdt elke waarde binnen zijn bereik. */
	void ClampAttribute(const FGameplayAttribute& Attribute, float& NewValue) const;
};
