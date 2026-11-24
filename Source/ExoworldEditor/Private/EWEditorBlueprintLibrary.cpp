#include "EWEditorBlueprintLibrary.h"
#include "Materials/Material.h"
#include "Materials/MaterialExpression.h"
#include "Editor.h"
#include "MetaHumanCharacter.h"
#include "MetaHumanCharacterEditorSubsystem.h"
#include "AnimGraphNode_RetargetPoseFromMesh.h"
#include "AnimGraphNode_Root.h"
#include "Animation/AnimBlueprint.h"
#include "AssetToolsModule.h"
#include "EdGraphSchema_K2.h"
#include "EditorAssetLibrary.h"
#include "Factories/AnimBlueprintFactory.h"
#include "Retargeter/IKRetargeter.h"

#include "Engine/Blueprint.h"
#include "Kismet2/BlueprintEditorUtils.h"
#include "Kismet2/KismetEditorUtilities.h"
#include "Editor.h"
#include "ExoworldCore.h"
#include "AssetCompilingManager.h"
#include "Landscape.h"
#include "LandscapeDataAccess.h"
#include "LandscapeEdit.h"
#include "LandscapeEditLayer.h"
#include "LandscapeEditTypes.h"
#include "LandscapeInfo.h"
#include "LandscapeProxy.h"
#include "LandscapeSubsystem.h"
#include "EngineUtils.h"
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

int32 UEWEditorBlueprintLibrary::RebuildLandscapeGrassMaps()
{
	UWorld* World = GEditor ? GEditor->GetEditorWorldContext().World() : nullptr;
	ULandscapeSubsystem* Subsystem = World ? World->GetSubsystem<ULandscapeSubsystem>() : nullptr;
	if (!Subsystem)
	{
		UE_LOG(LogExoworld, Error, TEXT("RebuildLandscapeGrassMaps: geen editorwereld of LandscapeSubsystem"));
		return -1;
	}
	int32 NumProxies = 0;
	for (TActorIterator<ALandscapeProxy> It(World); It; ++It)
	{
		It->MarkPackageDirty();
		++NumProxies;
	}
	Subsystem->MarkModifiedLandscapesAsDirty(UE::Landscape::EBuildFlags::WriteFinalLog);
	Subsystem->BuildGrassMaps(UE::Landscape::EBuildFlags::ForceRebuild | UE::Landscape::EBuildFlags::WriteFinalLog);
	UE_LOG(LogExoworld, Display, TEXT("RebuildLandscapeGrassMaps: grass maps opnieuw gebouwd (%d proxies)"), NumProxies);
	return NumProxies;
}

int32 UEWEditorBlueprintLibrary::SetLandscapeNanite(bool bEnable)
{
	UWorld* World = GEditor ? GEditor->GetEditorWorldContext().World() : nullptr;
	ULandscapeSubsystem* Subsystem = World ? World->GetSubsystem<ULandscapeSubsystem>() : nullptr;
	if (!Subsystem)
	{
		UE_LOG(LogExoworld, Error, TEXT("SetLandscapeNanite: geen editorwereld of LandscapeSubsystem"));
		return -1;
	}
	// Via de eigenschap + PostEditChangeProperty, zoals het detailpaneel: ALandscape geeft bEnableNanite door aan de proxies.
	// (bEnableNanite is protected -> via reflectie)
	FBoolProperty* Prop = FindFProperty<FBoolProperty>(ALandscapeProxy::StaticClass(), TEXT("bEnableNanite"));
	if (!Prop)
	{
		UE_LOG(LogExoworld, Error, TEXT("SetLandscapeNanite: eigenschap bEnableNanite niet gevonden"));
		return -1;
	}
	int32 NumProxies = 0;
	for (TActorIterator<ALandscape> It(World); It; ++It)
	{
		ALandscape* Land = *It;
		Land->Modify();
		Land->PreEditChange(Prop);
		Prop->SetPropertyValue_InContainer(Land, bEnable);
		FPropertyChangedEvent Event(Prop, EPropertyChangeType::ValueSet);
		Land->PostEditChangeProperty(Event);
	}
	for (TActorIterator<ALandscapeProxy> It(World); It; ++It)
	{
		It->MarkPackageDirty();
		++NumProxies;
	}
	if (bEnable)
	{
		Subsystem->BuildNanite(UE::Landscape::EBuildFlags::ForceRebuild | UE::Landscape::EBuildFlags::WriteFinalLog);
	}
	UE_LOG(LogExoworld, Display, TEXT("SetLandscapeNanite(%d): %d proxies"), bEnable ? 1 : 0, NumProxies);
	return NumProxies;
}

int32 UEWEditorBlueprintLibrary::ReplaceLandscapeHeightsFromRaw(ALandscape* Landscape, const FString& RawFile, int32 SizeX, int32 SizeY,
	int32 EditLayerIndex, bool bBuildAll)
{
	ULandscapeInfo* Info = Landscape ? Landscape->GetLandscapeInfo() : nullptr;
	UWorld* World = Landscape ? Landscape->GetWorld() : nullptr;
	if (!Info || !World)
	{
		UE_LOG(LogExoworld, Error, TEXT("ReplaceLandscapeHeightsFromRaw: geen landschap of geen LandscapeInfo"));
		return -1;
	}

	// 1. De nieuwe hoogtes inlezen (zelfde formaat als CreateLandscapeFromRaw)
	TArray<uint8> Bytes;
	if (SizeX < 2 || SizeY < 2 || !FFileHelper::LoadFileToArray(Bytes, *RawFile) || Bytes.Num() != SizeX * SizeY * 2)
	{
		UE_LOG(LogExoworld, Error, TEXT("ReplaceLandscapeHeightsFromRaw: %s niet gelezen of verkeerde grootte (%d bytes, verwacht %d)"),
			*RawFile, Bytes.Num(), SizeX * SizeY * 2);
		return -1;
	}
	TArray<uint16> Heights;
	Heights.SetNumUninitialized(SizeX * SizeY);
	FMemory::Memcpy(Heights.GetData(), Bytes.GetData(), Bytes.Num());   // Windows = little endian

	// 2. De omvang moet precies kloppen, en alle delen (World Partition-proxies) moeten geladen zijn.
	//    Extents zijn in quads met een inclusieve Max, dus aantal hoekpunten = Width() + 1.
	const FIntRect Complete = Info->GetCompleteLandscapeExtent();
	if (Complete.Width() + 1 != SizeX || Complete.Height() + 1 != SizeY)
	{
		UE_LOG(LogExoworld, Error, TEXT("ReplaceLandscapeHeightsFromRaw: landschap is %dx%d hoekpunten (%s), bestand %dx%d"),
			Complete.Width() + 1, Complete.Height() + 1, *Complete.ToString(), SizeX, SizeY);
		return -1;
	}
	FIntRect Loaded;
	const int32 ExpectedComponents = (Info->ComponentSizeQuads > 0)
		? ((SizeX - 1) / Info->ComponentSizeQuads) * ((SizeY - 1) / Info->ComponentSizeQuads) : -1;
	if (!Info->GetLandscapeExtent(Loaded) || Loaded != Complete || Info->XYtoComponentMap.Num() != ExpectedComponents)
	{
		UE_LOG(LogExoworld, Error, TEXT("ReplaceLandscapeHeightsFromRaw: niet alle landschapsdelen geladen (%d van %d componenten, geladen %s, totaal %s). Laad eerst alle proxies."),
			Info->XYtoComponentMap.Num(), ExpectedComponents, *Loaded.ToString(), *Complete.ToString());
		return -1;
	}
	const int32 X1 = Complete.Min.X, Y1 = Complete.Min.Y, X2 = Complete.Max.X, Y2 = Complete.Max.Y;

	// 3. De edit layer waarin we schrijven (0 = basislaag; daar zette Import de hoogtes in)
	const ULandscapeEditLayerBase* EditLayer = Landscape->GetEditLayerConst(EditLayerIndex);
	if (!EditLayer)
	{
		UE_LOG(LogExoworld, Error, TEXT("ReplaceLandscapeHeightsFromRaw: edit layer %d bestaat niet"), EditLayerIndex);
		return -1;
	}
	const FGuid LayerGuid = EditLayer->GetGuid();
	const int32 NumEditLayers = Landscape->GetEditLayersConst().Num();
	if (NumEditLayers > 1)
	{
		UE_LOG(LogExoworld, Warning, TEXT("ReplaceLandscapeHeightsFromRaw: landschap heeft %d edit layers; andere lagen tellen bovenop '%s' mee in de eindhoogte"),
			NumEditLayers, *EditLayer->GetName().ToString());
	}

	// 4. Vergelijken met wat er nu in die laag staat (alleen voor de log, en om niets te doen als alles gelijk is)
	TArray<uint16> Old;
	Old.SetNumZeroed(SizeX * SizeY);
	{
		FLandscapeEditDataInterface ReadEdit(Info, LayerGuid, /*bInUploadTextureChangesToGPU=*/false);
		int32 RX1 = X1, RY1 = Y1, RX2 = X2, RY2 = Y2;
		ReadEdit.GetHeightData(RX1, RY1, RX2, RY2, Old.GetData(), 0);
	}
	int32 Changed = 0;
	int32 MaxDelta = 0;
	int32 MaxDeltaIndex = 0;
	for (int32 i = 0; i < Heights.Num(); ++i)
	{
		const int32 Delta = FMath::Abs((int32)Heights[i] - (int32)Old[i]);
		if (Delta > 0)
		{
			++Changed;
			if (Delta > MaxDelta)
			{
				MaxDelta = Delta;
				MaxDeltaIndex = i;
			}
		}
	}
	if (Changed == 0)
	{
		UE_LOG(LogExoworld, Display, TEXT("ReplaceLandscapeHeightsFromRaw: hoogtes in '%s' zijn al gelijk aan %s; niets gedaan"),
			*EditLayer->GetName().ToString(), *RawFile);
		return 0;
	}

	// 5. Schrijven in de edit layer (zoals de Import-knop van de landschapseditor, FEdModeLandscape::ImportHeightData)
	FAssetCompilingManager::Get().FinishAllCompilation();   // landschapsshaders klaar voor het samenvoegen
	{
		FScopedSetLandscapeEditingLayer Scope(Landscape, LayerGuid);
		FLandscapeEditDataInterface Edit(Info, LayerGuid);
		TSet<ULandscapeComponent*> Components;
		Edit.GetComponentsInRegion(X1, Y1, X2, Y2, &Components);
		for (ULandscapeComponent* Component : Components)
		{
			// 'user triggered': anders markeert de standaard-dirtymodus (InLandscapeModeAndUserTriggeredChanges) de
			// samengevoegde hoogtekaarten buiten de landschapsmodus niet als gewijzigd en worden ze niet opgeslagen
			Component->RequestHeightmapUpdate(/*bUpdateAll=*/true, /*bUpdateCollision=*/true, /*bInUserTriggered=*/true);
		}
		Edit.SetHeightData(X1, Y1, X2, Y2, Heights.GetData(), 0, /*InCalcNormals=*/false);
		Edit.Flush();
	}

	// 6. Edit layers samenvoegen -> eindhoogtekaart + normalen + collision, en daarop wachten
	//    (niet ForceLayersFullUpdate: die vraagt de update aan als 'niet door de gebruiker' en dan blijft de dirty-vlag uit)
	Landscape->RequestLayersContentUpdateForceAll(ELandscapeLayerUpdateMode::Update_Heightmap_All, /*bInUserTriggered=*/true);
	Landscape->ForceUpdateLayersContent();

	// 7. Controle: staat de eindhoogte (samengevoegd) gelijk aan het bestand?
	TArray<uint16> Final;
	Final.SetNumZeroed(SizeX * SizeY);
	{
		FLandscapeEditDataInterface FinalRead(Info, FGuid(), /*bInUploadTextureChangesToGPU=*/false);   // lege GUID = eindhoogtekaart
		int32 RX1 = X1, RY1 = Y1, RX2 = X2, RY2 = Y2;
		FinalRead.GetHeightData(RX1, RY1, RX2, RY2, Final.GetData(), 0);
	}
	int32 Mismatch = 0;
	int32 MaxMismatch = 0;
	for (int32 i = 0; i < Heights.Num(); ++i)
	{
		const int32 Delta = FMath::Abs((int32)Heights[i] - (int32)Final[i]);
		if (Delta > 0)
		{
			++Mismatch;
			MaxMismatch = FMath::Max(MaxMismatch, Delta);
		}
	}
	if (Mismatch > 0 && NumEditLayers == 1)
	{
		UE_LOG(LogExoworld, Warning, TEXT("ReplaceLandscapeHeightsFromRaw: eindhoogte wijkt op %d hoekpunten af van het bestand (max %d eenheden); samenvoegen nog niet klaar?"),
			Mismatch, MaxMismatch);
	}

	// Collision-controle op het punt met de grootste wijziging (alleen log)
	{
		const FTransform& ToWorld = Landscape->LandscapeActorToWorld();
		const FVector Expected = ToWorld.TransformPosition(FVector(X1 + MaxDeltaIndex % SizeX, Y1 + MaxDeltaIndex / SizeX,
			LandscapeDataAccess::GetLocalHeight(Heights[MaxDeltaIndex])));
		const TOptional<float> CollisionZ = Landscape->GetHeightAtLocation(Expected, EHeightfieldSource::Complex);
		UE_LOG(LogExoworld, Display, TEXT("ReplaceLandscapeHeightsFromRaw: grootste wijziging bij (%.0f, %.0f) cm: verwacht z %.1f cm, collision %s"),
			Expected.X, Expected.Y, Expected.Z, CollisionZ.IsSet() ? *FString::Printf(TEXT("%.1f cm"), CollisionZ.GetValue()) : TEXT("niet gevonden"));
	}

	// 8. Alle proxies dirty (eindhoogtekaart, collision en edit layer staan in hun externe actorbestanden), daarna bouwen
	int32 NumProxies = 0;
	Info->ForEachLandscapeProxy([&NumProxies](ALandscapeProxy* Proxy)
	{
		Proxy->MarkPackageDirty();
		++NumProxies;
		return true;
	});
	if (ULandscapeSubsystem* Subsystem = World->GetSubsystem<ULandscapeSubsystem>())
	{
		Subsystem->MarkModifiedLandscapesAsDirty(UE::Landscape::EBuildFlags::WriteFinalLog);
		if (bBuildAll)
		{
			Subsystem->BuildAll(UE::Landscape::EBuildFlags::WriteFinalLog);   // grass maps, fysieke materialen, Nanite
		}
	}

	UE_LOG(LogExoworld, Display, TEXT("Landschap %s: %d van %d hoekpunten vervangen in laag '%s' (max verschil %d eenheden), %d proxies, eindhoogte %s"),
		*Landscape->GetActorLabel(), Changed, Heights.Num(), *EditLayer->GetName().ToString(), MaxDelta, NumProxies,
		Mismatch == 0 ? TEXT("klopt") : TEXT("wijkt af"));
	return Changed;
}

bool UEWEditorBlueprintLibrary::SetMetaHumanFixedBodyType(UMetaHumanCharacter* Character, EMetaHumanBodyType BodyType)
{
	UMetaHumanCharacterEditorSubsystem* Sub = GEditor ? GEditor->GetEditorSubsystem<UMetaHumanCharacterEditorSubsystem>() : nullptr;
	if (!Character || !Sub)
	{
		return false;
	}
	const bool bWasEditing = Sub->IsObjectAddedForEditing(Character);
	if (!bWasEditing && !Sub->TryAddObjectToEdit(Character))
	{
		UE_LOG(LogTemp, Warning, TEXT("[EW] MetaHuman: %s kan niet bewerkt worden (al open?)"), *Character->GetName());
		return false;
	}
	Sub->SetMetaHumanBodyType(Character, BodyType, UMetaHumanCharacterEditorSubsystem::EBodyMeshUpdateMode::Full);
	Sub->CommitBodyState(Character);
	Character->MarkPackageDirty();
	if (!bWasEditing)
	{
		Sub->RemoveObjectToEdit(Character);
	}
	UE_LOG(LogTemp, Display, TEXT("[EW] MetaHuman: %s lichaamstype %s"), *Character->GetName(), *StaticEnum<EMetaHumanBodyType>()->GetNameStringByValue(static_cast<int64>(BodyType)));
	return true;
}

UAnimBlueprint* UEWEditorBlueprintLibrary::CreateRetargetAnimBlueprint(const FString& PackagePath, const FString& AssetName,
	USkeleton* Skeleton, UIKRetargeter* Retargeter)
{
	if (!Skeleton || !Retargeter)
	{
		UE_LOG(LogTemp, Warning, TEXT("[EW] CreateRetargetAnimBlueprint: skelet of retargeter ontbreekt"));
		return nullptr;
	}
	const FString ObjectPath = PackagePath / AssetName;
	if (UEditorAssetLibrary::DoesAssetExist(ObjectPath))
	{
		UEditorAssetLibrary::DeleteAsset(ObjectPath);
	}
	UAnimBlueprintFactory* Factory = NewObject<UAnimBlueprintFactory>();
	Factory->TargetSkeleton = Skeleton;
	Factory->ParentClass = UAnimInstance::StaticClass();
	Factory->BlueprintType = BPTYPE_Normal;
	IAssetTools& AssetTools = FModuleManager::LoadModuleChecked<FAssetToolsModule>("AssetTools").Get();
	UAnimBlueprint* AnimBP = Cast<UAnimBlueprint>(AssetTools.CreateAsset(AssetName, PackagePath, UAnimBlueprint::StaticClass(), Factory));
	if (!AnimBP)
	{
		return nullptr;
	}

	UEdGraph* AnimGraph = nullptr;
	for (UEdGraph* Graph : AnimBP->FunctionGraphs)
	{
		if (Graph && Graph->GetFName() == UEdGraphSchema_K2::GN_AnimGraph)
		{
			AnimGraph = Graph;
		}
	}
	UAnimGraphNode_Root* Root = nullptr;
	if (AnimGraph)
	{
		for (UEdGraphNode* N : AnimGraph->Nodes)
		{
			if (UAnimGraphNode_Root* R = Cast<UAnimGraphNode_Root>(N))
			{
				Root = R;
			}
		}
	}
	if (!Root)
	{
		UE_LOG(LogTemp, Warning, TEXT("[EW] CreateRetargetAnimBlueprint: geen AnimGraph/uitvoernode"));
		return AnimBP;
	}

	FGraphNodeCreator<UAnimGraphNode_RetargetPoseFromMesh> Creator(*AnimGraph);
	UAnimGraphNode_RetargetPoseFromMesh* Retarget = Creator.CreateNode();
	// Node is privé in UAnimGraphNode_RetargetPoseFromMesh: via reflectie zetten.
	if (FStructProperty* NodeProp = FindFProperty<FStructProperty>(UAnimGraphNode_RetargetPoseFromMesh::StaticClass(), TEXT("Node")))
	{
		FAnimNode_RetargetPoseFromMesh* AnimNode = NodeProp->ContainerPtrToValuePtr<FAnimNode_RetargetPoseFromMesh>(Retarget);
		AnimNode->IKRetargeterAsset = Retargeter;
		AnimNode->RetargetFrom = ERetargetSourceMode::ParentSkeletalMeshComponent;
	}
	Retarget->NodePosX = Root->NodePosX - 400;
	Retarget->NodePosY = Root->NodePosY;
	Creator.Finalize();

	UEdGraphPin* Out = nullptr;
	for (UEdGraphPin* Pin : Retarget->Pins)
	{
		if (Pin->Direction == EGPD_Output) { Out = Pin; }
	}
	UEdGraphPin* In = nullptr;
	for (UEdGraphPin* Pin : Root->Pins)
	{
		if (Pin->Direction == EGPD_Input) { In = Pin; }
	}
	if (Out && In)
	{
		Out->MakeLinkTo(In);
	}
	FBlueprintEditorUtils::MarkBlueprintAsStructurallyModified(AnimBP);
	FKismetEditorUtilities::CompileBlueprint(AnimBP);
	UE_LOG(LogTemp, Display, TEXT("[EW] CreateRetargetAnimBlueprint: %s (verbonden: %s)"), *ObjectPath, (Out && In) ? TEXT("ja") : TEXT("nee"));
	return AnimBP;
}

bool UEWEditorBlueprintLibrary::ConnectMaterialDisplacement(UMaterial* Material, UMaterialExpression* Expression, int32 OutputIndex)
{
	if (!Material || !Expression || !Material->GetEditorOnlyData())
	{
		return false;
	}
	Material->PreEditChange(nullptr);
	Material->GetEditorOnlyData()->Displacement.Connect(OutputIndex, Expression);
	Material->PostEditChange();
	Material->MarkPackageDirty();
	return true;
}
