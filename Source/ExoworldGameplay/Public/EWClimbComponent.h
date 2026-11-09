#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "EWClimbComponent.generated.h"

class ACharacter;
class UAnimMontage;
class UAnimSequenceBase;
class UPrimitiveComponent;

UENUM(BlueprintType)
enum class EEWClimbState : uint8
{
	None,
	/** Naar de hangplek glijden. */
	Grabbing,
	Hanging,
	Shimmying,
	ClimbingUp
};

/**
 * Aan een richel hangen, zijwaarts schuiven, optrekken en loslaten. Werkt op willekeurige geometrie:
 * een verticale muur met een beloopbare bovenkant. Grijpen bij springen naar een te hoge richel, of
 * vanzelf tijdens een val langs een richel. Animaties uit de FreeAnimationLibrary (root motion aan
 * voor schuiven en optrekken).
 */
UCLASS(ClassGroup = (Exoworld), meta = (BlueprintSpawnableComponent))
class EXOWORLDGAMEPLAY_API UEWClimbComponent : public UActorComponent
{
	GENERATED_BODY()

public:
	UEWClimbComponent();

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Climb|Animations")
	TObjectPtr<UAnimSequenceBase> HangIdle;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Climb|Animations")
	TObjectPtr<UAnimSequenceBase> ShimmyLeft;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Climb|Animations")
	TObjectPtr<UAnimSequenceBase> ShimmyRight;

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Climb|Animations")
	TObjectPtr<UAnimSequenceBase> ClimbUp;

	/** Hoogte van de handen boven de voeten in de hang-animatie (gemeten: 143 cm). */
	UPROPERTY(EditAnywhere, Category = "Climb|Pose", meta = (Units = "cm"))
	float HandHeight = 143.f;

	/** Hoe ver de handen onder de bovenkant van de richel grijpen. */
	UPROPERTY(EditAnywhere, Category = "Climb|Pose", meta = (Units = "cm"))
	float GripBelowTop = 4.f;

	/** Zo ver blijven knieën, voeten, borst en hoofd van de muur tijdens hangen en schuiven. */
	UPROPERTY(EditAnywhere, Category = "Climb|Pose", meta = (ClampMin = 0, Units = "cm"))
	float WallClearance = 2.f;

	/** Zo ver mag de pols voorbij de muurkant liggen (de hand ligt bovenop de rand). */
	UPROPERTY(EditAnywhere, Category = "Climb|Pose", meta = (ClampMin = 0, Units = "cm"))
	float HandOverEdge = 6.f;

	/** Overvloeitijd tussen schuifstappen en de hangpose. */
	UPROPERTY(EditAnywhere, Category = "Climb|Pose", meta = (ClampMin = 0, Units = "s"))
	float ShimmyBlend = 0.25f;

	/** Capsulestraal tijdens het hangen (handen zitten ~20 cm vóór de voeten). */
	UPROPERTY(EditAnywhere, Category = "Climb|Pose", meta = (Units = "cm"))
	float HangCapsuleRadius = 22.f;

	/** Springend grijpen: richels van deze hoogte boven de voeten. */
	UPROPERTY(EditAnywhere, Category = "Climb|Limits", meta = (Units = "cm"))
	float MinJumpGrabHeight = 220.f;

	UPROPERTY(EditAnywhere, Category = "Climb|Limits", meta = (Units = "cm"))
	float MaxJumpGrabHeight = 340.f;

	/** Vallend grijpen: de richel moet tussen deze hoogtes boven de voeten zitten. */
	UPROPERTY(EditAnywhere, Category = "Climb|Limits", meta = (Units = "cm"))
	float MinFallGrabHeight = 120.f;

	UPROPERTY(EditAnywhere, Category = "Climb|Limits", meta = (Units = "cm"))
	float MaxFallGrabHeight = 190.f;

	UPROPERTY(EditAnywhere, Category = "Climb|Limits", meta = (Units = "s"))
	float GrabDuration = 0.25f;

	UFUNCTION(BlueprintPure, Category = "Climb")
	bool IsClimbing() const { return State != EEWClimbState::None; }
	bool IsHanging() const { return State == EEWClimbState::Hanging; }

	UFUNCTION(BlueprintPure, Category = "Climb")
	EEWClimbState GetState() const { return State; }

	/** Probeert een richel te grijpen (springend: hoge richel; anders: vallend langs een richel). */
	UFUNCTION(BlueprintCallable, Category = "Climb")
	bool TryGrabLedge(bool bFromJump);

	/** Grijpt de richel vóór het personage (120-190 cm boven de voeten) en trekt zich meteen op (bijv. bovenaan een ladder). */
	bool GrabLedgeAndClimbUp();

	/** Beweeginvoer tijdens het hangen: links/rechts = schuiven, vooruit = optrekken, achteruit = loslaten. */
	void HandleMoveInput(float Right, float Forward);

	UFUNCTION(BlueprintCallable, Category = "Climb")
	bool TryClimbUp();

	UFUNCTION(BlueprintCallable, Category = "Climb")
	void Drop();

	/** Debug: logt (en wist) hoe diep lichaamsdelen tijdens hangen/schuiven in de muur staken. */
	void LogWallDepth();

protected:
	virtual void BeginPlay() override;
	virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;

private:
	struct FLedge
	{
		FVector Top = FVector::ZeroVector;
		FVector Normal = FVector::ZeroVector;
		TWeakObjectPtr<UPrimitiveComponent> Component;
	};

	ACharacter* GetCharacter() const;
	bool FindLedge(const FVector& Center, float FeetZ, const FVector& Forward, float MinHeight, float MaxHeight, FLedge& Out) const;
	void HangTransform(const FLedge& Ledge, FVector& OutLocation, FRotator& OutRotation) const;
	void StartShimmy(float Direction);
	UAnimMontage* Play(UAnimSequenceBase* Animation, int32 LoopCount, float BlendIn = 0.2f);
	void PlayHangIdle();
	void OnShimmyEnded(UAnimMontage* Montage, bool bInterrupted);
	void OnClimbUpEnded(UAnimMontage* Montage, bool bInterrupted);
	void Release(bool bLanded);

	EEWClimbState State = EEWClimbState::None;
	FLedge Ledge;
	FVector GrabStart = FVector::ZeroVector;
	FRotator GrabStartRotation = FRotator::ZeroRotator;
	FVector GrabEnd = FVector::ZeroVector;
	FRotator GrabEndRotation = FRotator::ZeroRotator;
	float GrabElapsed = 0.f;
	float SavedRadius = 0.f;
	float ShimmyDirection = 0.f;
	float LastMoveInputTime = -1.f;
	float LastMoveRight = 0.f;
	float GrabCooldownUntil = 0.f;
	bool bClimbUpWhenHanging = false;

	/** Debug (ew.InteractDebug): diepste punt per lichaamsdeel in de muur. */
	void MeasureWallDepth(const ACharacter* Character);

	/** Schuift de mesh van de muur af zodat het lichaam er niet in steekt (zie WallClearance). */
	void UpdateWallClearance(ACharacter* Character, float DeltaTime);
	float WallOffset = 0.f;
	TWeakObjectPtr<UAnimMontage> ShimmyMontage;
	float DefaultMeshX = 0.f;
	TMap<FString, float> WallDepth;
};
