// ew.Shot <opmerking> (2026-11-26, gebruiker: "een command dat een screenshot maakt, in de juiste map zet en voor jou de
// juiste data als titel geeft"): screenshot zonder UI naar Saved/Feedback/<datum>/ met speltijd, plek en opmerking in de
// bestandsnaam, plus een regel in Saved/Feedback/<datum>/lijst.md met alles wat Claude nodig heeft om de plek terug te
// vinden (camera-plek en -richting voor ew.Cam, speltijd/dag/weekdag/weer, NPC's in de buurt en wat ze doen).

#include "EWDailyRoutineComponent.h"
#include "EWFeelingsComponent.h"
#include "EWTimeWeatherSubsystem.h"
#include "Camera/PlayerCameraManager.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "ExoworldCore.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "Misc/DateTime.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "UnrealClient.h"

namespace EWFeedback
{
	static const TCHAR* WeekdayName(int32 D)
	{
		static const TCHAR* Names[] = { TEXT("zondag"), TEXT("maandag"), TEXT("dinsdag"), TEXT("woensdag"), TEXT("donderdag"),
			TEXT("vrijdag"), TEXT("zaterdag") };
		return D >= 0 && D < 7 ? Names[D] : TEXT("?");
	}

	static FString Slug(const FString& In)
	{
		FString Out;
		for (const TCHAR C : In)
		{
			Out.AppendChar(FChar::IsAlnum(C) ? FChar::ToLower(C) : TEXT('-'));
		}
		while (Out.ReplaceInline(TEXT("--"), TEXT("-")))
		{
		}
		Out = Out.Left(40);
		Out.RemoveFromStart(TEXT("-"));
		Out.RemoveFromEnd(TEXT("-"));
		return Out;
	}
}

static FAutoConsoleCommandWithWorldAndArgs GEWShotCommand(
	TEXT("ew.Shot"),
	TEXT("ew.Shot <opmerking> - screenshot (zonder UI) naar Saved/Feedback/<datum>/ + regel in lijst.md met plek, camera, speltijd, weer en NPC's in de buurt."),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		const APlayerController* PC = World ? World->GetFirstPlayerController() : nullptr;
		if (!PC || !PC->PlayerCameraManager)
		{
			return;
		}
		const FString Note = FString::Join(Args, TEXT(" "));
		const FVector Cam = PC->PlayerCameraManager->GetCameraLocation();
		const FRotator Rot = PC->PlayerCameraManager->GetCameraRotation();
		const APawn* Player = PC->GetPawn();
		const FVector Here = Player ? Player->GetActorLocation() : Cam;

		const UEWTimeWeatherSubsystem* TW = World->GetSubsystem<UEWTimeWeatherSubsystem>();
		const float Hour = TW ? TW->GetTimeOfDay() : 0.f;
		const int32 Day = TW ? TW->GetDayOfYear() : 0;
		const int32 Weekday = TW ? TW->GetWeekday() : -1;
		const FString Weather = TW ? StaticEnum<EEWWeather>()->GetNameStringByValue(static_cast<int64>(TW->GetWeather())) : TEXT("?");
		const int32 HH = FMath::FloorToInt(Hour);
		const int32 MM = FMath::FloorToInt((Hour - HH) * 60.f);

		// NPC's binnen 15 m van de speler (of de camera): naam, activiteit, afstand
		TArray<FString> Near;
		for (TActorIterator<APawn> It(World); It; ++It)
		{
			const UEWDailyRoutineComponent* R = It->FindComponentByClass<UEWDailyRoutineComponent>();
			const float Dist = FMath::Min(FVector::Dist(It->GetActorLocation(), Here), FVector::Dist(It->GetActorLocation(), Cam));
			if (!R || Dist > 1500.f)
			{
				continue;
			}
			const UEWFeelingsComponent* Fe = It->FindComponentByClass<UEWFeelingsComponent>();
			const FString Name = Fe && !Fe->SpeakerName.IsEmpty() ? Fe->SpeakerName.ToString() : It->GetName();
			Near.Add(FString::Printf(TEXT("%s (%s, %.0f m)"), *Name, *R->GetActivity().ToString(), Dist / 100.f));
		}

		const FDateTime Now = FDateTime::Now();
		const FString Dir = FPaths::ProjectSavedDir() / TEXT("Feedback") / Now.ToString(TEXT("%Y-%m-%d"));
		const FString Base = FString::Printf(TEXT("%s_dag%03d_%02d%02d_x%.0f_y%.0f%s%s"), *Now.ToString(TEXT("%H%M%S")), Day, HH, MM,
			Cam.X, Cam.Y, Note.IsEmpty() ? TEXT("") : TEXT("_"), *EWFeedback::Slug(Note));
		const FString File = FPaths::ConvertRelativePathToFull(Dir / (Base + TEXT(".png")));
		IFileManager::Get().MakeDirectory(*Dir, true);
		FScreenshotRequest::RequestScreenshot(File, false, false);

		const FString Line = FString::Printf(
			TEXT("- **%s** — `%s`\n  - speltijd %02d:%02d, dag %d (%s), weer %s\n  - camera `ew.Cam %.0f %.0f %.0f %.0f %.0f`; speler (%.0f, %.0f, %.0f)\n  - NPC's in de buurt: %s\n"),
			Note.IsEmpty() ? TEXT("(geen opmerking)") : *Note, *FPaths::GetCleanFilename(File), HH, MM, Day, EWFeedback::WeekdayName(Weekday),
			*Weather, Cam.X, Cam.Y, Cam.Z, Rot.Pitch, Rot.Yaw, Here.X, Here.Y, Here.Z,
			Near.Num() ? *FString::Join(Near, TEXT(", ")) : TEXT("geen"));
		const FString List = Dir / TEXT("lijst.md");
		if (!FPaths::FileExists(List))
		{
			FFileHelper::SaveStringToFile(FString::Printf(TEXT("# Feedback %s\n\n"), *Now.ToString(TEXT("%Y-%m-%d"))), *List,
				FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
		}
		FFileHelper::SaveStringToFile(Line, *List, FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM, &IFileManager::Get(), FILEWRITE_Append);
		UE_LOG(LogExoworld, Display, TEXT("[EW] feedback: %s"), *File);
	}));
