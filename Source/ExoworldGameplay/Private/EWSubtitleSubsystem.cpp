#include "EWSubtitleSubsystem.h"
#include "GameFramework/Pawn.h"
#include "EngineUtils.h"
#include "EWFeelingsComponent.h"
#include "EWAppearanceComponent.h"

#include "Blueprint/WidgetLayoutLibrary.h"
#include "Blueprint/WidgetTree.h"
#include "Components/Border.h"
#include "Components/TextBlock.h"
#include "Components/VerticalBox.h"
#include "Components/VerticalBoxSlot.h"
#include "Engine/Engine.h"
#include "Engine/World.h"
#include "ExoworldCore.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "Misc/Parse.h"
#include "TimerManager.h"

// --- Widget ---

TSharedRef<SWidget> UEWSubtitleWidget::RebuildWidget()
{
	if (WidgetTree && !WidgetTree->RootWidget)
	{
		// lichte donkere band achter de tekst, zodat hij ook op een lichte lucht leesbaar blijft
		UBorder* Background = WidgetTree->ConstructWidget<UBorder>(UBorder::StaticClass(), TEXT("Background"));
		Background->SetBrushColor(FLinearColor(0.f, 0.f, 0.f, 0.3f));
		Background->SetPadding(FMargin(18.f, 6.f, 18.f, 8.f));
		WidgetTree->RootWidget = Background;

		UVerticalBox* Box = WidgetTree->ConstructWidget<UVerticalBox>(UVerticalBox::StaticClass(), TEXT("Box"));
		Background->SetContent(Box);

		SpeakerLabel = WidgetTree->ConstructWidget<UTextBlock>(UTextBlock::StaticClass(), TEXT("Speaker"));
		FSlateFontInfo SpeakerFont = SpeakerLabel->GetFont();
		SpeakerFont.Size = 17;
		SpeakerLabel->SetFont(SpeakerFont);
		// warm okergeel
		SpeakerLabel->SetColorAndOpacity(FSlateColor(FLinearColor::FromSRGBColor(FColor(240, 196, 120))));
		SpeakerLabel->SetShadowOffset(FVector2D(1.5f, 1.5f));
		SpeakerLabel->SetShadowColorAndOpacity(FLinearColor(0.f, 0.f, 0.f, 0.9f));
		SpeakerLabel->SetJustification(ETextJustify::Center);
		if (UVerticalBoxSlot* SpeakerSlot = Box->AddChildToVerticalBox(SpeakerLabel))
		{
			SpeakerSlot->SetHorizontalAlignment(HAlign_Center);
			SpeakerSlot->SetPadding(FMargin(0.f, 0.f, 0.f, 2.f));
		}

		LineLabel = WidgetTree->ConstructWidget<UTextBlock>(UTextBlock::StaticClass(), TEXT("Line"));
		FSlateFontInfo LineFont = LineLabel->GetFont();
		LineFont.Size = 22;
		LineLabel->SetFont(LineFont);
		LineLabel->SetColorAndOpacity(FSlateColor(FLinearColor::White));
		LineLabel->SetShadowOffset(FVector2D(2.f, 2.f));
		LineLabel->SetShadowColorAndOpacity(FLinearColor(0.f, 0.f, 0.f, 0.95f));
		LineLabel->SetJustification(ETextJustify::Center);
		if (UVerticalBoxSlot* LineSlot = Box->AddChildToVerticalBox(LineLabel))
		{
			LineSlot->SetHorizontalAlignment(HAlign_Center);
		}
	}
	return Super::RebuildWidget();
}

void UEWSubtitleWidget::NativeConstruct()
{
	Super::NativeConstruct();
	SetVisibility(ESlateVisibility::Collapsed);
}

void UEWSubtitleWidget::ShowLine(const FText& Speaker, const FText& Line, float WrapAt)
{
	if (!SpeakerLabel || !LineLabel)
	{
		return;
	}
	SpeakerLabel->SetText(Speaker);
	SpeakerLabel->SetVisibility(Speaker.IsEmpty() ? ESlateVisibility::Collapsed : ESlateVisibility::HitTestInvisible);
	LineLabel->SetWrapTextAt(WrapAt);
	LineLabel->SetText(Line);
	SetVisibility(ESlateVisibility::HitTestInvisible);
}

void UEWSubtitleWidget::HideLine()
{
	SetVisibility(ESlateVisibility::Collapsed);
}

// --- Subsystem ---

UEWSubtitleSubsystem* UEWSubtitleSubsystem::Get(const UObject* WorldContext)
{
	const UWorld* World = GEngine ? GEngine->GetWorldFromContextObject(WorldContext, EGetWorldErrorMode::ReturnNull) : nullptr;
	return World ? World->GetSubsystem<UEWSubtitleSubsystem>() : nullptr;
}

bool UEWSubtitleSubsystem::DoesSupportWorldType(const EWorldType::Type WorldType) const
{
	return WorldType == EWorldType::Game || WorldType == EWorldType::PIE;
}

float UEWSubtitleSubsystem::ComputeDuration(const FText& Line)
{
	return FMath::Max(2.5f, 0.06f * Line.ToString().Len());
}

void UEWSubtitleSubsystem::ShowLine(FText Speaker, FText Line, float Duration, bool bInterrupt)
{
	if (Line.IsEmpty())
	{
		return;
	}
	UE_LOG(LogExoworld, Display, TEXT("Ondertitel: %s: %s"), *Speaker.ToString(), *Line.ToString());

	FQueuedLine Entry;
	Entry.Speaker = MoveTemp(Speaker);
	Entry.Line = MoveTemp(Line);
	Entry.Duration = Duration > 0.f ? Duration : ComputeDuration(Entry.Line);

	if (bInterrupt)
	{
		Queue.Reset();
		Queue.Add(MoveTemp(Entry));
		ShowNext();
		return;
	}
	Queue.Add(MoveTemp(Entry));
	if (!bShowing)
	{
		ShowNext();
	}
}

void UEWSubtitleSubsystem::ClearAll()
{
	Queue.Reset();
	bShowing = false;
	if (UWorld* World = GetWorld())
	{
		World->GetTimerManager().ClearTimer(LineTimer);
	}
	if (Widget)
	{
		Widget->HideLine();
	}
}

void UEWSubtitleSubsystem::ShowNext()
{
	UWorld* World = GetWorld();
	if (!World)
	{
		return;
	}
	World->GetTimerManager().ClearTimer(LineTimer);
	if (Queue.IsEmpty())
	{
		bShowing = false;
		if (Widget)
		{
			Widget->HideLine();
		}
		return;
	}

	const FQueuedLine Entry = Queue[0];
	Queue.RemoveAt(0);
	bShowing = true;
	// mond van de spreker laten bewegen (2026-11-27, feedback 2026-11-26 (34)): het personage met deze SpeakerName dat het
	// dichtst bij de speler is
	if (!Entry.Speaker.IsEmpty())
	{
		const APlayerController* PC = World->GetFirstPlayerController();
		const FVector From = PC && PC->GetPawn() ? PC->GetPawn()->GetActorLocation() : FVector::ZeroVector;
		UEWAppearanceComponent* Best = nullptr;
		double BestD = 4000.0 * 4000.0;
		for (TActorIterator<APawn> It(World); It; ++It)
		{
			const UEWFeelingsComponent* F = It->FindComponentByClass<UEWFeelingsComponent>();
			UEWAppearanceComponent* App = It->FindComponentByClass<UEWAppearanceComponent>();
			const double D = FVector::DistSquared(It->GetActorLocation(), From);
			if (F && App && D < BestD && F->SpeakerName.EqualTo(Entry.Speaker))
			{
				Best = App;
				BestD = D;
			}
		}
		if (Best)
		{
			Best->Talk(Entry.Duration * 0.85f);
		}
	}

	if (UEWSubtitleWidget* Shown = EnsureWidget())
	{
		// max ~70 % van de schermbreedte (in Slate-eenheden, dus na DPI-schaal)
		const FVector2D Pixels = UWidgetLayoutLibrary::GetViewportSize(this);
		const float Scale = UWidgetLayoutLibrary::GetViewportScale(this);
		const float Width = Pixels.X > 0.f && Scale > 0.f ? Pixels.X / Scale : 1920.f;
		Shown->ShowLine(Entry.Speaker, Entry.Line, 0.7f * Width);
	}
	World->GetTimerManager().SetTimer(LineTimer, FTimerDelegate::CreateUObject(this, &UEWSubtitleSubsystem::ShowNext), Entry.Duration, false);
}

UEWSubtitleWidget* UEWSubtitleSubsystem::EnsureWidget()
{
	if (Widget && Widget->GetOwningPlayer())
	{
		return Widget;
	}
	Widget = nullptr;

	UWorld* World = GetWorld();
	APlayerController* PC = World ? World->GetFirstPlayerController() : nullptr;
	if (!PC || !PC->IsLocalController())
	{
		return nullptr;
	}
	Widget = CreateWidget<UEWSubtitleWidget>(PC, UEWSubtitleWidget::StaticClass());
	if (!Widget)
	{
		return nullptr;
	}
	// onderin het midden, onder de interactie-prompt (die staat op 82 %)
	Widget->SetAnchorsInViewport(FAnchors(0.5f, 0.955f));
	Widget->SetAlignmentInViewport(FVector2D(0.5f, 1.f));
	Widget->AddToViewport(5);
	return Widget;
}

void UEWSubtitleSubsystem::Deinitialize()
{
	if (UWorld* World = GetWorld())
	{
		World->GetTimerManager().ClearTimer(LineTimer);
	}
	if (Widget)
	{
		Widget->RemoveFromParent();
		Widget = nullptr;
	}
	Queue.Reset();
	Super::Deinitialize();
}

static FAutoConsoleCommandWithWorldAndArgs GEWSayCommand(
	TEXT("ew.Say"),
	TEXT("ew.Say \"<spreker>\" \"<regel>\" [duur] - toont een ondertitel (in de wachtrij)."),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		// de console splitst op spaties; weer samenvoegen en de aanhalingstekens zelf lezen
		const FString Joined = FString::Join(Args, TEXT(" "));
		const TCHAR* Stream = *Joined;
		FString Speaker, Line, DurationText;
		FParse::Token(Stream, Speaker, false);
		FParse::Token(Stream, Line, false);
		FParse::Token(Stream, DurationText, false);
		UEWSubtitleSubsystem* Subtitles = UEWSubtitleSubsystem::Get(World);
		if (!Subtitles || Line.IsEmpty())
		{
			UE_LOG(LogExoworld, Warning, TEXT("ew.Say: geen spelwereld, of geen regel (gebruik: ew.Say \"Naam\" \"Regel\")"));
			return;
		}
		Subtitles->ShowLine(FText::FromString(Speaker), FText::FromString(Line), FCString::Atof(*DurationText));
	}));
