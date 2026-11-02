// Exoworld: Procedural Vegetation-grafen doorrekenen en exporteren zonder de editor-UI.
//
//   ew.PVInfo   <PVAsset>                                   -> nodes + instellingen in het log
//   ew.PVExport <PVAsset> <Map> <MeshNaam> [static|skeletal] [Node.Pad=Waarde ...]
//
// Node = titel van de node (zonder spaties), de objectnaam van de node, of de klassenaam van de instellingen
// (bijv. PVGrowerSettings); Pad = eigenschap op die instellingen, met punten voor structs.
// De wijzigingen worden op het PV-asset zelf gezet (en dat wordt opgeslagen), daarna: genereren, wachten,
// elke Export-node met meshdata exporteren en alles opslaan. Klaar = logregel "[EW] PVExport klaar".

#include "EWVegetationTools.h"
#include "EWPVExportHelper.h"

#include "Modules/ModuleManager.h"
#include "Misc/CoreDelegates.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "HAL/FileManager.h"
#include "Engine/Engine.h"
#include "HAL/IConsoleManager.h"
#include "Containers/Ticker.h"
#include "UObject/StrongObjectPtr.h"
#include "UObject/UnrealType.h"
#include "PropertyPathHelpers.h"
#include "FileHelpers.h"

#include "ProceduralVegetation.h"
#include "DataTypes/PVData.h"
#include "DataTypes/PVMeshData.h"
#include "Nodes/PVExportSettings.h"
#include "Nodes/PVTrunkTextureSetupSettings.h"
#include "Misc/FileHelper.h"
#include "RenderingThread.h"
#include "Facades/PVFoliageFacade.h"
#include "Facades/PVAttributesNames.h"

#include "PCGDefaultExecutionSource.h"
#include "PCGEdge.h"
#include "PCGGraph.h"
#include "PCGNode.h"
#include "PCGPin.h"
#include "PCGSettings.h"
#include "Subsystems/IPCGBaseSubsystem.h"

DEFINE_LOG_CATEGORY(LogEWVegetation);

namespace EWVeg
{
	static FString NodeKey(const UPCGNode* Node)
	{
		FString Title = Node->GetNodeTitle(EPCGNodeTitleType::ListView).ToString();
		Title.ReplaceInline(TEXT(" "), TEXT(""));
		return Title;
	}

	static bool NodeMatches(const UPCGNode* Node, const FString& Key)
	{
		const UPCGSettings* Settings = Node->GetSettings();
		if (!Settings)
		{
			return false;
		}
		return NodeKey(Node).Equals(Key, ESearchCase::IgnoreCase)
			|| Settings->GetClass()->GetName().Equals(Key, ESearchCase::IgnoreCase)
			|| Node->GetName().Equals(Key, ESearchCase::IgnoreCase);
	}

	static UProceduralVegetation* LoadPV(const FString& Path)
	{
		UProceduralVegetation* PV = LoadObject<UProceduralVegetation>(nullptr, *Path);
		if (!PV)
		{
			UE_LOG(LogEWVegetation, Error, TEXT("[EW] PV-asset niet gevonden: %s"), *Path);
		}
		return PV;
	}

	static UPCGGraph* GetGraph(UProceduralVegetation* PV)
	{
		return PV && PV->GetGraph() ? PV->GetGraph()->GetGraph() : nullptr;
	}

	static const UPVData* GetPinData(const UPCGPin& Pin, UPCGDefaultExecutionSource& Source)
	{
		FPCGStack Stack;
		Stack.PushFrame(&Source);
		Stack.PushFrame(Source.GetGraph());
		Stack.PushFrame(Pin.Node);
		Stack.PushFrame(&Pin);
		const UPVData* Out = nullptr;
		Source.GetExecutionState().GetInspection().InspectData(Stack, [&](const FPCGDataCollection& Data)
		{
			if (const FPCGTaggedData* Tagged = Data.TaggedData.GetData())
			{
				Out = Cast<UPVData>(Tagged->Data);
			}
		});
		return Out;
	}

	static void DumpObject(const UObject* Obj, const FString& Indent)
	{
		for (TFieldIterator<FProperty> It(Obj->GetClass()); It; ++It)
		{
			const FProperty* Prop = *It;
			if (!Prop->HasAnyPropertyFlags(CPF_Edit))
			{
				continue;
			}
			const UClass* Owner = Prop->GetOwnerClass();
			if (Owner && Owner->GetName().StartsWith(TEXT("PCGSettings")))
			{
				continue;
			}
			FString Value;
			Prop->ExportTextItem_InContainer(Value, Obj, nullptr, nullptr, PPF_None);
			if (Value.Len() > 6000)
			{
				Value = Value.Left(6000) + TEXT(" ...");
			}
			UE_LOG(LogEWVegetation, Display, TEXT("%s%s = %s"), *Indent, *Prop->GetName(), *Value);
		}
	}

	static void Info(const TArray<FString>& Args)
	{
		if (Args.Num() < 1)
		{
			UE_LOG(LogEWVegetation, Error, TEXT("[EW] ew.PVInfo <PVAsset>"));
			return;
		}
		UPCGGraph* Graph = GetGraph(LoadPV(Args[0]));
		if (!Graph)
		{
			return;
		}
		UE_LOG(LogEWVegetation, Display, TEXT("[EW] PVInfo %s: %d nodes"), *Args[0], Graph->GetNodes().Num());
		for (const UPCGNode* Node : Graph->GetNodes())
		{
			const UPCGSettings* Settings = Node->GetSettings();
			UE_LOG(LogEWVegetation, Display, TEXT("[EW] NODE %s | %s | %s"), *NodeKey(Node), *Node->GetName(),
				Settings ? *Settings->GetClass()->GetName() : TEXT("-"));
			for (const UPCGPin* Pin : Node->GetOutputPins())
			{
				for (const UPCGEdge* Edge : Pin->Edges)
				{
					const UPCGPin* Other = Edge ? Edge->GetOtherPin(Pin) : nullptr;
					if (Other && Other->Node)
					{
						UE_LOG(LogEWVegetation, Display, TEXT("[EW]    -> %s"), *NodeKey(Other->Node));
					}
				}
			}
			if (Settings)
			{
				DumpObject(Settings, TEXT("[EW]    "));
			}
		}
	}

	static bool ApplyOverride(UPCGGraph* Graph, const FString& Arg)
	{
		FString Lhs, Value;
		FString Key, Path;
		if (!Arg.Split(TEXT("="), &Lhs, &Value) || !Lhs.Split(TEXT("."), &Key, &Path))
		{
			UE_LOG(LogEWVegetation, Error, TEXT("[EW] ongeldige wijziging: %s (verwacht Node.Pad=Waarde)"), *Arg);
			return false;
		}
		int32 Count = 0;
		for (UPCGNode* Node : Graph->GetNodes())
		{
			if (!NodeMatches(Node, Key))
			{
				continue;
			}
			UPCGSettings* Settings = const_cast<UPCGSettings*>(Node->GetSettings());
			Settings->Modify();
			if (PropertyPathHelpers::SetPropertyValueFromString(Settings, Path, Value))
			{
				++Count;
				FPropertyChangedEvent Evt(nullptr);
				static_cast<UObject*>(Settings)->PostEditChangeProperty(Evt);
			}
			else
			{
				UE_LOG(LogEWVegetation, Error, TEXT("[EW] kan %s niet zetten op %s"), *Path, *NodeKey(Node));
			}
		}
		UE_LOG(LogEWVegetation, Display, TEXT("[EW] %s -> %d node(s)"), *Arg, Count);
		return Count > 0;
	}

	// Stamtexturen opnieuw bakken (Mode=TextureCreate): bronbeelden laden, trim sheet opbouwen, naar assets bakken.
	static void BakeTrunkTextures(UPCGGraph* Graph)
	{
		for (UPCGNode* Node : Graph->GetNodes())
		{
			// de klasse is niet geexporteerd (geen StaticClass), BakeTextures() wel: op naam controleren
			UPCGSettings* Settings = const_cast<UPCGSettings*>(Node->GetSettings());
			if (!Settings || Settings->GetClass()->GetName() != TEXT("PVTrunkTextureSetupSettings"))
			{
				continue;
			}
			UPVTrunkTextureSetupSettings* Trunk = static_cast<UPVTrunkTextureSetupSettings*>(Settings);
			if (FBoolProperty* Baked = CastField<FBoolProperty>(Trunk->GetClass()->FindPropertyByName(TEXT("bTexturesBaked"))))
			{
				Baked->SetPropertyValue_InContainer(Trunk, false);
			}
			Trunk->Modify();
			Trunk->PostLoad();   // laadt de bronbeelden en bouwt de trim sheet (zelfde pad als bij het openen van het asset)
			FlushRenderingCommands();
			Trunk->BakeTextures();
			FlushRenderingCommands();
			FString Errors;
			if (FStrProperty* ErrProp = CastField<FStrProperty>(Trunk->GetClass()->FindPropertyByName(TEXT("BakingErrors"))))
			{
				Errors = ErrProp->GetPropertyValue_InContainer(Trunk);
			}
			UE_LOG(LogEWVegetation, Display, TEXT("[EW] stamtexturen gebakken voor %s %s"), *NodeKey(Node),
				Errors.IsEmpty() ? TEXT("(ok)") : *(TEXT("FOUT: ") + Errors));
		}
	}

	struct FJob
	{
		TStrongObjectPtr<UProceduralVegetation> PV;
		TStrongObjectPtr<UPCGDefaultExecutionSource> Source;
		FString Folder;
		FString MeshName;
		FString MeshType;
		double StartTime = 0.0;
	};

	static bool Finish(FJob& Job)
	{
		UPCGGraph* Graph = Job.Source->GetGraph();
		TArray<UPCGNode*> ExportNodes;
		for (UPCGNode* Node : Graph->GetNodes())
		{
			if (Node->GetSettings() && Node->GetSettings()->IsA<UPVExportSettings>())
			{
				ExportNodes.Add(Node);
			}
		}

		int32 Exported = 0;
		TArray<FString> Created;
		for (UPCGNode* Node : ExportNodes)
		{
			const UPVData* Data = nullptr;
			for (const UPCGPin* Pin : Node->GetOutputPins())
			{
				if ((Data = GetPinData(*Pin, *Job.Source.Get())) != nullptr)
				{
					break;
				}
			}
			if (!Data || !Data->IsA<UPVMeshData>())
			{
				UE_LOG(LogEWVegetation, Warning, TEXT("[EW] Export-node %s heeft geen meshdata"), *NodeKey(Node));
				continue;
			}
			const UPVExportSettings* ExportSettings = CastChecked<UPVExportSettings>(Node->GetSettings());
			FPVExportParams Params = ExportSettings->ExportSettings;
			Params.ContentBrowserFolder.Path = Job.Folder;
			Params.MeshName = FName(Exported > 0 ? FString::Printf(TEXT("%s_%d"), *Job.MeshName, Exported) : Job.MeshName);
			Params.ReplacePolicy = EPVAssetReplacePolicy::Replace;
			if (Job.MeshType.Equals(TEXT("static"), ESearchCase::IgnoreCase))
			{
				Params.ExportMeshType = EPVExportMeshType::StaticMesh;
			}
			else if (Job.MeshType.Equals(TEXT("skeletal"), ESearchCase::IgnoreCase))
			{
				Params.ExportMeshType = EPVExportMeshType::SkeletalMesh;
			}

			const FManagedArrayCollection& Collection = Data->GetCollection();
			const bool bHasFoliage = Collection.HasGroup(PV::GroupNames::FoliageGroup);
			const PV::Export::EExportResult Result = PV::Export::ExportCollectionAsMesh(
				Job.PV.Get(), Collection, Params, bHasFoliage, Created,
				[](const FText&, float) { return true; });
			UE_LOG(LogEWVegetation, Display, TEXT("[EW] export %s (%s, foliage=%d): resultaat %d (0=ok)"), *Params.MeshName.ToString(),
				Params.ExportMeshType == EPVExportMeshType::StaticMesh ? TEXT("static") : TEXT("skeletal"), bHasFoliage ? 1 : 0, (int32)Result);
			if (Result == PV::Export::EExportResult::Success)
			{
				++Exported;
			}
		}

		TArray<UPackage*> Packages;
		for (const FString& Path : Created)
		{
			if (UPackage* Pkg = FindPackage(nullptr, *Path))
			{
				Packages.AddUnique(Pkg);
			}
			UE_LOG(LogEWVegetation, Display, TEXT("[EW]    asset %s"), *Path);
		}
		Packages.AddUnique(Job.PV->GetOutermost());
		// de exporter maakt ook onderdelen (SKM_<takje> naast elk takje, gebakken stamtexturen, materialen):
		// alle gewijzigde pakketten onder /Game meenemen, anders ontbreken ze na een herstart (geen bladeren)
		TArray<UPackage*> Dirty;
		FEditorFileUtils::GetDirtyContentPackages(Dirty);
		for (UPackage* Pkg : Dirty)
		{
			if (Pkg && Pkg->GetName().StartsWith(TEXT("/Game/")))
			{
				Packages.AddUnique(Pkg);
			}
		}
		UEditorLoadingAndSavingUtils::SavePackages(Packages, /*bOnlyDirty=*/false);
		UE_LOG(LogEWVegetation, Display, TEXT("[EW]    %d pakket(ten) opgeslagen"), Packages.Num());
		UE_LOG(LogEWVegetation, Display, TEXT("[EW] PVExport klaar: %s -> %d mesh(es) in %.1f s"), *Job.MeshName, Exported,
			FPlatformTime::Seconds() - Job.StartTime);
		return Exported > 0;
	}

	static TArray<TSharedPtr<FJob>> Queue;
	static TSharedPtr<FJob> Running;
	static bool bQuitWhenDone = false;
	static bool bTicking = false;

	static bool Tick(float)
	{
		if (Running)
		{
			if (Running->Source->GetExecutionState().IsGenerating())
			{
				return true;
			}
			Finish(*Running);
			Running.Reset();
		}
		while (!Running && Queue.Num() > 0)
		{
			TSharedPtr<FJob> Next = Queue[0];
			Queue.RemoveAt(0);
			UPCGDefaultExecutionSource* Source = IPCGBaseSubsystem::CreateExecutionSource<UPCGDefaultExecutionSource>({ .GraphInterface = Next->PV->GetGraph() });
			if (!Source)
			{
				UE_LOG(LogEWVegetation, Error, TEXT("[EW] geen execution source voor %s"), *Next->MeshName);
				continue;
			}
			Source->GetExecutionState().GetInspection().EnableInspection();
			Next->Source.Reset(Source);
			Next->StartTime = FPlatformTime::Seconds();
			Running = Next;
			Source->Generate();
			UE_LOG(LogEWVegetation, Display, TEXT("[EW] PVExport genereert %s ..."), *Running->MeshName);
		}
		if (!Running)
		{
			UE_LOG(LogEWVegetation, Display, TEXT("[EW] PVExport wachtrij leeg"));
			bTicking = false;
			if (bQuitWhenDone)
			{
				FPlatformMisc::RequestExit(false, TEXT("ew.PVQuitWhenDone"));
			}
			return false;
		}
		return true;
	}

	static void Export(const TArray<FString>& Args)
	{
		if (Args.Num() < 3)
		{
			UE_LOG(LogEWVegetation, Error, TEXT("[EW] ew.PVExport <PVAsset> <Map> <MeshNaam> [static|skeletal] [Node.Pad=Waarde ...]"));
			return;
		}
		UProceduralVegetation* PV = LoadPV(Args[0]);
		UPCGGraph* Graph = GetGraph(PV);
		if (!Graph)
		{
			return;
		}

		TSharedPtr<FJob> Job = MakeShared<FJob>();
		Job->PV.Reset(PV);
		Job->Folder = Args[1];
		Job->MeshName = Args[2];
		bool bBake = false;
		for (int32 i = 3; i < Args.Num(); ++i)
		{
			if (Args[i].StartsWith(TEXT("@")))
			{
				// wijzigingen uit een bestand: een "Node.Pad=Waarde" per regel (# = commentaar); mag spaties bevatten
				// relatief pad = binnen de projectmap (de projectmap heeft spaties, console-argumenten niet)
				FString File = Args[i].Mid(1);
				if (FPaths::IsRelative(File))
				{
					File = FPaths::ConvertRelativePathToFull(FPaths::ProjectDir() / File);
				}
				TArray<FString> Lines;
				FFileHelper::LoadFileToStringArray(Lines, *File);
				UE_LOG(LogEWVegetation, Display, TEXT("[EW] %d regels uit %s"), Lines.Num(), *File);
				for (FString Line : Lines)
				{
					Line.TrimStartAndEndInline();
					if (!Line.IsEmpty() && !Line.StartsWith(TEXT("#")))
					{
						ApplyOverride(Graph, Line);
					}
				}
			}
			else if (Args[i].Equals(TEXT("bake"), ESearchCase::IgnoreCase))
			{
				bBake = true;
			}
			else if (Args[i].Contains(TEXT("=")))
			{
				ApplyOverride(Graph, Args[i]);
			}
			else
			{
				Job->MeshType = Args[i];
			}
		}
		if (bBake)
		{
			BakeTrunkTextures(Graph);
		}
		Graph->Modify();
		PV->MarkPackageDirty();

		Queue.Add(Job);
		if (!bTicking)
		{
			bTicking = true;
			FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateStatic(&Tick), 0.1f);
		}
		UE_LOG(LogEWVegetation, Display, TEXT("[EW] PVExport in de wachtrij: %s (%d wachtend)"), *Job->MeshName, Queue.Num());
	}

	static void QuitWhenDone()
	{
		bQuitWhenDone = true;
		UE_LOG(LogEWVegetation, Display, TEXT("[EW] editor sluit als de PVExport-wachtrij leeg is"));
		if (!bTicking)
		{
			bTicking = true;
			FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateStatic(&Tick), 0.1f);
		}
	}

	static FAutoConsoleCommand QuitCmd(TEXT("ew.PVQuitWhenDone"), TEXT("Sluit de editor zodra alle ew.PVExport-opdrachten klaar zijn"),
		FConsoleCommandDelegate::CreateStatic(&QuitWhenDone));
	static FAutoConsoleCommand InfoCmd(TEXT("ew.PVInfo"),
		TEXT("ew.PVInfo <PVAsset>: nodes en instellingen van een Procedural Vegetation-graaf"),
		FConsoleCommandWithArgsDelegate::CreateStatic(&Info));
	static FAutoConsoleCommand ExportCmd(TEXT("ew.PVExport"),
		TEXT("ew.PVExport <PVAsset> <Map> <MeshNaam> [static|skeletal] [Node.Pad=Waarde ...]: genereren + exporteren"),
		FConsoleCommandWithArgsDelegate::CreateStatic(&Export));
}

// -EWExec="cmd1;cmd2": console-commando's na het opstarten van de editor (ook "py @Tools/Unreal/x.py --arg";
// @pad = pad in de projectmap).
// Nodig omdat -ExecCmds in de editor niet werkt en -ExecutePythonScript de editor meteen weer sluit.
class FEWVegetationToolsModule : public IModuleInterface
{
public:
	virtual void StartupModule() override
	{
		// Commandokanaal: staat Saved/EWCommands.txt er, dan worden de regels als console-commando uitgevoerd en
		// wordt het bestand verwijderd (zo kan een script een draaiende editor besturen; de MCP heeft geen console-tool)
		FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateLambda([](float) -> bool
		{
			const FString File = FPaths::ProjectSavedDir() / TEXT("EWCommands.txt");
			if (GEngine && FPaths::FileExists(File))
			{
				TArray<FString> Lines;
				FFileHelper::LoadFileToStringArray(Lines, *File);
				IFileManager::Get().Delete(*File);
				for (FString Line : Lines)
				{
					Line.TrimStartAndEndInline();
					if (!Line.IsEmpty() && !Line.StartsWith(TEXT("#")))
					{
						UE_LOG(LogEWVegetation, Display, TEXT("[EW] EWCommands: %s"), *Line);
						GEngine->Exec(nullptr, *Line);
					}
				}
			}
			return true;
		}), 1.0f);

		FString Exec;
		if (FParse::Value(FCommandLine::Get(), TEXT("EWExec="), Exec, /*bShouldStopOnSeparator=*/false))
		{
			Exec.TrimQuotesInline();
			FCoreDelegates::OnFEngineLoopInitComplete.AddLambda([Exec]()
			{
				// een paar ticks wachten zodat de editor (en Python) helemaal klaar zijn
				FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateLambda([Exec](float) -> bool
				{
					TArray<FString> Cmds;
					Exec.ParseIntoArray(Cmds, TEXT(";"), true);
					for (FString Cmd : Cmds)
					{
						Cmd.TrimStartAndEndInline();
						// "@pad/in/repo" -> "<projectmap>/pad/in/repo" tussen aanhalingstekens (de map heeft spaties)
						TArray<FString> Words;
						Cmd.ParseIntoArrayWS(Words);
						for (FString& W : Words)
						{
							if (W.StartsWith(TEXT("@")))
							{
								W = TEXT("\"") + FPaths::ConvertRelativePathToFull(FPaths::ProjectDir() / W.Mid(1)) + TEXT("\"");
							}
						}
						Cmd = FString::Join(Words, TEXT(" "));
						UE_LOG(LogEWVegetation, Display, TEXT("[EW] EWExec: %s"), *Cmd);
						GEngine->Exec(nullptr, *Cmd);
					}
					return false;
				}), 3.0f);
			});
		}
	}
};

IMPLEMENT_MODULE(FEWVegetationToolsModule, EWVegetationTools)
