#include "EWInteractionPromptWidget.h"

#include "Blueprint/WidgetTree.h"
#include "Components/Border.h"
#include "Components/TextBlock.h"

TSharedRef<SWidget> UEWInteractionPromptWidget::RebuildWidget()
{
	// boom alleen in code opbouwen als er (nog) geen Widget Blueprint-ontwerp is
	if (WidgetTree && !WidgetTree->RootWidget)
	{
		UBorder* Background = WidgetTree->ConstructWidget<UBorder>(UBorder::StaticClass(), TEXT("Background"));
		Background->SetBrushColor(FLinearColor(0.f, 0.f, 0.f, 0.55f));
		Background->SetPadding(FMargin(16.f, 8.f));
		WidgetTree->RootWidget = Background;

		Label = WidgetTree->ConstructWidget<UTextBlock>(UTextBlock::StaticClass(), TEXT("Label"));
		FSlateFontInfo Font = Label->GetFont();
		Font.Size = 20;
		Label->SetFont(Font);
		Label->SetColorAndOpacity(FSlateColor(FLinearColor(0.95f, 0.92f, 0.85f)));
		Background->SetContent(Label);
	}
	return Super::RebuildWidget();
}

void UEWInteractionPromptWidget::NativeConstruct()
{
	Super::NativeConstruct();
	SetVisibility(ESlateVisibility::Collapsed);
}

void UEWInteractionPromptWidget::ShowPrompt(const FText& Text)
{
	if (!Label)
	{
		return;
	}
	if (Text.IsEmpty())
	{
		SetVisibility(ESlateVisibility::Collapsed);
		return;
	}
	if (!Label->GetText().EqualTo(Text))
	{
		Label->SetText(Text);
	}
	SetVisibility(ESlateVisibility::HitTestInvisible);
}
