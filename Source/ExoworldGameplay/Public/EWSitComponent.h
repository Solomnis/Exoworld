#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "EWSitComponent.generated.h"

class UAnimMontage;
class UAnimSequenceBase;

/**
 * Laat het personage gaan zitten en weer opstaan (bank, stoel, kist).
 *
 * Er zijn geen animaties voor gaan zitten/opstaan, dus: omdraaien voor de zitplek -> het begin van
 * "hurken" tot het bekken op zithoogte is (terwijl de voeten naar de zitplek schuiven) -> een herhaalde
 * zit-animatie. Opstaan = "opstaan uit hurken" vanaf zithoogte, met een kleine stap naar voren.
 * Zolang het personage zit, negeert het beweeg-invoer; de stoel zelf wordt genegeerd bij botsingen
 * tot de capsule er weer vrij van is.
 */
UCLASS(ClassGroup = (Exoworld), meta = (BlueprintSpawnableComponent))
class EXOWORLDGAMEPLAY_API UEWSitComponent : public UActorComponent
{
	GENERATED_BODY()

public:
	UEWSitComponent();

	/** Gaan zitten: bekken van staand naar zithoogte. */
	UPROPERTY(EditAnywhere, Category = "Sit|Animation")
	TObjectPtr<UAnimSequenceBase> SitDownAnimation;

	/** Tot hier speelt SitDownAnimation (seconden); daarna begint de zit-loop. */
	UPROPERTY(EditAnywhere, Category = "Sit|Animation", meta = (ClampMin = 0, Units = "s"))
	float SitDownEnd = 0.5f;

	/** Herhaalde zit-animatie. */
	UPROPERTY(EditAnywhere, Category = "Sit|Animation")
	TObjectPtr<UAnimSequenceBase> SeatedAnimation;

	UPROPERTY(EditAnywhere, Category = "Sit|Animation")
	TObjectPtr<UAnimSequenceBase> StandUpAnimation;

	/** Deel van StandUpAnimation dat speelt (vanaf ongeveer zithoogte tot rechtop). */
	UPROPERTY(EditAnywhere, Category = "Sit|Animation", meta = (ClampMin = 0, Units = "s"))
	float StandUpStart = 0.05f;

	UPROPERTY(EditAnywhere, Category = "Sit|Animation", meta = (ClampMin = 0, Units = "s"))
	float StandUpEnd = 0.9f;

	/** Hoe ver het bekken in de zit-animatie achter de voeten (root) zit; zo ver staat de root vóór de zitplek. */
	UPROPERTY(EditAnywhere, Category = "Sit", meta = (Units = "cm"))
	float PelvisBehindRoot = 17.f;

	/** Afstand van de zitplek tot waar de speler zich omdraait (vóór de stoel). */
	UPROPERTY(EditAnywhere, Category = "Sit", meta = (ClampMin = 0, Units = "cm"))
	float ApproachDistance = 60.f;

	/** Bij het opstaan zo ver naar voren stappen. */
	UPROPERTY(EditAnywhere, Category = "Sit", meta = (ClampMin = 0, Units = "cm"))
	float StandUpStep = 30.f;

	UPROPERTY(EditAnywhere, Category = "Sit", meta = (ClampMin = 0, Units = "s"))
	float TurnDuration = 0.35f;

	UPROPERTY(EditAnywhere, Category = "Sit", meta = (ClampMin = 0, Units = "s"))
	float BlendTime = 0.25f;

	/**
	 * Gaat zitten op SeatPoint (midden van het zitvlak aan de voorkant; +X = de kant waar de benen heen wijzen).
	 * SeatActor wordt genegeerd bij botsingen. False als het personage al zit of bezig is.
	 */
	UFUNCTION(BlueprintCallable, Category = "Sit")
	bool SitOn(const FTransform& SeatPoint, AActor* SeatActor);

	UFUNCTION(BlueprintCallable, Category = "Sit")
	void StandUp();

	/**
	 * Vervangt de zit-loop door een eigen zittende animatie (drinken, praten aan tafel) zodra het personage zit.
	 * ForwardShift: zoveel cm schuift de actor naar voren, voor een animatie waarin het bekken verder achter de voeten
	 * zit dan in de gewone zit-loop (PelvisBehindRoot). Leeg = terug naar de gewone zit-loop.
	 */
	UFUNCTION(BlueprintCallable, Category = "Sit")
	void SetSeatedLoop(UAnimSequenceBase* Animation, float ForwardShift = 0.f, float UpShift = 0.f);

	/** True van het begin van gaan zitten tot het einde van opstaan. */
	UFUNCTION(BlueprintPure, Category = "Sit")
	bool IsSeated() const { return Phase != EPhase::Idle; }

	/** True als het personage echt zit (en dus kan opstaan). */
	UFUNCTION(BlueprintPure, Category = "Sit")
	bool CanStandUp() const { return Phase == EPhase::Seated || Phase == EPhase::SittingDown; }

	DECLARE_MULTICAST_DELEGATE_OneParam(FEWSeatChanged, AActor* /*Seat*/);
	/** Na het opstaan, zodra de speler vrij van de stoel staat (de stoel is weer vrij). */
	FEWSeatChanged OnLeftSeat;

protected:
	virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;

private:
	enum class EPhase : uint8 { Idle, Turning, SittingDown, Seated, StandingUp };

	void BeginSitDown();
	void FinishStandUp();
	void ApplySeatedLoop();

	/** Eigen zit-loop (SetSeatedLoop) en hoe ver de actor daarvoor naar voren staat. */
	UPROPERTY(Transient)
	TObjectPtr<UAnimSequenceBase> CustomSeated;
	float CustomShift = 0.f;
	float AppliedShift = 0.f;
	/** Mesh-hoogte voor een eigen loop (liggen in de bedstee); de oorspronkelijke relatieve meshpositie om terug te zetten. */
	float CustomUp = 0.f;
	bool bMeshRaised = false;
	FVector MeshBaseLocation = FVector::ZeroVector;
	void SetMeshRaise(float Up);
	void SetMoveInputIgnored(bool bIgnored) const;
	/** Zet de actor op een plek in het horizontale vlak (hoogte blijft) met een richting. */
	void PlaceActor(const FVector& Location, const FQuat& Rotation) const;

	EPhase Phase = EPhase::Idle;
	TWeakObjectPtr<AActor> Seat;
	FVector SeatedLocation = FVector::ZeroVector;
	FQuat SeatedRotation = FQuat::Identity;

	/** Huidige beweging van de actor (omdraaien, naar de zitplek schuiven, uitstappen). */
	FVector MoveFrom = FVector::ZeroVector;
	FVector MoveTo = FVector::ZeroVector;
	FQuat TurnFrom = FQuat::Identity;
	float MoveDuration = 0.f;
	float MoveElapsed = 0.f;

	/** Na het opstaan: de stoel pas weer laten botsen als de capsule er vrij van is. */
	bool bWaitingToClearSeat = false;

	FTimerHandle PhaseTimer;
};
