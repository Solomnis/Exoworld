#include "EWFactTrigger.h"
#include "Components/BoxComponent.h"
#include "EWSaveSubsystem.h"
#include "ExoworldCore.h"
#include "GameFramework/Pawn.h"

AEWFactTrigger::AEWFactTrigger()
{
	PrimaryActorTick.bCanEverTick = false;
	Zone = CreateDefaultSubobject<UBoxComponent>(TEXT("Zone"));
	Zone->SetBoxExtent(FVector(300.f, 300.f, 200.f));
	Zone->SetCollisionProfileName(TEXT("Trigger"));
	Zone->SetHiddenInGame(true);
	RootComponent = Zone;
}

void AEWFactTrigger::BeginPlay()
{
	Super::BeginPlay();
	Zone->OnComponentBeginOverlap.AddDynamic(this, &AEWFactTrigger::HandleOverlap);
}

void AEWFactTrigger::HandleOverlap(UPrimitiveComponent*, AActor* Other, UPrimitiveComponent*, int32, bool, const FHitResult&)
{
	const APawn* Pawn = Cast<APawn>(Other);
	if (!Pawn || !Pawn->IsPlayerControlled() || Fact.IsNone())
	{
		return;
	}
	UEWSaveSubsystem* Save = UEWSaveSubsystem::Get(this);
	if (!Save || Save->GetFact(Fact) == Value || (!IfFact.IsNone() && Save->GetFact(IfFact) != IfValue))
	{
		return;
	}
	Save->SetFact(Fact, Value);
	UE_LOG(LogExoworld, Display, TEXT("[EW] feit-zone %s: %s = %d"), *GetName(), *Fact.ToString(), Value);
}
