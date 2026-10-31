#include "EWEditorBlueprintLibrary.h"

#include "Engine/Blueprint.h"
#include "Kismet2/BlueprintEditorUtils.h"
#include "Kismet2/KismetEditorUtilities.h"
#include "Editor.h"
#include "ExoworldCore.h"
#include "Landscape.h"
#include "LandscapeInfo.h"
#include "LandscapeProxy.h"
#include "LandscapeSubsystem.h"
#include "Materials/MaterialInterface.h"
#include "Misc/FileHelper.h"

bool UEWEditorBlueprintLibrary::AddInterfaceToBlueprint(UBlueprint* Blueprint, TSubclassOf<UInterface> InterfaceClass)
{
	if (!Blueprint || !InterfaceClass)
	{
		return false;
	}
	if (BlueprintImplementsInterface(Blueprint, InterfaceClass))
	{
		return true;
	}

	if (!FBlueprintEditorUtils::ImplementNewInterface(Blueprint, InterfaceClass->GetClassPathName()))
	{
		return false;
	}
	FKismetEditorUtilities::CompileBlueprint(Blueprint);
	Blueprint->MarkPackageDirty();
	return true;
}

bool UEWEditorBlueprintLibrary::BlueprintImplementsInterface(const UBlueprint* Blueprint, TSubclassOf<UInterface> InterfaceClass)
{
	return Blueprint && InterfaceClass && FBlueprintEditorUtils::ImplementsInterface(Blueprint, true, InterfaceClass);
}

ALandscape* UEWEditorBlueprintLibrary::CreateLandscapeFromRaw(const FString& RawFile, int32 SizeX, int32 SizeY, FVector Location, FVector Scale,
	UMaterialInterface* Material, const FString& Label, int32 GridSize)
{
	constexpr int32 QuadsPerComponent = 127;
	UWorld* World = GEditor ? GEditor->GetEditorWorldContext().World() : nullptr;
	if (!World || SizeX < 2 || SizeY < 2 || (SizeX - 1) % QuadsPerComponent != 0 || (SizeY - 1) % QuadsPerComponent != 0)
	{
		UE_LOG(LogExoworld, Error, TEXT("CreateLandscapeFromRaw: geen wereld of ongeldige maat %dx%d (moet 127*n + 1 zijn)"), SizeX, SizeY);
		return nullptr;
	}

	TArray<uint8> Bytes;
	if (!FFileHelper::LoadFileToArray(Bytes, *RawFile) || Bytes.Num() != SizeX * SizeY * 2)
	{
		UE_LOG(LogExoworld, Error, TEXT("CreateLandscapeFromRaw: %s niet gelezen of verkeerde grootte (%d bytes, verwacht %d)"), *RawFile, Bytes.Num(), SizeX * SizeY * 2);
		return nullptr;
	}
	TArray<uint16> Heights;
	Heights.SetNumUninitialized(SizeX * SizeY);
	FMemory::Memcpy(Heights.GetData(), Bytes.GetData(), Bytes.Num());   // Windows = little endian

	TMap<FGuid, TArray<uint16>> HeightDataPerLayer;
	HeightDataPerLayer.Add(FGuid(), MoveTemp(Heights));
	TMap<FGuid, TArray<FLandscapeImportLayerInfo>> MaterialLayerDataPerLayer;
	MaterialLayerDataPerLayer.Add(FGuid(), TArray<FLandscapeImportLayerInfo>());

	ALandscape* Landscape = World->SpawnActor<ALandscape>(Location, FRotator::ZeroRotator);
	if (!Landscape)
	{
		return nullptr;
	}
	Landscape->SetActorRelativeScale3D(Scale);
	Landscape->LandscapeMaterial = Material;
	Landscape->StaticLightingLOD = FMath::DivideAndRoundUp(FMath::CeilLogTwo((SizeX * SizeY) / (2048 * 2048) + 1), (uint32)2);
	Landscape->Import(FGuid::NewGuid(), 0, 0, SizeX - 1, SizeY - 1, 1, QuadsPerComponent, HeightDataPerLayer, *RawFile,
		MaterialLayerDataPerLayer, ELandscapeImportAlphamapType::Additive, TArrayView<const FLandscapeLayer>());
	if (!Label.IsEmpty())
	{
		Landscape->SetActorLabel(Label);
	}

	ULandscapeInfo* Info = Landscape->GetLandscapeInfo();
	if (Info)
	{
		Info->UpdateLayerInfoMap(Landscape);
		ULandscapeSubsystem* Subsystem = World->GetSubsystem<ULandscapeSubsystem>();
		if (Subsystem && Subsystem->IsGridBased() && GridSize > 0)
		{
			Subsystem->ChangeGridSize(Info, GridSize);
		}
	}
	UE_LOG(LogExoworld, Display, TEXT("Landschap %s: %dx%d hoekpunten, %d x %d componenten"), *Landscape->GetActorLabel(), SizeX, SizeY,
		(SizeX - 1) / QuadsPerComponent, (SizeY - 1) / QuadsPerComponent);
	return Landscape;
}
