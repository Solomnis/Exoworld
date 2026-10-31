#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "EWLadderComponent.generated.h"

class AEWLadder;
class UAnimMontage;
class UAnimSequenceBase;

/**
 * Ladders op en af.
 *
 * De ladder-animatie (FreeAnimationLibrary) laat het lichaam omhoog klimmen terwijl de root stil blijft; hij is
 * niet herhaalbaar op de plaats. Gemeten (Tools/Unreal/measure_ladder_anims.py): elke stap duurt 1,2 s en gaat
 * 41,5 cm omhoog, en na 2,4 s is de houding gelijk aan het begin, 83 cm hoger. Daarom:
 * - de component zet zelf de positie in dat stuk van 2,4 s (vooruit = omhoog, achteruit = de animatie terug = omlaag);
 * - de capsule stijgt gelijkmatig mee (83 cm per 2,4 s), en de mesh zakt binnen elke cyclus evenveel terug,
 *   zodat het lichaam precies doet wat de animatie laat zien en de camera soepel meegaat;
 * - laat je los, dan klimt hij door tot de volgende rustpositie (elke 1,2 s staan handen en voeten op een sport);
 * - onderaan met achteruit eraf; bovenaan grijpt hij de rand (UEWClimbComponent) en trekt zich op.
 */
UCLASS(ClassGroup = (Exoworld), meta = (BlueprintSpawnableComponent))
class EXOWORLDGAMEPLAY_API UEWLadderComponent : public UActorComponent
{
	GENERATED_BODY()

public:
	UEWLadderComponent();

	/** Klimanimatie; alleen het stuk [0, CycleLength] wordt gebruikt. */
	UPROPERTY(EditAnywhere, Category = "Ladder|Animation")
	TObjectPtr<UAnimSequenceBase> ClimbAnimation;

	/** Lengte van één klimcyclus (twee stappen) in de animatie. */
	UPROPERTY(EditAnywhere, Category = "Ladder|Animation", meta = (ClampMin = 0.1, Units = "s"))
	float CycleLength = 2.4f;

	/** Zoveel stijgt het lichaam in één cyclus. */
	UPROPERTY(EditAnywhere, Category = "Ladder|Animation", meta = (ClampMin = 1, Units = "cm"))
	float CycleRise = 83.f;

	/** Rustpunten (handen en voeten op een sport) liggen elke zoveel seconden. */
	UPROPERTY(EditAnywhere, Category = "Ladder|Animation", meta = (ClampMin = 0.1, Units = "s"))
	float RestInterval = 1.2f;

	/** Afstand van de root (voeten) tot het vlak van de sporten (handen op 42 cm in de animatie). */
	UPROPERTY(EditAnywhere, Category = "Ladder", meta = (Units = "cm"))
	float DistanceToLadder = 42.f;

	/** Afspeelsnelheid omhoog / omlaag, en met de sprintknop. */
	UPROPERTY(EditAnywhere, Category = "Ladder", meta = (ClampMin = 0.1))
	float ClimbSpeed = 1.f;

	UPROPERTY(EditAnywhere, Category = "Ladder", meta = (ClampMin = 0.1))
	float FastClimbSpeed = 1.6f;

	/** Onderaan eraf: zo ver een stap terug (ver genoeg van een muur achter de ladder voor de muur-hand). */
	UPROPERTY(EditAnywhere, Category = "Ladder", meta = (ClampMin = 0, Units = "cm"))
	float StepOffDistance = 30.f;

	UPROPERTY(EditAnywhere, Category = "Ladder", meta = (ClampMin = 0, Units = "s"))
	float StepOffDuration = 0.5f;

	UPROPERTY(EditAnywhere, Category = "Ladder", meta = (ClampMin = 0, Units = "s"))
	float MountDuration = 0.3f;

	UPROPERTY(EditAnywhere, Category = "Ladder", meta = (ClampMin = 0, Units = "s"))
	float BlendTime = 0.3f;

	/** Bovenaan: de rand grijpen als die zo hoog boven de voeten zit (binnen het grijpbereik van de klimcomponent). */
	UPROPERTY(EditAnywhere, Category = "Ladder", meta = (Units = "cm"))
	float TopGrabHeight = 175.f;

	UFUNCTION(BlueprintCallable, Category = "Ladder")
	bool Mount(AEWLadder* Ladder);

	UFUNCTION(BlueprintPure, Category = "Ladder")
	bool IsOnLadder() const { return State != EState::None; }

	/** Beweeginvoer op de ladder: vooruit = omhoog, achteruit = omlaag; bFast = sprintknop. */
	void HandleMoveInput(float Right, float Forward, bool bFast = false);

	/** Eraf (onderaan) of loslaten. */
	UFUNCTION(BlueprintCallable, Category = "Ladder")
	void Dismount();

protected:
	virtual void BeginPlay() override;
	virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;

private:
	enum class EState : uint8 { None, Mounting, Climbing, Leaving };

	void ApplyProgress();
	void HandOffToLedge();
	void FinishLeaving();
	float RisePerSecond() const { return CycleRise / CycleLength; }

	EState State = EState::None;
	TWeakObjectPtr<AEWLadder> ActiveLadder;

	UPROPERTY(Transient)
	TObjectPtr<UAnimMontage> Montage;

	/** Voortgang in seconden animatie sinds de onderste stand (s); de cyclus is fmod(s, CycleLength). */
	float Progress = 0.f;
	/** Richting waarin het laatst geklommen werd (om door te klimmen tot een rustpunt). */
	float LastDirection = 0.f;
	float InputForward = 0.f;
	bool bInputFast = false;
	float LastInputTime = -1.f;

	/** Actorhoogte bij Progress 0 en de normale mesh-hoogte. */
	float BaseActorZ = 0.f;
	float DefaultMeshZ = 0.f;

	/** Opstappen en afstappen: van/naar een plek glijden en de mesh terugzetten. */
	FVector MoveFrom = FVector::ZeroVector;
	FVector MoveTo = FVector::ZeroVector;
	FQuat TurnFrom = FQuat::Identity;
	FQuat TurnTo = FQuat::Identity;
	float MeshZFrom = 0.f;
	float MoveElapsed = 0.f;
	float MoveDuration = 0.f;
	bool bHandedOff = false;

	/** Debug (ew.InteractDebug): bekkenhoogte van het vorige frame en de grootste sprong. */
	float LastPelvisZ = 0.f;
	float MaxPelvisJump = 0.f;
};
