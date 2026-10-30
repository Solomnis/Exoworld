#pragma once

#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "EWInteractionPromptWidget.generated.h"

class UTextBlock;

/**
 * Eenvoudige interactie-prompt onderin beeld ("[E]  Openen Deur"), volledig in C++ opgebouwd.
 * Tijdelijk: de echte UI-stijl komt in de UI-fase als Widget Blueprint met deze klasse als ouder.
 */
UCLASS()
class EXOWORLDGAMEPLAY_API UEWInteractionPromptWidget : public UUserWidget
{
	GENERATED_BODY()

public:
	/** Lege tekst = verbergen. */
	void ShowPrompt(const FText& Text);

protected:
	virtual TSharedRef<SWidget> RebuildWidget() override;
	virtual void NativeConstruct() override;

private:
	UPROPERTY(Transient)
	TObjectPtr<UTextBlock> Label;
};
