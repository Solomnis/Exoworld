#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "EWGroomLODSubsystem.generated.h"

class UGroomComponent;

/**
 * Groom-LOD op afstand (2026-12-05, paarden v16; oordeel v15: "1% low 58 fps"). De haarsimulatie van manen en staarten
 * (setup_paard_groom.py, LOD0) kost ~1,5 ms GPU voor vijf paarden. De ingebouwde LOD-keuze op schermgrootte hield het
 * kamp (6 m) op LOD0 en wisselde heen en weer (simulatie aanmaken/afbreken = pieken op de game thread). Daarom kiest
 * dit subsysteem vier keer per seconde per GroomComponent een vaste LOD op afstand tot de camera, met marge:
 *   < SimDist (3 m, v18; staarten SimTail 8 m): LOD0 (simulatie), tot FarDist (11 m): LOD1 (geen simulatie, 60 % van de haren), verder LOD2.
 * v17: staarten tot SimTail (8 m) gesimuleerd. Alleen grooms met meer dan 1 LOD.
 * Cvars: ew.GroomLOD.Sim, ew.GroomLOD.SimTail, ew.GroomLOD.Far (cm), ew.GroomLOD.Enable (0/1).
 */
UCLASS()
class EXOWORLDGAMEPLAY_API UEWGroomLODSubsystem : public UTickableWorldSubsystem
{
	GENERATED_BODY()

public:
	virtual bool DoesSupportWorldType(const EWorldType::Type WorldType) const override;
	virtual void Tick(float DeltaTime) override;
	virtual TStatId GetStatId() const override;

private:
	float Accum = 0.f;
	TMap<TWeakObjectPtr<UGroomComponent>, int32> Current;
};
