#include "HAL/IConsoleManager.h"

/**
 * Console-variabelen die de GASP-AnimBP (Game Animation Sample, motion matching) opvraagt.
 * In het sample komen ze uit de plugin DataDrivenCVars, die UE 5.8 niet meer heeft. Zonder deze registratie logt
 * elke AnimBP elk beeld "Failed to find console variable" (71.000 regels in 2 minuten Hattem, 2026-11-14) en krijgt
 * hij 0 terug. De standaardwaarden hier zijn dus bewust 0: hetzelfde gedrag als voorheen, alleen zonder logspam.
 */
static TAutoConsoleVariable<int32> GDDCvarMMDatabaseLOD(TEXT("DDCvar.MMDatabaseLOD"), 0, TEXT("GASP: motion-matching-database-LOD."));
static TAutoConsoleVariable<float> GDDCvarOffsetRootRadius(TEXT("DDCvar.OffsetRootBone.TranslationRadius"), 0.f, TEXT("GASP: Offset Root Bone translatiestraal."));
static TAutoConsoleVariable<int32> GDDCvarThreadSafeUpdate(TEXT("DDCVar.ThreadSafeAnimationUpdate.Enable"), 0, TEXT("GASP: thread-safe animatie-update."));
static TAutoConsoleVariable<int32> GDDCvarExperimentalSM(TEXT("DDCVar.ExperimentalStateMachine.Enable"), 0, TEXT("GASP: experimentele state machine."));
static TAutoConsoleVariable<int32> GDDCvarLocomotionCMC(TEXT("DDCVar.LocomotionSetupCMC"), 0, TEXT("GASP: locomotion-instellingen via de CharacterMovementComponent."));
static TAutoConsoleVariable<int32> GDDCvarDebugShapes(TEXT("DDCvar.DrawCharacterDebugShapes"), 0, TEXT("GASP: debugvormen tekenen."));
static TAutoConsoleVariable<int32> GDDCvarDebugStates(TEXT("DDCvar.DrawCharacterDebugStates"), 0, TEXT("GASP: debugtoestanden tekenen."));
static TAutoConsoleVariable<int32> GDDCvarDebugGraphs(TEXT("DDCvar.DrawCharacterDebugGraphs"), 0, TEXT("GASP: debuggrafieken tekenen."));
