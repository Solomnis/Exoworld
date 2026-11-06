#include "EWFlickerLightComponent.h"

#include "EWTimeWeatherSubsystem.h"
#include "Engine/World.h"

UEWFlickerLightComponent::UEWFlickerLightComponent()
{
	PrimaryComponentTick.bCanEverTick = true;
	PrimaryComponentTick.TickInterval = 1.f / 30.f;   // 30x per seconde is genoeg voor vuur
	SetMobility(EComponentMobility::Movable);
	SetLightColor(FLinearColor(1.f, 0.52f, 0.22f));   // ~1900 K, vuur
	bUseTemperature = false;
	IntensityUnits = ELightUnits::Candelas;
	Intensity = 60.f;
	AttenuationRadius = 900.f;
	SourceRadius = 8.f;
	SetCastShadows(false);
}

void UEWFlickerLightComponent::BeginPlay()
{
	Super::BeginPlay();
	BaseLocation = GetRelativeLocation();
	Seed = FMath::FRandRange(0.f, 1000.f);
}

void UEWFlickerLightComponent::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
	Super::TickComponent(DeltaTime, TickType, ThisTickFunction);
	Time += DeltaTime;

	float Dark = 1.f;
	if (bOnlyWhenDark)
	{
		const UEWTimeWeatherSubsystem* TW = GetWorld() ? GetWorld()->GetSubsystem<UEWTimeWeatherSubsystem>() : nullptr;
		if (TW)
		{
			Dark = FMath::GetMappedRangeValueClamped(FVector2D(OffSunElevation, FullOnSunElevation), FVector2D(0.f, 1.f), TW->GetSunElevation());
		}
	}
	if (Dark <= 0.001f)
	{
		if (IsVisible())
		{
			SetVisibility(false);
		}
		SetComponentTickInterval(5.f);   // overdag: alleen af en toe kijken of het al donker wordt
		return;
	}
	if (!IsVisible())
	{
		SetVisibility(true);
		SetComponentTickInterval(1.f / 30.f);
	}
	// twee lagen ruis: traag golven + snel knetteren
	const float T = Time * FlickerSpeed + Seed;
	const float Noise = 0.7f * FMath::PerlinNoise1D(T * 0.35f) + 0.3f * FMath::PerlinNoise1D(T * 1.7f + 17.f);
	SetIntensity(BaseIntensity * Dark * FMath::Max(0.f, 1.f + FlickerAmount * Noise * 2.f));
	// met schaduw niet bewegen: een verschuivende schaduwlamp moet elke frame opnieuw schaduw renderen
	if (JitterCm > 0.f && !CastShadows)
	{
		SetRelativeLocation(BaseLocation + JitterCm * FVector(FMath::PerlinNoise1D(T * 0.5f + 3.f), FMath::PerlinNoise1D(T * 0.5f + 9.f),
			0.5f * FMath::PerlinNoise1D(T * 0.5f + 27.f)));
	}
}

AEWFireLight::AEWFireLight()
{
	Light = CreateDefaultSubobject<UEWFlickerLightComponent>(TEXT("Light"));
	RootComponent = Light;
}
