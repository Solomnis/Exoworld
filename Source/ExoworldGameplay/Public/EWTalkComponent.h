#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "EWTalkComponent.generated.h"

class UEWInteractableComponent;
struct FEWTalkLine;
struct FEWTalkProfile;

/**
 * Praten met een NPC - dialoog-v0 (2026-11-16); fase 6 (het echte dialoogsysteem) vervangt of breidt dit uit.
 *
 * Zit als default subobject "Talk" op AEWCharacter (dus ook op BP_EW_NPC; bij de speler staat er geen profiel en
 * doet hij niets). Is TalkProfile een profiel uit `Config/EWGesprekken.json` (zie FEWConversationData), dan maakt de
 * component bij BeginPlay zelf een UEWInteractableComponent op de eigenaar (naam + actie uit het profiel), zodat de
 * prompt via het gewone interactiesysteem komt.
 *
 * Praten (E) of groeten (speler komt binnen greet_radius, NPC doet greet_activity, max eens per cooldown):
 * ondertitel, set_fact, en de NPC draait zich 2-4 s naar de speler toe. Dat draaien is een tijdelijke override die het
 * dagritme respecteert: alleen als hij stilstaat en niet zit; gaat hij lopen of wisselt zijn stop, dan stopt het meteen;
 * anders draait hij daarna terug naar de richting van daarvoor (bv. de LookAt van zijn stop).
 *
 * Python: npc.get_component_by_class(unreal.EWTalkComponent).set_editor_property("talk_profile", "Poortwachter_Dijkpoort").
 * Console: ew.Talk <profiel>.
 */
UCLASS(ClassGroup = (Exoworld), meta = (BlueprintSpawnableComponent))
class EXOWORLDGAMEPLAY_API UEWTalkComponent : public UActorComponent
{
	GENERATED_BODY()

public:
	UEWTalkComponent();

	/** Profiel in Config/EWGesprekken.json ("profiles"); leeg = deze NPC praat niet. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Talk")
	FName TalkProfile;

	/** Hoogte van het interactiepunt boven het actor-midden (capsule) - ongeveer de borst. */
	UPROPERTY(EditAnywhere, Category = "Talk", meta = (Units = "cm"))
	float PromptHeight = 50.f;

	UPROPERTY(EditAnywhere, Category = "Talk", meta = (ClampMin = 0, Units = "cm"))
	float InteractionRange = 250.f;

	/** Maximale draaisnelheid van het lichaam naar de speler (graden per seconde). */
	UPROPERTY(EditAnywhere, Category = "Talk", meta = (ClampMin = 1))
	float TurnSpeed = 220.f;

	/** Laat de NPC een talk-regel zeggen (alsof Listener met hem praat). False als er niets te zeggen is. */
	UFUNCTION(BlueprintCallable, Category = "Talk")
	bool Talk(AActor* Listener);

	/** Laat de NPC een greet-regel zeggen. */
	UFUNCTION(BlueprintCallable, Category = "Talk")
	bool Greet(AActor* Listener);

	/** Bestaat het profiel (en is de interactie aangemaakt)? */
	UFUNCTION(BlueprintPure, Category = "Talk")
	bool HasProfile() const { return Interactable != nullptr; }

	/** Draai Seconds seconden naar Target (praatje tussen NPC's, 2026-11-26); daarna terug, zoals bij de speler. */
	void FaceFor(AActor* Target, float Seconds) { StartFacing(Target, Seconds); }

protected:
	virtual void BeginPlay() override;
	virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;

private:
	UFUNCTION()
	void HandleInteracted(UEWInteractableComponent* Source, AActor* Instigator);

	const FEWTalkProfile* FindProfile() const;
	bool SayFrom(const TArray<FEWTalkLine>& Lines, int32& RotateCounter, AActor* Listener, bool bInterrupt);

	void UpdateGreeting();
	void UpdateFacing(float DeltaTime);
	void StartFacing(AActor* Listener, float Seconds);
	void StopFacing();
	/** Staat de NPC stil en zit hij niet (dan mag hij zich omdraaien)? */
	bool CanTurn() const;
	int32 GetRoutineStop() const;

	UPROPERTY(Transient)
	TObjectPtr<UEWInteractableComponent> Interactable;

	int32 GreetCounter = 0;
	int32 TalkCounter = 0;
	double LastGreetTime = -1.0e9;
	/** De speler was buiten de groetstraal sinds de vorige groet (opnieuw binnenkomen = opnieuw groeten). */
	bool bGreetArmed = true;
	float GreetCheckTimer = 0.f;

	enum class EFacing : uint8 { None, Facing, Returning };
	EFacing Facing = EFacing::None;
	TWeakObjectPtr<AActor> FaceTarget;
	float FaceTimeLeft = 0.f;
	/** Richting van voor het gesprek (de routine had hem zo neergezet). */
	float ReturnYaw = 0.f;
	int32 FaceStop = INDEX_NONE;
};
