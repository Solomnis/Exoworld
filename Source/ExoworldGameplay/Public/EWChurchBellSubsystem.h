#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "EWChurchBellSubsystem.generated.h"

class USoundBase;
class USoundAttenuation;

/**
 * Kerkklok in de toren van de Sint-Klearstkerk (2026-12-01, blok 1.4 d). Geluid: SW_Kerkklok (Tools/Audio/gen_kerkklok.py,
 * zelf berekend). Luidt volgens de spelklok (speelwaarden, nog na te kijken):
 *  - zondag 9.00: luiden voor de mis (zwaaiende klok, ~40 slagen);
 *  - zondag 10.00: drie slagen bij de elevatie (dan knielen de kerkgangers, zie UEWDailyRoutineComponent::MaybeKneel);
 *  - elke dag 6, 12 en 18 uur: drie keer drie slagen (angelus; kenners nakijken).
 * De toren wordt gevonden via de kerkmesh SM_Kerk_Hattem_Hol; geen kerk in de wereld = geen klok.
 * Bij een tijdsprong (ew.Time, slapen) wordt niet ingehaald. Test: ew.Klok [luiden|elevatie|angelus].
 */
UCLASS()
class EXOWORLDGAMEPLAY_API UEWChurchBellSubsystem : public UTickableWorldSubsystem
{
	GENERATED_BODY()

public:
	virtual bool DoesSupportWorldType(const EWorldType::Type WorldType) const override;
	virtual void Tick(float DeltaTime) override;
	virtual TStatId GetStatId() const override;

	/** Een reeks slagen: Strokes slagen, Gap s ertussen (echte tijd), na elke Group slagen GroupPause s extra. */
	void Ring(int32 Strokes, float Gap, int32 Group = 0, float GroupPause = 0.f, float Volume = 1.f);
	bool FindTower();

private:
	void Stroke();

	UPROPERTY() TObjectPtr<USoundBase> Sound;
	UPROPERTY() TObjectPtr<USoundAttenuation> Attenuation;
	FVector Bell = FVector::ZeroVector;
	bool bTowerSearched = false;
	bool bHaveTower = false;
	float LastHour = -1.f;
	int32 LastDay = -1;
	int32 Left = 0;
	int32 Done = 0;
	float StrokeGap = 1.f;
	int32 GroupSize = 0;
	float GroupGap = 0.f;
	float NextIn = 0.f;
	float StrokeVolume = 1.f;
};
