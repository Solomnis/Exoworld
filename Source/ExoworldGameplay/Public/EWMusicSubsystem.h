#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "EWMusicSubsystem.generated.h"

class UAudioComponent;
class USoundBase;

/**
 * Muziek in de wereld (2026-12-02, wens gebruiker: muziek in het spel zetten zodra de proeven goed zijn; V10/V11).
 * Per kaart een lijst stukken voor "dag", "nacht" en "actie" uit Config/EWMuziek.json. Een stuk speelt één keer, dan komt
 * er een stille pauze (pauze_s, willekeurig tussen min en max) en daarna het volgende stuk voor de stand van dat moment.
 * Wisselt de stand (dag <-> nacht, of handmatig), dan vloeit het stuk weg (fade_s) en begint het nieuwe na een korte rust.
 * Geen stukken voor deze kaart of stand = stilte. Stand "actie" alleen met ew.Muziek actie (nog geen gevechtsherkenning).
 * Test: ew.Muziek [aan|uit|volgende|dag|nacht|actie|auto|info]; volume: ew.MuziekVolume.
 */
UCLASS()
class EXOWORLDGAMEPLAY_API UEWMusicSubsystem : public UTickableWorldSubsystem
{
	GENERATED_BODY()

public:
	virtual bool DoesSupportWorldType(const EWorldType::Type WorldType) const override;
	virtual void OnWorldBeginPlay(UWorld& InWorld) override;
	virtual void Tick(float DeltaTime) override;
	virtual TStatId GetStatId() const override;

	void SetEnabled(bool bOn);
	void Next();
	/** "" = automatisch (dag/nacht uit de spelklok). */
	void ForceState(const FString& State);
	FString Describe() const;

private:
	void LoadConfig();
	FString CurrentState() const;
	void PlayFor(const FString& State);
	void FadeOutCurrent(float Seconds);

	TMap<FString, TArray<FString>> Tracks;          // stand -> asset-paden (voor deze kaart)
	UPROPERTY() TObjectPtr<UAudioComponent> Playing;
	FString PlayingState;
	FString PlayingPath;
	FString LastPath;                               // vorige stuk (niet twee keer achter elkaar)
	FString LastState;                              // stand van het vorige stuk
	FString Forced;
	float Volume = 0.35f;
	float Fade = 4.f;
	float PauseMin = 25.f;
	float PauseMax = 70.f;
	float WaitLeft = 5.f;                           // seconden tot het volgende stuk (eerste stuk na 5 s)
	bool bEnabled = true;
	bool bLoaded = false;
};
