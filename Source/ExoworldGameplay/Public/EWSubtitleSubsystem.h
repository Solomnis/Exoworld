#pragma once

#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "Subsystems/WorldSubsystem.h"
#include "EWSubtitleSubsystem.generated.h"

class UTextBlock;

/**
 * Ondertitel onderaan in beeld: naam in een warme kleur, daaronder de regel in wit met schaduw.
 * Volledig in C++ opgebouwd (zoals UEWInteractionPromptWidget); de echte UI-stijl komt in de UI-fase.
 */
UCLASS()
class EXOWORLDGAMEPLAY_API UEWSubtitleWidget : public UUserWidget
{
	GENERATED_BODY()

public:
	/** WrapAt: breedte (Slate-eenheden) waarop de regel terugloopt. */
	void ShowLine(const FText& Speaker, const FText& Line, float WrapAt);
	void HideLine();

protected:
	virtual TSharedRef<SWidget> RebuildWidget() override;
	virtual void NativeConstruct() override;

private:
	UPROPERTY(Transient)
	TObjectPtr<UTextBlock> SpeakerLabel;

	UPROPERTY(Transient)
	TObjectPtr<UTextBlock> LineLabel;
};

/**
 * Ondertitels (dialoog-v0, 2026-11-16): een wachtrij van regels die na elkaar onderaan in beeld komen.
 * Per wereld; de widget hangt aan de eerste lokale speler. Zonder speler (headless) wordt alleen gelogd.
 * Console: ew.Say "<spreker>" "<regel>" [duur].
 */
UCLASS()
class EXOWORLDGAMEPLAY_API UEWSubtitleSubsystem : public UWorldSubsystem
{
	GENERATED_BODY()

public:
	static UEWSubtitleSubsystem* Get(const UObject* WorldContext);

	/** Leestijd voor een regel: ~0,06 s per teken, minstens 2,5 s. */
	static float ComputeDuration(const FText& Line);

	/**
	 * Zet een regel in de wachtrij. Duration 0 = automatisch (ComputeDuration).
	 * bInterrupt: de wachtrij legen en deze regel meteen tonen (praten met E: niet tien regels opstapelen).
	 */
	UFUNCTION(BlueprintCallable, Category = "Subtitles")
	void ShowLine(FText Speaker, FText Line, float Duration = 0.f, bool bInterrupt = false);

	UFUNCTION(BlueprintCallable, Category = "Subtitles")
	void ClearAll();

	UFUNCTION(BlueprintPure, Category = "Subtitles")
	bool IsShowing() const { return bShowing; }

	virtual void Deinitialize() override;

protected:
	virtual bool DoesSupportWorldType(const EWorldType::Type WorldType) const override;

private:
	struct FQueuedLine
	{
		FText Speaker;
		FText Line;
		float Duration = 0.f;
	};

	void ShowNext();
	UEWSubtitleWidget* EnsureWidget();

	TArray<FQueuedLine> Queue;
	bool bShowing = false;
	FTimerHandle LineTimer;

	UPROPERTY(Transient)
	TObjectPtr<UEWSubtitleWidget> Widget;
};
