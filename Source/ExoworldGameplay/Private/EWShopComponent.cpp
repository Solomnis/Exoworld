#include "EWShopComponent.h"

#include "Dom/JsonObject.h"
#include "EWCharacter.h"
#include "EWEconomySubsystem.h"
#include "EWFeelingsComponent.h"
#include "EWGameplayTags.h"
#include "EWHeldPropComponent.h"
#include "TimerManager.h"
#include "Engine/StaticMesh.h"
#include "EWInteractableComponent.h"
#include "EWInventoryComponent.h"
#include "EWItemDefinition.h"
#include "EWSubtitleSubsystem.h"
#include "EWTalkComponent.h"
#include "Engine/World.h"
#include "ExoworldCore.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "UObject/UObjectIterator.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"

#define LOCTEXT_NAMESPACE "Exoworld"

namespace EWShop
{
	static const TCHAR* ItemDir = TEXT("/Game/Exoworld/Shared/Data/Items/");

	static TSharedPtr<FJsonObject> Table()
	{
		static TSharedPtr<FJsonObject> Cached;
		static bool bLoaded = false;
		if (!bLoaded)
		{
			bLoaded = true;
			FString Text;
			if (FFileHelper::LoadFileToString(Text, *(FPaths::ProjectConfigDir() / TEXT("EWWinkels.json"))))
			{
				FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), Cached);
			}
		}
		return Cached;
	}

	static UEWItemDefinition* LoadItem(const FString& Name)
	{
		const FString Path = FString(ItemDir) + Name + TEXT(".") + Name;
		return LoadObject<UEWItemDefinition>(nullptr, *Path);
	}

	static UEWItemDefinition* Coin() { return LoadItem(TEXT("DA_Item_Stuiver")); }
}

UEWShopComponent::UEWShopComponent()
{
	PrimaryComponentTick.bCanEverTick = true;
	PrimaryComponentTick.TickInterval = 1.f;
}

void UEWShopComponent::AttachIfVendor(AActor* Owner, const FText& Speaker)
{
	const TSharedPtr<FJsonObject> T = EWShop::Table();
	const TSharedPtr<FJsonObject>* Row = nullptr;
	if (!Owner || !T.IsValid() || !T->TryGetObjectField(Speaker.ToString(), Row) || !Row)
	{
		return;
	}
	UEWShopComponent* Shop = NewObject<UEWShopComponent>(Owner, TEXT("Shop"));
	Shop->Speaker = Speaker;
	Shop->Good = (*Row)->GetStringField(TEXT("waar"));
	Shop->ItemAsset = (*Row)->GetStringField(TEXT("item"));
	Shop->Price = FMath::Max(1, (int32)(*Row)->GetNumberField(TEXT("prijs")));
	(*Row)->TryGetStringField(TEXT("economie"), Shop->EconomyGood);
	Owner->AddInstanceComponent(Shop);
	Shop->RegisterComponent();
	// aangemaakt tijdens BeginPlay van de eigenaar: de engine roept BeginPlay dan niet meer aan voor deze component
	if (!Shop->HasBegunPlay() && Owner->HasActorBegunPlay() == false && Owner->GetWorld() && Owner->GetWorld()->IsGameWorld())
	{
		Shop->BeginPlay();
		Shop->RegisterComponentTickFunctions(true);       // idem de tick (zet de koopknop aan tijdens "Verkopen")
	}
	const UEWEconomySubsystem* EcoLog = Owner->GetWorld() ? Owner->GetWorld()->GetSubsystem<UEWEconomySubsystem>() : nullptr;
	UE_LOG(LogExoworld, Display, TEXT("[EW] winkel: %s verkoopt %s voor %s"), *Speaker.ToString(), *Shop->Good,
		EcoLog ? *EcoLog->CoinText(Shop->Price) : *FString::Printf(TEXT("%d stuiver"), Shop->Price));
}

void UEWShopComponent::BeginPlay()
{
	Super::BeginPlay();
	AActor* Owner = GetOwner();
	Interactable = NewObject<UEWInteractableComponent>(Owner, TEXT("ShopInteract"));
	Interactable->InteractionType = EWTags::Interaction_Talk;
	Interactable->ObjectName = Speaker;
	// munt van de streek (2026-12-03, roadmap 2.9): stuiver in Hattem, shahi in karavaanland
	const UEWEconomySubsystem* EcoNames = GetWorld() ? GetWorld()->GetSubsystem<UEWEconomySubsystem>() : nullptr;
	const FString PriceText = EcoNames ? EcoNames->CoinText(Price) : FString::Printf(TEXT("%d stuiver"), Price);
	Interactable->ActionText = FText::Format(LOCTEXT("ShopBuy", "Kopen: {0} ({1})"), FText::FromString(Good), FText::FromString(PriceText));
	Interactable->InteractionRange = 260.f;
	Interactable->bApproachFromAnySide = true;
	Interactable->bEnabled = true;                         // (de tick zet hem uit buiten "Verkopen")
	Interactable->SetupAttachment(Owner->GetRootComponent());
	Interactable->SetRelativeLocation(FVector(0.f, 0.f, 40.f));
	Owner->AddInstanceComponent(Interactable);
	Interactable->RegisterComponent();
	Interactable->OnInteracted.AddUniqueDynamic(this, &UEWShopComponent::HandleInteracted);
}

void UEWShopComponent::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
	Super::TickComponent(DeltaTime, TickType, ThisTickFunction);
	// alleen kopen terwijl de kramer aan zijn kraam staat
	const UEWFeelingsComponent* F = GetOwner()->FindComponentByClass<UEWFeelingsComponent>();
	if (Interactable)
	{
		Interactable->bEnabled = F && F->GetCurrentActivity() == FName(TEXT("Verkopen"));
	}
}

void UEWShopComponent::HandleInteracted(UEWInteractableComponent* InInteractable, AActor* InteractingActor)
{
	BuyFor(InteractingActor);
}

void UEWShopComponent::BuyFor(AActor* InteractingActor)
{
	const AEWCharacter* Buyer = Cast<AEWCharacter>(InteractingActor);
	UEWInventoryComponent* Inv = Buyer ? Buyer->GetInventory() : nullptr;
	UEWItemDefinition* Coin = EWShop::Coin();
	UEWItemDefinition* Item = EWShop::LoadItem(ItemAsset);
	if (!Inv || !Coin || !Item)
	{
		UE_LOG(LogExoworld, Warning, TEXT("[EW] winkel %s: geen inventaris/stuiver/voorwerp (%s)"), *Speaker.ToString(), *ItemAsset);
		return;
	}
	if (UEWTalkComponent* Talk = GetOwner()->FindComponentByClass<UEWTalkComponent>())
	{
		Talk->FaceFor(InteractingActor, 5.f);
	}
	FText Line;
	UEWFeelingsComponent* F = GetOwner()->FindComponentByClass<UEWFeelingsComponent>();
	if (!F || F->GetCurrentActivity() != FName(TEXT("Verkopen")))
	{
		UE_LOG(LogExoworld, Display, TEXT("[EW] winkel %s: verkoopt nu niet (%s)"), *Speaker.ToString(), F ? *F->GetCurrentActivity().ToString() : TEXT("-"));
		if (UEWSubtitleSubsystem* Subtitles = UEWSubtitleSubsystem::Get(this))
		{
			Subtitles->ShowLine(Speaker, LOCTEXT("ShopClosed", "Ik verkoop nu niet. Kom op marktdag naar de kraam."));
		}
		return;
	}
	UEWEconomySubsystem* Eco = GetWorld() ? GetWorld()->GetSubsystem<UEWEconomySubsystem>() : nullptr;
	const bool bBread = EconomyGood == TEXT("brood");
	const int32 Cost = (bBread && Eco) ? Eco->GetBreadPrice() : Price;
	if (bBread && Eco && Eco->GetStock(FName(TEXT("brood"))) <= 0)
	{
		Line = LOCTEXT("ShopEmpty", "Het brood is op. Kom morgen terug.");
	}
	else if (Inv->CountItem(Coin) < Cost)
	{
		Line = LOCTEXT("ShopPoor", "Daar hebt gij niet genoeg geld voor.");
	}
	else if (Inv->AddItem(Item, 1) > 0)
	{
		Line = LOCTEXT("ShopFull", "Gij kunt niets meer dragen.");
	}
	else
	{
		// precies wat de speler betaalt gaat naar de beurs van de verkoper (2026-11-30: het geld verdween)
		const int32 SellerBefore = F->GetCoins();
		Inv->RemoveItem(Coin, Cost);
		F->ReceiveCoins(Cost);
		if (bBread && Eco)
		{
			Eco->TakeBread();
		}
		Line = FText::Format(LOCTEXT("ShopSold", "Alstublieft, {0}. Dat is {1}."), FText::FromString(Good.ToLower()),
			FText::FromString(Eco ? Eco->CoinText(Cost) : FString::Printf(TEXT("%d stuiver"), Cost)));
		UE_LOG(LogExoworld, Display, TEXT("[EW] speler koopt %s bij %s voor %s (over: %d; verkoper %d -> %d)"), *Good, *Speaker.ToString(), Eco ? *Eco->CoinText(Cost) : *FString::Printf(TEXT("%d stuiver"), Cost),
			Inv->CountItem(Coin), SellerBefore, F->GetCoins());
		// de waar even in de hand (2026-11-28, verfijnen "kopen zichtbaar"): 4 s in de linkerhand, dan weer weg
		if (UStaticMesh* Mesh = Item->WorldMesh.LoadSynchronous())
		{
			AActor* BuyerActor = InteractingActor;
			UEWHeldPropComponent* Prop = BuyerActor->FindComponentByClass<UEWHeldPropComponent>();
			if (!Prop)
			{
				Prop = NewObject<UEWHeldPropComponent>(BuyerActor, TEXT("Gekocht"));
				Prop->RegisterComponent();
			}
			Prop->Hold(Mesh, TEXT("hand_l"), NAME_None, FTransform(FQuat::Identity, FVector::ZeroVector, Item->WorldScale));
			FTimerHandle T;
			TWeakObjectPtr<UEWHeldPropComponent> Weak(Prop);
			GetWorld()->GetTimerManager().SetTimer(T, FTimerDelegate::CreateLambda([Weak]() { if (Weak.IsValid()) { Weak->Release(); } }), 4.f, false);
		}
	}
	UE_LOG(LogExoworld, Display, TEXT("[EW] winkel %s zegt: %s"), *Speaker.ToString(), *Line.ToString());
	if (UEWSubtitleSubsystem* Subtitles = UEWSubtitleSubsystem::Get(this))
	{
		Subtitles->ShowLine(Speaker, Line);
	}
}

// ew.Koop <kramer>: koop bij de kramer met precies deze rolnaam (zelfde code als [E] Kopen; voor tests)
static FAutoConsoleCommandWithWorldAndArgs GEWKoopCommand(
	TEXT("ew.Koop"),
	TEXT("ew.Koop <kramer> - koop bij de kramer met deze rolnaam (Bakker, Kaasboer, ...), zoals met [E] Kopen."),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		APlayerController* PC = World ? World->GetFirstPlayerController() : nullptr;
		if (!PC || !PC->GetPawn() || Args.Num() == 0)
		{
			return;
		}
		for (TObjectIterator<UEWShopComponent> It; It; ++It)
		{
			if (It->GetWorld() == World && It->Speaker.ToString().Equals(Args[0], ESearchCase::CaseSensitive))
			{
				It->BuyFor(PC->GetPawn());
				return;
			}
		}
		UE_LOG(LogExoworld, Warning, TEXT("[EW] ew.Koop: geen kramer '%s'"), *Args[0]);
	}));

// ew.Geld <n>: geef de speler n stuivers (testen; later verdienen/vinden)
static FAutoConsoleCommandWithWorldAndArgs GEWGeldCommand(
	TEXT("ew.Geld"),
	TEXT("ew.Geld <n> - geef de speler n stuivers (DA_Item_Stuiver); negatief = afpakken."),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		APlayerController* PC = World ? World->GetFirstPlayerController() : nullptr;
		AEWCharacter* C = PC ? Cast<AEWCharacter>(PC->GetPawn()) : nullptr;
		UEWItemDefinition* Coin = EWShop::Coin();
		if (C && C->GetInventory() && Coin)
		{
			const int32 N = Args.Num() ? FCString::Atoi(*Args[0]) : 10;
			if (N >= 0)
			{
				C->GetInventory()->AddItem(Coin, N);
			}
			else                                         // negatief: uitgeven (om "te weinig geld" te testen)
			{
				C->GetInventory()->RemoveItem(Coin, FMath::Min(-N, C->GetInventory()->CountItem(Coin)));
			}
			UE_LOG(LogExoworld, Display, TEXT("[EW] Geld: %d stuivers, totaal %d"), N, C->GetInventory()->CountItem(Coin));
		}
	}));

#undef LOCTEXT_NAMESPACE
