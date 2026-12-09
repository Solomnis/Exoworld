#include "EWFerryCrossing.h"
#include "Components/StaticMeshComponent.h"
#include "EngineUtils.h"
#include "EWGameplayTags.h"
#include "EWInteractableComponent.h"
#include "EWSaveSubsystem.h"
#include "EWSubtitleSubsystem.h"
#include "ExoworldCore.h"
#include "GameFramework/Character.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "Kismet/GameplayStatics.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "UObject/ConstructorHelpers.h"

#define LOCTEXT_NAMESPACE "EWFerry"

namespace
{
	const FName FactTouw(TEXT("HQ01.Touw"));
	const FName FactOver(TEXT("HQ01.Overgestoken"));
	const FName FactGrip(TEXT("HQ01.TouwVastgehouden"));
	const FName FactZelf(TEXT("HQ01.ZelfGeroeid"));
	const FName FactEerlijk(TEXT("HQ01.Eerlijk"));      // 1 = eerlijk gepraat, 2 = weggekeken
	constexpr float OfferAfter = 12.f;      // geen slag: Berend biedt aan
	constexpr float TakeOverAfter = 25.f;   // geen slag: Berend neemt over (nooit vast)
	const FVector RiderOffset(-120.f, 40.f, 120.f);    // achterin, naast het touw
	const FVector BerendOffset(150.f, -40.f, 120.f);   // voorin aan de riemen
}

AEWFerryCrossing::AEWFerryCrossing()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.bStartWithTickEnabled = false;

	Boat = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Boat"));
	RootComponent = Boat;
	static ConstructorHelpers::FObjectFinder<UStaticMesh> Cube(TEXT("/Engine/BasicShapes/Cube.Cube"));
	if (Cube.Succeeded())
	{
		Boat->SetStaticMesh(Cube.Object);
	}
	Boat->SetRelativeScale3D(FVector(7.f, 2.4f, 0.5f));   // blokvorm 7 x 2,4 m; lengte langs +X (vaarrichting)
	Boat->SetCollisionProfileName(TEXT("BlockAll"));

	// --- beeld (v1.0): herkenbare schuit van simpele vormen; romp = Boat (bovenkant op +25 cm) ---
	static ConstructorHelpers::FObjectFinder<UStaticMesh> Cyl(TEXT("/Engine/BasicShapes/Cylinder.Cylinder"));
	static ConstructorHelpers::FObjectFinder<UStaticMesh> Sphere(TEXT("/Engine/BasicShapes/Sphere.Sphere"));
	static ConstructorHelpers::FObjectFinder<UMaterialInterface> ShapeMat(TEXT("/Engine/BasicShapes/BasicShapeMaterial.BasicShapeMaterial"));
	ShapeMaterial = ShapeMat.Succeeded() ? ShapeMat.Object : nullptr;
	UStaticMesh* CubeM = Cube.Succeeded() ? Cube.Object : nullptr;
	UStaticMesh* CylM = Cyl.Succeeded() ? Cyl.Object : nullptr;
	const FLinearColor Hout(0.20f, 0.11f, 0.05f), Rand(0.12f, 0.07f, 0.03f), Licht(0.45f, 0.30f, 0.15f), Hennep(0.55f, 0.45f, 0.25f);
	AddPart(TEXT("BoordL"), CubeM, Boat, FVector(0.f, -118.f, 45.f), FVector(7.f, 0.08f, 0.4f), FRotator::ZeroRotator, Rand);
	AddPart(TEXT("BoordR"), CubeM, Boat, FVector(0.f, 118.f, 45.f), FVector(7.f, 0.08f, 0.4f), FRotator::ZeroRotator, Rand);
	AddPart(TEXT("Boeg"), CubeM, Boat, FVector(348.f, 0.f, 50.f), FVector(0.1f, 2.4f, 0.5f), FRotator::ZeroRotator, Rand);
	AddPart(TEXT("Spiegel"), CubeM, Boat, FVector(-348.f, 0.f, 45.f), FVector(0.1f, 2.4f, 0.4f), FRotator::ZeroRotator, Rand);
	AddPart(TEXT("Bank"), CubeM, Boat, FVector(60.f, 0.f, 50.f), FVector(0.35f, 2.3f, 0.08f), FRotator::ZeroRotator, Licht);
	AddPart(TEXT("Boegpaal"), CubeM, Boat, FVector(320.f, 0.f, 70.f), FVector(0.14f, 0.14f, 0.7f), FRotator::ZeroRotator, Rand);
	AddPart(TEXT("RolTouw"), CylM, Boat, FVector(-170.f, 45.f, 34.f), FVector(0.6f, 0.6f, 0.16f), FRotator::ZeroRotator, Hennep);
	AddPart(TEXT("TouwLijn"), CylM, Boat, FVector(75.f, 22.f, 52.f), FVector(0.04f, 0.04f, 4.9f), FRotator(90.f, 0.f, 0.f), Hennep);
	OarPivotL = CreateDefaultSubobject<USceneComponent>(TEXT("OarPivotL"));
	OarPivotR = CreateDefaultSubobject<USceneComponent>(TEXT("OarPivotR"));
	for (int32 Side = 0; Side < 2; ++Side)
	{
		USceneComponent* Pivot = Side == 0 ? OarPivotL.Get() : OarPivotR.Get();
		const float Sgn = Side == 0 ? -1.f : 1.f;
		Pivot->SetupAttachment(Boat);
		Pivot->SetUsingAbsoluteScale(true);
		Pivot->SetUsingAbsoluteRotation(true);   // richting zet AnimateVisuals in wereldruimte
		Pivot->SetRelativeLocation(FVector(20.f / 7.f, Sgn * 125.f / 2.4f, 62.f / 0.5f));   // dol op het boord
		AddPart(Side == 0 ? TEXT("RiemL") : TEXT("RiemR"), CylM, Pivot, FVector(0.f, Sgn * 90.f, 0.f), FVector(0.07f, 0.07f, 3.2f), FRotator(0.f, 0.f, 90.f), Licht);
		AddPart(Side == 0 ? TEXT("BladL") : TEXT("BladR"), CubeM, Pivot, FVector(0.f, Sgn * 230.f, 0.f), FVector(0.22f, 0.6f, 0.03f), FRotator::ZeroRotator, Licht);
	}
	WaveMesh = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Golf"));
	WaveMesh->SetupAttachment(Boat);
	WaveMesh->SetUsingAbsoluteLocation(true);
	WaveMesh->SetUsingAbsoluteRotation(true);
	WaveMesh->SetUsingAbsoluteScale(true);
	if (Sphere.Succeeded())
	{
		WaveMesh->SetStaticMesh(Sphere.Object);
	}
	WaveMesh->SetRelativeScale3D(FVector(28.f, 9.f, 2.6f));   // langgerekte rug van water, 28 x 9 m, 1,3 m boven het water
	WaveMesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	WaveMesh->SetCastShadow(false);
	WaveMesh->SetHiddenInGame(true);

	Board = CreateDefaultSubobject<UEWInteractableComponent>(TEXT("Board"));
	Board->SetupAttachment(Boat);
	Board->SetAbsolute(false, false, true);
	Board->InteractionType = EWTags::Interaction_Use;
	Board->ActionText = LOCTEXT("Board", "Zelf roeien");
	Board->ObjectName = LOCTEXT("Boat", "Veerschuit");
	Board->InteractionRange = 400.f;
	Board->SetRelativeLocation(FVector(-40.f, 0.f, 120.f));

	Grip = CreateDefaultSubobject<UEWInteractableComponent>(TEXT("Grip"));
	Grip->SetupAttachment(Boat);
	Grip->SetAbsolute(false, false, true);
	Grip->InteractionType = EWTags::Interaction_Use;
	Grip->ActionText = LOCTEXT("Grip", "Vasthouden");
	Grip->ObjectName = LOCTEXT("Rope", "Touw");
	Grip->InteractionRange = 400.f;
	Grip->bEnabled = false;
	Grip->SetRelativeLocation(FVector(-10.f, 20.f, 160.f));

	BoardBerend = CreateDefaultSubobject<UEWInteractableComponent>(TEXT("BoardBerend"));
	BoardBerend->SetupAttachment(Boat);
	BoardBerend->SetAbsolute(false, false, true);
	BoardBerend->InteractionType = EWTags::Interaction_Use;
	BoardBerend->ActionText = LOCTEXT("BoardBerend", "Laten roeien");
	BoardBerend->ObjectName = LOCTEXT("Berend", "Berend");
	BoardBerend->InteractionRange = 400.f;
	BoardBerend->SetRelativeLocation(FVector(25.f, -10.f, 120.f));   // voorin, bij Berends plek

	Row = CreateDefaultSubobject<UEWInteractableComponent>(TEXT("Row"));
	Row->SetupAttachment(Boat);
	Row->SetAbsolute(false, false, true);
	Row->InteractionType = EWTags::Interaction_Use;
	Row->ActionText = LOCTEXT("Row", "Roeien");
	Row->ObjectName = LOCTEXT("Oars", "Riemen");
	Row->InteractionRange = 400.f;
	Row->bEnabled = false;
	Row->SetRelativeLocation(FVector(10.f, 0.f, 150.f));

	Honest = CreateDefaultSubobject<UEWInteractableComponent>(TEXT("Honest"));
	Honest->SetupAttachment(Boat);
	Honest->SetAbsolute(false, false, true);
	Honest->InteractionType = EWTags::Interaction_Use;
	Honest->ActionText = LOCTEXT("Honest", "Eerlijk praten");
	Honest->ObjectName = LOCTEXT("BerendTalk", "Berend");
	Honest->InteractionRange = 400.f;
	Honest->bEnabled = false;
	Honest->SetRelativeLocation(FVector(30.f, -15.f, 170.f));

	LookAway = CreateDefaultSubobject<UEWInteractableComponent>(TEXT("LookAway"));
	LookAway->SetupAttachment(Boat);
	LookAway->SetAbsolute(false, false, true);
	LookAway->InteractionType = EWTags::Interaction_Use;
	LookAway->ActionText = LOCTEXT("LookAway", "Wegkijken");
	LookAway->ObjectName = LOCTEXT("Water", "Water");
	LookAway->InteractionRange = 400.f;
	LookAway->bEnabled = false;
	LookAway->SetRelativeLocation(FVector(-20.f, 60.f, 90.f));   // over de rand, naar het water
}

UStaticMeshComponent* AEWFerryCrossing::AddPart(const TCHAR* Name, UStaticMesh* Mesh, USceneComponent* Parent, const FVector& OffsetCm,
                                                const FVector& SizeM, const FRotator& Rot, const FLinearColor& Color)
{
	UStaticMeshComponent* C = CreateDefaultSubobject<UStaticMeshComponent>(Name);
	C->SetupAttachment(Parent);
	if (Mesh)
	{
		C->SetStaticMesh(Mesh);
	}
	// maat in meters ongeacht de (niet-uniforme) schaal van de romp; plaats in cm vanaf het midden van de ouder
	const FVector PS = Parent == Boat ? Boat->GetRelativeScale3D() : FVector::OneVector;
	C->SetUsingAbsoluteScale(true);
	C->SetRelativeScale3D(SizeM);
	C->SetRelativeLocation(OffsetCm / PS);
	C->SetRelativeRotation(Rot);
	C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Parts.Add(C);
	PartColors.Add(Color);
	return C;
}

void AEWFerryCrossing::AnimateVisuals(float DeltaSeconds)
{
	// riemen: Berend roeit gelijkmatig; de speler per slag (een haal van 1,4 s na elke "Roeien")
	const bool bRowing = Phase == EPhase::Out || Phase == EPhase::Back;
	float Swing = 0.f, Lift = 0.f;
	if (bRowing && !bPlayerRowing)
	{
		OarTime += DeltaSeconds;
		Swing = 28.f * FMath::Sin(OarTime * 2.4f);
		Lift = 10.f * FMath::Cos(OarTime * 2.4f);
	}
	else if (bRowing && SinceStroke < 1.4f)
	{
		const float A = SinceStroke / 1.4f * UE_TWO_PI;
		Swing = 30.f * FMath::Sin(A);
		Lift = 10.f * FMath::Cos(A);
	}
	// richting van elke riem expliciet (lokaal: zwaai om Z, blad schuin omlaag); de pivot-Y wijst langs de riem
	const FRotator BoatRot(0.f, GetActorRotation().Yaw, 0.f);
	for (int32 Side = 0; Side < 2; ++Side)
	{
		const float Sgn = Side == 0 ? -1.f : 1.f;
		const float Tilt = FMath::DegreesToRadians(18.f + Lift);
		const float Sw = FMath::DegreesToRadians(Swing);
		const FVector Local(FMath::Sin(Sw) * FMath::Cos(Tilt), Sgn * FMath::Cos(Sw) * FMath::Cos(Tilt), -FMath::Sin(Tilt));
		const FVector AlongY = BoatRot.RotateVector(Local) * Sgn;   // onderdelen liggen langs Sgn*Y van de pivot
		(Side == 0 ? OarPivotL : OarPivotR)->SetWorldRotation(FRotationMatrix::MakeFromYZ(AlongY, FVector::UpVector).Rotator());
	}

	// de golf: een rug van water rolt in GripWindow s van rechts onder de schuit door en tilt hem op (de kam blijft onder
	// de romp); elke nieuwe kans opnieuw
	const bool bWave = Phase == EPhase::Wave;
	WaveMesh->SetHiddenInGame(!bWave);
	Heave = 0.f;
	if (bWave)
	{
		const float T = FMath::Clamp(PhaseTime / GripWindow, 0.f, 1.f);
		const float Crest = 110.f * FMath::Sin(FMath::Min(T * 2.f, 1.f) * UE_HALF_PI);   // kam tot 1,1 m boven het water
		const float Dy = FMath::Lerp(2200.f, -1600.f, T);                                 // dwars op de vaarrichting
		Heave = Crest * FMath::Exp(-FMath::Square(Dy / 450.f));
		const float WaterZ = Home.Z - 15.f;
		const FVector P = Home + GetActorForwardVector() * Travelled + GetActorRightVector() * Dy
		                + FVector(0.f, 0.f, WaterZ - Home.Z + Crest - 130.f);               // bol 2,6 m hoog: top = water + kam
		WaveMesh->SetWorldLocationAndRotation(P, FRotator(0.f, GetActorRotation().Yaw, 0.f));
	}
}

void AEWFerryCrossing::BeginPlay()
{
	Super::BeginPlay();
	Home = GetActorLocation();
	if (ShapeMaterial)
	{
		const FLinearColor Water(0.05f, 0.08f, 0.07f);
		auto Paint = [this](UStaticMeshComponent* C, const FLinearColor& Col)
		{
			if (UMaterialInstanceDynamic* M = UMaterialInstanceDynamic::Create(ShapeMaterial, this))
			{
				M->SetVectorParameterValue(TEXT("Color"), Col);
				C->SetMaterial(0, M);
			}
		};
		Paint(Boat, FLinearColor(0.20f, 0.11f, 0.05f));
		for (int32 i = 0; i < Parts.Num() && i < PartColors.Num(); ++i)
		{
			Paint(Parts[i], PartColors[i]);
		}
		Paint(WaveMesh, Water);
	}
	AnimateVisuals(0.f);   // riemen in rust langs de schuit leggen
	Board->OnInteracted.AddDynamic(this, &AEWFerryCrossing::HandleBoard);
	Grip->OnInteracted.AddDynamic(this, &AEWFerryCrossing::HandleGrip);
	BoardBerend->OnInteracted.AddDynamic(this, &AEWFerryCrossing::HandleBoardBerend);
	Row->OnInteracted.AddDynamic(this, &AEWFerryCrossing::HandleRow);
	Honest->OnInteracted.AddDynamic(this, &AEWFerryCrossing::HandleHonest);
	LookAway->OnInteracted.AddDynamic(this, &AEWFerryCrossing::HandleLookAway);
	for (TActorIterator<AActor> It(GetWorld()); It; ++It)
	{
		if (It->ActorHasTag(TEXT("Berend")))
		{
			Berend = *It;
			break;
		}
	}
	if (UEWSaveSubsystem* Save = UEWSaveSubsystem::Get(this))
	{
		Save->OnFactChanged.AddWeakLambda(this, [this](FName, int32) { UpdateBoardPrompt(); });
	}
	UpdateBoardPrompt();
}

void AEWFerryCrossing::UpdateBoardPrompt() const
{
	const UEWSaveSubsystem* Save = UEWSaveSubsystem::Get(this);
	Board->bEnabled = Phase == EPhase::Idle && Save && Save->GetFact(FactTouw) == 1 && Save->GetFact(FactOver) == 0;
	// tijdens het zelf roeien: dezelfde knop bij Berend = het roeien aan hem overgeven
	// (niet tijdens het gesprek: dan is E bij Berend "Eerlijk praten", speeltest 2026-12-09)
	const bool bHandOver = Phase == EPhase::Out && bPlayerRowing && TalkState != ETalk::Open;
	BoardBerend->bEnabled = Board->bEnabled || bHandOver;
	BoardBerend->ActionText = bHandOver ? LOCTEXT("HandOver", "Overgeven") : LOCTEXT("BoardBerend", "Laten roeien");
}

void AEWFerryCrossing::Say(const TCHAR* Speaker, const TCHAR* Line, float Duration, bool bInterrupt)
{
	if (UEWSubtitleSubsystem* Subs = UEWSubtitleSubsystem::Get(this))
	{
		Subs->ShowLine(FText::FromString(Speaker), FText::FromString(Line), Duration, bInterrupt);
	}
}

void AEWFerryCrossing::HandleBoard(UEWInteractableComponent*, AActor* ByActor)
{
	StartCrossing(ByActor, true);
}

void AEWFerryCrossing::HandleBoardBerend(UEWInteractableComponent*, AActor* ByActor)
{
	if (Phase == EPhase::Out && bPlayerRowing)
	{
		TakeOverRowing();
		return;
	}
	StartCrossing(ByActor, false);
}

void AEWFerryCrossing::HandleRow(UEWInteractableComponent*, AActor*)
{
	RowStroke();
}

void AEWFerryCrossing::HandleHonest(UEWInteractableComponent*, AActor*)
{
	ChooseTalk(true);
}

void AEWFerryCrossing::HandleLookAway(UEWInteractableComponent*, AActor*)
{
	ChooseTalk(false);
}

void AEWFerryCrossing::SetTalkOpen(bool bOpen)
{
	Honest->bEnabled = bOpen;
	LookAway->bEnabled = bOpen;
	// zolang Berend praat rust het roeien: anders pakt E altijd "Roeien" en ziet de speler de keuze niet (speeltest
	// met echte toetsen 2026-12-09); de schuit glijdt uit naar het doel van de laatste slag
	Row->bEnabled = !bOpen && Phase == EPhase::Out && bPlayerRowing;
	UpdateBoardPrompt();
	if (!bOpen)
	{
		SinceStroke = 0.f;
	}
}

void AEWFerryCrossing::ChooseTalk(bool bHonest)
{
	if (TalkState != ETalk::Open)
	{
		return;
	}
	TalkState = ETalk::Done;
	SetTalkOpen(false);
	if (UEWSaveSubsystem* Save = UEWSaveSubsystem::Get(this))
	{
		Save->SetFact(FactEerlijk, bHonest ? 1 : 2);
	}
	// SCRIPT S-HQ01-3 (zinnen ❓, kort gehouden): eerlijk = Hamani zegt het; wegkijken = hij kijkt naar het water
	Say(bHonest ? TEXT("Hamani") : TEXT("Berend"),
	    bHonest ? TEXT("De kramer zegt dat ik het veer overneem. Ik ben geen veerman, Berend. Ik weet niet of ik blijf.")
	            : TEXT("... Kijk maar naar het water. Het water zegt ook niks."), 5.f);
	if (bHonest)
	{
		// Berend antwoordt na Hamani (zelfde ondertitelrij)
		Say(TEXT("Berend"), TEXT("Dat was ik ook niet. Eerst het touw. Daarna praten wij verder."), 5.f, false);
	}
	UE_LOG(LogExoworld, Display, TEXT("[EW] veer: gesprek gekozen: %s"), bHonest ? TEXT("eerlijk praten") : TEXT("wegkijken"));
}

void AEWFerryCrossing::RowStroke()
{
	if (Phase != EPhase::Out || !bPlayerRowing)
	{
		return;
	}
	++Strokes;
	SinceStroke = 0.f;
	RowTarget = FMath::Min(FMath::Max(RowTarget, Travelled) + StrokeDistance, OutDistance);
	if (Strokes == 1)
	{
		Say(TEXT("Berend"), TEXT("Rustig. Lang trekken, niet hard. Zo."));
	}
	else if (Strokes == 5)
	{
		Say(TEXT("Berend"), TEXT("Je hebt het eerder gedaan, hè?"));
	}
	UE_LOG(LogExoworld, Display, TEXT("[EW] veer: roeislag %d (%.0f m van %.0f)"), Strokes, RowTarget / 100.f, OutDistance / 100.f);
}

void AEWFerryCrossing::TakeOverRowing()
{
	bPlayerRowing = false;
	Row->bEnabled = false;
	UpdateBoardPrompt();
	Say(TEXT("Berend"), TEXT("Geef maar hier. Ik roei wel."));
	UE_LOG(LogExoworld, Display, TEXT("[EW] veer: Berend neemt het roeien over (na %d slagen)"), Strokes);
}

void AEWFerryCrossing::HandleGrip(UEWInteractableComponent*, AActor*)
{
	TryGrip();
}

void AEWFerryCrossing::StartCrossing(AActor* Player, bool bPlayerRows)
{
	const UEWSaveSubsystem* Save = UEWSaveSubsystem::Get(this);
	if (Phase != EPhase::Idle || !Player || !Save || Save->GetFact(FactTouw) != 1 || Save->GetFact(FactOver) != 0)
	{
		return;
	}
	Rider = Player;
	if (const APawn* Pawn = Cast<APawn>(Player))
	{
		if (APlayerController* PC = Cast<APlayerController>(Pawn->GetController()))
		{
			PC->SetIgnoreMoveInput(true);
			// instappen = gaan zitten met de blik de vaarrichting op: riemen, Berend en touw in beeld (speeltest met echte
			// toetsen 2026-12-09: de camera bleef dwars kijken en "Roeien" kreeg nooit focus, 0 slagen met 14 x E)
			PC->SetControlRotation(FRotator(-12.f, GetActorRotation().Yaw, 0.f));
		}
	}
	Player->SetActorRotation(FRotator(0.f, GetActorRotation().Yaw, 0.f));
	Travelled = 0.f;
	Misses = 0;
	Strokes = 0;
	RowTarget = 0.f;
	SinceStroke = 0.f;
	bOffered = false;
	bPlayerRowing = bPlayerRows;
	TalkState = ETalk::NotYet;
	TalkTime = 0.f;
	if (UEWSaveSubsystem* SaveW = UEWSaveSubsystem::Get(this))
	{
		SaveW->SetFact(FactZelf, bPlayerRows ? 1 : 0);
	}
	SetPhase(EPhase::Out);
	Say(TEXT("Berend"), bPlayerRows ? TEXT("Jij aan de riemen dan. Rustig aan, de rivier loopt niet weg.")
	                                : TEXT("Zit stil en houd het touw bij je. Ik roei."));
	UE_LOG(LogExoworld, Display, TEXT("[EW] veer: oversteek begint (%s roeit)"), bPlayerRows ? TEXT("speler") : TEXT("Berend"));
}

void AEWFerryCrossing::SetPhase(EPhase NewPhase)
{
	Phase = NewPhase;
	PhaseTime = 0.f;
	Grip->bEnabled = Phase == EPhase::Wave;
	Row->bEnabled = Phase == EPhase::Out && bPlayerRowing;
	SetActorTickEnabled(Phase != EPhase::Idle);
	UpdateBoardPrompt();
}

void AEWFerryCrossing::TryGrip()
{
	if (Phase != EPhase::Wave)
	{
		return;
	}
	if (UEWSaveSubsystem* Save = UEWSaveSubsystem::Get(this))
	{
		Save->SetFact(FactGrip, 1);
	}
	Say(TEXT("Berend"), TEXT("Goed zo. Goed zo, jongen. Laat niet los. ... Een golf zonder wind. Dat heb ik nooit gezien."), 6.f);
	UE_LOG(LogExoworld, Display, TEXT("[EW] veer: touw vastgehouden (na %d keer missen)"), Misses);
	SetPhase(EPhase::Back);
}

void AEWFerryCrossing::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	PhaseTime += DeltaSeconds;
	const FVector Dir = GetActorForwardVector();

	switch (Phase)
	{
	case EPhase::Out:
		if (bPlayerRowing)
		{
			// rustige stand: de schuit glijdt naar het doel van de laatste slag; niets kan mislukken
			Travelled = FMath::Min(Travelled + FMath::Min(Speed * DeltaSeconds, RowTarget - Travelled), OutDistance);
			Travelled = FMath::Max(Travelled, 0.f);
			if (TalkState != ETalk::Open)
			{
				SinceStroke += DeltaSeconds;   // tijdens het gesprek telt stilzitten niet
			}
			if (!bOffered && SinceStroke > OfferAfter)
			{
				bOffered = true;
				Say(TEXT("Berend"), TEXT("Moe? Zeg het maar, dan neem ik het over."));
			}
			if (SinceStroke > TakeOverAfter)
			{
				TakeOverRowing();
			}
		}
		else
		{
			Travelled = FMath::Min(Travelled + Speed * DeltaSeconds, OutDistance);
		}
		if (TalkState == ETalk::NotYet && Travelled >= OutDistance * 0.5f)
		{
			TalkState = ETalk::Open;
			TalkTime = 0.f;
			SetTalkOpen(true);
			Say(TEXT("Berend"), TEXT("Je ademt alsof je kwaad bent. Zeg het maar."), TalkWindow);
			UE_LOG(LogExoworld, Display, TEXT("[EW] veer: Berend begint over het veer (keuze open)"));
		}
		else if (TalkState == ETalk::Open && (TalkTime += DeltaSeconds) > TalkWindow)
		{
			ChooseTalk(false);   // niets gezegd = weggekeken
		}
		if (Travelled >= OutDistance)
		{
			if (TalkState == ETalk::Open)
			{
				ChooseTalk(false);
			}
			if (UEWSaveSubsystem* Save = UEWSaveSubsystem::Get(this))
			{
				Save->SetFact(FactOver, 1);
			}
			Say(TEXT("Berend"), TEXT("Wat is dat... Houd het touw vast!"), GripWindow);
			UE_LOG(LogExoworld, Display, TEXT("[EW] veer: de golf komt"));
			SetPhase(EPhase::Wave);
		}
		break;
	case EPhase::Wave:
		if (PhaseTime > GripWindow)   // gemist: opnieuw vanaf het vastgrijpen
		{
			++Misses;
			Say(TEXT("Berend"), TEXT("Pak het touw! Nu!"), GripWindow);
			UE_LOG(LogExoworld, Display, TEXT("[EW] veer: touw gemist (%d), opnieuw vastgrijpen"), Misses);
			PhaseTime = 0.f;
		}
		break;
	case EPhase::Back:
		Travelled = FMath::Max(Travelled - Speed * DeltaSeconds, 0.f);
		if (Travelled <= 0.f)
		{
			Finish();
			return;
		}
		break;
	default:
		break;
	}

	AnimateVisuals(DeltaSeconds);

	// schommelen bij de golf (alleen beeld); harder als de golf onder de schuit door gaat
	const float WaveT = FMath::Clamp(PhaseTime / GripWindow, 0.f, 1.f);
	const float Roll = Phase == EPhase::Wave ? (6.f + 10.f * FMath::Sin(WaveT * PI)) * FMath::Sin(PhaseTime * 5.f) : 0.f;
	SetActorLocationAndRotation(Home + Dir * Travelled + FVector(0.f, 0.f, Heave), FRotator(0.f, GetActorRotation().Yaw, Roll));
	const FTransform T = GetActorTransform();
	if (AActor* R = Rider.Get())
	{
		R->SetActorLocation(T.TransformPositionNoScale(RiderOffset), false, nullptr, ETeleportType::TeleportPhysics);
	}
	if (AActor* B = Berend.Get())
	{
		B->SetActorLocation(T.TransformPositionNoScale(BerendOffset), false, nullptr, ETeleportType::TeleportPhysics);
	}
}

void AEWFerryCrossing::Finish()
{
	SetActorLocationAndRotation(Home, FRotator(0.f, GetActorRotation().Yaw, 0.f));
	if (AActor* R = Rider.Get())
	{
		// uitstappen op de stoep (achter de schuit, richting oever)
		R->SetActorLocation(Home - GetActorRightVector() * 300.f + FVector(0.f, 0.f, 150.f), false, nullptr, ETeleportType::TeleportPhysics);
		if (const APawn* Pawn = Cast<APawn>(R))
		{
			if (APlayerController* PC = Cast<APlayerController>(Pawn->GetController()))
			{
				PC->SetIgnoreMoveInput(false);
			}
		}
	}
	Rider.Reset();
	Say(TEXT("Berend"), TEXT("De schuit lekt. Morgen kijken wij. Kom binnen, het is warm in het veerhuis."), 6.f);
	UE_LOG(LogExoworld, Display, TEXT("[EW] veer: terug aan de stoep"));
	SetPhase(EPhase::Idle);
}

static FAutoConsoleCommandWithWorldAndArgs GEWFerryCommand(
	TEXT("ew.Ferry"), TEXT("ew.Ferry start [zelf|berend]|row|grip - oversteek starten (zelf roeien of Berend) / een roeislag / touw vasthouden (tests)."),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		if (!World || Args.Num() == 0)
		{
			return;
		}
		for (TActorIterator<AEWFerryCrossing> It(World); It; ++It)
		{
			if (Args[0] == TEXT("start"))
			{
				It->StartCrossing(UGameplayStatics::GetPlayerPawn(World, 0), Args.Num() > 1 && Args[1] == TEXT("zelf"));
			}
			else if (Args[0] == TEXT("row"))
			{
				It->RowStroke();
			}
			else if (Args[0] == TEXT("eerlijk") || Args[0] == TEXT("wegkijken"))
			{
				It->ChooseTalk(Args[0] == TEXT("eerlijk"));
			}
			else if (Args[0] == TEXT("overgeven"))
			{
				It->HandOver();
			}
			else if (Args[0] == TEXT("grip"))
			{
				It->TryGrip();
			}
			return;
		}
		UE_LOG(LogExoworld, Warning, TEXT("ew.Ferry: geen veer in deze wereld"));
	}));

#undef LOCTEXT_NAMESPACE
