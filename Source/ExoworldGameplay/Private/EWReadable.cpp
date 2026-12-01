#include "EWReadable.h"

#include "Blueprint/WidgetTree.h"
#include "Components/Border.h"
#include "Components/SizeBox.h"
#include "Components/StaticMeshComponent.h"
#include "Components/TextBlock.h"
#include "Components/VerticalBox.h"
#include "Components/VerticalBoxSlot.h"
#include "EngineUtils.h"
#include "EWConversationData.h"
#include "EWGameplayTags.h"
#include "EWInteractableComponent.h"
#include "EWSaveSubsystem.h"
#include "ExoworldCore.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "InputCoreTypes.h"

// --- Leespaneel ---

TSharedRef<SWidget> UEWReadPanelWidget::RebuildWidget()
{
	if (WidgetTree && !WidgetTree->RootWidget)
	{
		// vaste breedte: dan loopt de tekst netjes terug
		USizeBox* Size = WidgetTree->ConstructWidget<USizeBox>(USizeBox::StaticClass(), TEXT("Size"));
		Size->SetWidthOverride(680.f);
		WidgetTree->RootWidget = Size;

		UBorder* Parchment = WidgetTree->ConstructWidget<UBorder>(UBorder::StaticClass(), TEXT("Parchment"));
		Parchment->SetBrushColor(FLinearColor::FromSRGBColor(FColor(226, 208, 166, 245)));
		Parchment->SetPadding(FMargin(40.f, 30.f, 40.f, 22.f));
		Size->SetContent(Parchment);

		UVerticalBox* Box = WidgetTree->ConstructWidget<UVerticalBox>(UVerticalBox::StaticClass(), TEXT("Box"));
		Parchment->SetContent(Box);

		TitleLabel = WidgetTree->ConstructWidget<UTextBlock>(UTextBlock::StaticClass(), TEXT("Title"));
		FSlateFontInfo TitleFont = TitleLabel->GetFont();
		TitleFont.Size = 26;
		TitleLabel->SetFont(TitleFont);
		TitleLabel->SetColorAndOpacity(FSlateColor(FLinearColor::FromSRGBColor(FColor(70, 30, 14))));
		TitleLabel->SetJustification(ETextJustify::Center);
		TitleLabel->SetAutoWrapText(true);
		if (UVerticalBoxSlot* TitleSlot = Box->AddChildToVerticalBox(TitleLabel))
		{
			TitleSlot->SetHorizontalAlignment(HAlign_Fill);
			TitleSlot->SetPadding(FMargin(0.f, 0.f, 0.f, 18.f));
		}

		BodyLabel = WidgetTree->ConstructWidget<UTextBlock>(UTextBlock::StaticClass(), TEXT("Body"));
		FSlateFontInfo BodyFont = BodyLabel->GetFont();
		BodyFont.Size = 16;
		BodyLabel->SetFont(BodyFont);
		BodyLabel->SetColorAndOpacity(FSlateColor(FLinearColor::FromSRGBColor(FColor(45, 32, 20))));
		BodyLabel->SetAutoWrapText(true);
		if (UVerticalBoxSlot* BodySlot = Box->AddChildToVerticalBox(BodyLabel))
		{
			BodySlot->SetHorizontalAlignment(HAlign_Fill);
		}

		UTextBlock* Hint = WidgetTree->ConstructWidget<UTextBlock>(UTextBlock::StaticClass(), TEXT("Hint"));
		FSlateFontInfo HintFont = Hint->GetFont();
		HintFont.Size = 12;
		Hint->SetFont(HintFont);
		Hint->SetColorAndOpacity(FSlateColor(FLinearColor::FromSRGBColor(FColor(110, 88, 60))));
		Hint->SetText(NSLOCTEXT("Exoworld", "ReadCloseHint", "[E] / [Esc]  Sluiten"));
		if (UVerticalBoxSlot* HintSlot = Box->AddChildToVerticalBox(Hint))
		{
			HintSlot->SetHorizontalAlignment(HAlign_Right);
			HintSlot->SetPadding(FMargin(0.f, 20.f, 0.f, 0.f));
		}
	}
	return Super::RebuildWidget();
}

void UEWReadPanelWidget::SetContent(const FText& Title, const FText& Body)
{
	if (TitleLabel)
	{
		TitleLabel->SetText(Title);
		TitleLabel->SetVisibility(Title.IsEmpty() ? ESlateVisibility::Collapsed : ESlateVisibility::HitTestInvisible);
	}
	if (BodyLabel)
	{
		BodyLabel->SetText(Body);
	}
}

// --- Leesbaar voorwerp ---

TWeakObjectPtr<AEWReadable> AEWReadable::OpenReadable;

AEWReadable::AEWReadable()
{
	// alleen tikken zolang het paneel open is (afstand en Escape)
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.bStartWithTickEnabled = false;
	PrimaryActorTick.TickInterval = 0.f;

	Mesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Mesh"));
	RootComponent = Mesh;

	Interactable = CreateDefaultSubobject<UEWInteractableComponent>(TEXT("Interact"));
	Interactable->SetupAttachment(Mesh);
	Interactable->InteractionType = EWTags::Interaction_Read;
	Interactable->ActionText = NSLOCTEXT("Exoworld", "ReadAction", "Lezen");
	Interactable->InteractionRange = 250.f;
	Interactable->bApproachFromAnySide = true;
}

void AEWReadable::BeginPlay()
{
	Super::BeginPlay();
	ApplyText();
	Interactable->OnInteracted.AddUniqueDynamic(this, &AEWReadable::HandleInteracted);
}

void AEWReadable::EndPlay(const EEndPlayReason::Type EndPlayReason)
{
	Close();
	Super::EndPlay(EndPlayReason);
}

void AEWReadable::ApplyText()
{
	if (!TextKey.IsNone())
	{
		if (const FEWReadableText* Text = FEWConversationData::Get().FindReadable(TextKey))
		{
			if (!Text->Title.IsEmpty())
			{
				Title = Text->Title;
			}
			if (!Text->Body.IsEmpty())
			{
				Body = Text->Body;
			}
			if (!Text->Name.IsEmpty())
			{
				PromptName = Text->Name;
			}
		}
		else
		{
			UE_LOG(LogExoworld, Warning, TEXT("%s: leestekst '%s' niet in %s"), *GetActorNameOrLabel(), *TextKey.ToString(),
				*FEWConversationData::GetFilePath());
		}
	}
	Interactable->ObjectName = PromptName.IsEmpty() ? Title : PromptName;
}

void AEWReadable::HandleInteracted(UEWInteractableComponent* Source, AActor* InteractingActor)
{
	if (IsOpen())
	{
		Close();
	}
	else
	{
		Open(InteractingActor);
	}
}

bool AEWReadable::CloseOpenReadable(const UWorld* World)
{
	AEWReadable* Open = OpenReadable.Get();
	if (Open && Open->GetWorld() == World && Open->IsOpen())
	{
		Open->Close();
		return true;
	}
	return false;
}

void AEWReadable::Open(AActor* InReader)
{
	// een paneel tegelijk
	if (AEWReadable* Previous = OpenReadable.Get(); Previous && Previous != this)
	{
		Previous->Close();
	}

	UE_LOG(LogExoworld, Display, TEXT("Lezen %s: %s\n%s"), *GetActorNameOrLabel(), *Title.ToString(), *Body.ToString());
	if (!FactOnRead.IsNone())
	{
		if (UEWSaveSubsystem* Save = UEWSaveSubsystem::Get(this))
		{
			Save->SetFact(FactOnRead, 1);
		}
	}

	// zonder lezer (testcommando van ver weg): paneel op de eerste speler, zonder afstandscontrole
	APawn* Pawn = Cast<APawn>(InReader);
	APlayerController* PC = Pawn ? Pawn->GetController<APlayerController>() : nullptr;
	if (!PC && GetWorld())
	{
		PC = GetWorld()->GetFirstPlayerController();
	}
	if (!PC || !PC->IsLocalController())
	{
		// geen lokale speler (headless): alleen loggen
		return;
	}

	if (!Panel)
	{
		Panel = CreateWidget<UEWReadPanelWidget>(PC, UEWReadPanelWidget::StaticClass());
		if (!Panel)
		{
			return;
		}
		Panel->SetAnchorsInViewport(FAnchors(0.5f, 0.45f));
		Panel->SetAlignmentInViewport(FVector2D(0.5f, 0.5f));
		Panel->AddToViewport(10);
	}
	Panel->SetContent(Title, Body);
	Panel->SetVisibility(ESlateVisibility::HitTestInvisible);

	Reader = Pawn;
	bCheckDistance = Pawn != nullptr;
	ReaderController = PC;
	OpenReadable = this;
	SetActorTickEnabled(true);
}

void AEWReadable::Close()
{
	if (Panel)
	{
		Panel->RemoveFromParent();
		Panel = nullptr;
	}
	Reader = nullptr;
	ReaderController = nullptr;
	bCheckDistance = false;
	if (OpenReadable.Get() == this)
	{
		OpenReadable = nullptr;
	}
	SetActorTickEnabled(false);
}

void AEWReadable::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	if (!IsOpen())
	{
		SetActorTickEnabled(false);
		return;
	}

	if (bCheckDistance)
	{
		const APawn* Pawn = Reader.Get();
		if (!Pawn || FVector::Dist(Pawn->GetActorLocation(), Interactable->GetComponentLocation()) > CloseDistance)
		{
			Close();
			return;
		}
	}
	// de interactietoets loopt via AEWCharacter::DoInteract (CloseOpenReadable); Escape lezen we hier
	if (const APlayerController* PC = ReaderController.Get(); PC && PC->WasInputKeyJustPressed(EKeys::Escape))
	{
		Close();
	}
}

static FAutoConsoleCommandWithWorldAndArgs GEWTestReadCommand(
	TEXT("ew.TestRead"),
	TEXT("ew.TestRead [naam-deel] - opent het dichtstbijzijnde AEWReadable (waarvan naam/label/TextKey/titel het deel bevat)."),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		if (!World)
		{
			return;
		}
		const APlayerController* PC = World->GetFirstPlayerController();
		APawn* Pawn = PC ? PC->GetPawn() : nullptr;
		const FString Part = Args.Num() > 0 ? Args[0] : FString();

		AEWReadable* Best = nullptr;
		double BestDist = TNumericLimits<double>::Max();
		for (TActorIterator<AEWReadable> It(World); It; ++It)
		{
			AEWReadable* Candidate = *It;
			if (!Part.IsEmpty() && !Candidate->GetActorNameOrLabel().Contains(Part) && !Candidate->GetName().Contains(Part)
				&& !Candidate->TextKey.ToString().Contains(Part) && !Candidate->Title.ToString().Contains(Part))
			{
				continue;
			}
			const double Dist = Pawn ? FVector::DistSquared(Pawn->GetActorLocation(), Candidate->GetActorLocation()) : 0.0;
			if (!Best || Dist < BestDist)
			{
				Best = Candidate;
				BestDist = Dist;
			}
			if (!Pawn)
			{
				break;   // geen speler: de eerste passende
			}
		}
		if (!Best)
		{
			UE_LOG(LogExoworld, Warning, TEXT("ew.TestRead: geen AEWReadable gevonden met '%s'"), *Part);
			return;
		}
		UE_LOG(LogExoworld, Display, TEXT("ew.TestRead: %s (%.0f m van de speler)"), *Best->GetActorNameOrLabel(),
			Pawn ? FMath::Sqrt(BestDist) / 100.0 : 0.0);
		// staat de speler ver weg, dan niet als lezer doorgeven (anders sluit het paneel meteen door de afstand);
		// het paneel blijft dan open tot E/Escape
		Best->Open(Pawn && FMath::Sqrt(BestDist) <= Best->CloseDistance ? Pawn : nullptr);
	}));
