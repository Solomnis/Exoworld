#pragma once

#include "CoreMinimal.h"
#include "Components/PointLightComponent.h"
#include "GameFramework/Actor.h"
#include "EWFlickerLightComponent.generated.h"

/**
 * Vuur- of kaarslicht: warme puntlamp die flikkert (ruis op de lichtsterkte en een klein beetje op de plek) en
 * alleen brandt als het donker wordt (zon onder FullOnSunElevation .. OffSunElevation graden, via UEWTimeWeatherSubsystem).
 * Fakkels bij de poorten, het smidsvuur, later kaarsen in vensters en het kampvuur. Geplaatst door
 * Tools/Unreal/setup_hattem_lights.py.
 */
UCLASS(ClassGroup = Exoworld, meta = (BlueprintSpawnableComponent))
class EXOWORLDWORLD_API UEWFlickerLightComponent : public UPointLightComponent
{
	GENERATED_BODY()

public:
	UEWFlickerLightComponent();

	/** Lichtsterkte (candela) zonder flikkering, als het helemaal donker is. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Flikkeren")
	float BaseIntensity = 60.f;

	/** Hoeveel de sterkte schommelt (0,25 = +-25%). Kaars ~0,1, fakkel ~0,3, smidsvuur ~0,2. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Flikkeren")
	float FlickerAmount = 0.3f;

	/** Snelheid van de flikkering (Hz-achtig). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Flikkeren")
	float FlickerSpeed = 7.f;

	/** Uitslag van de lichtbron in cm (vlam die beweegt -> schaduwen die bewegen). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Flikkeren")
	float JitterCm = 3.f;

	/** Alleen 's avonds/'s nachts branden. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Flikkeren")
	bool bOnlyWhenDark = true;

	/** Zonnestand (graden) waarboven het licht uit is, en waaronder het vol brandt. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Flikkeren")
	float OffSunElevation = 6.f;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Flikkeren")
	float FullOnSunElevation = -4.f;

	virtual void BeginPlay() override;
	virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;

private:
	FVector BaseLocation = FVector::ZeroVector;
	float Seed = 0.f;
	float Time = 0.f;
};

/** Losse vuurlichtbron in de wereld (fakkel, smidsvuur); geplaatst door setup_hattem_lights.py. */
UCLASS()
class EXOWORLDWORLD_API AEWFireLight : public AActor
{
	GENERATED_BODY()

public:
	AEWFireLight();

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Licht")
	TObjectPtr<UEWFlickerLightComponent> Light;
};
