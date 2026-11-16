#pragma once

#include "CoreMinimal.h"
#include "Blueprint/UserWidget.h"
#include "GameFramework/Actor.h"
#include "EWReadable.generated.h"

class APawn;
class APlayerController;
class UEWInteractableComponent;
class UStaticMeshComponent;
class UTextBlock;

/**
 * Leespaneel midden in beeld: perkamentkleurig vlak met donkere tekst, titel groter. In C++ opgebouwd
 * (zoals UEWInteractionPromptWidget); de echte UI-stijl komt in de UI-fase.
 */
UCLASS()
class EXOWORLDGAMEPLAY_API UEWReadPanelWidget : public UUserWidget
{
	GENERATED_BODY()

public:
	void SetContent(const FText& Title, const FText& Body);

protected:
	virtual TSharedRef<SWidget> RebuildWidget() override;

private:
	UPROPERTY(Transient)
	TObjectPtr<UTextBlock> TitleLabel;

	UPROPERTY(Transient)
	TObjectPtr<UTextBlock> BodyLabel;
};

/**
 * Iets om te lezen (plakkaat, brief, opschrift) - dialoog-v0, 2026-11-16.
 * De interactie ("Lezen <naam>") loopt via het gewone systeem (UEWInteractableComponent "Interact").
 * Bij lezen: leespaneel midden in beeld; sluiten met de interactietoets (E), Escape, of door verder dan
 * CloseDistance weg te lopen. De speler kan blijven bewegen.
 *
 * Tekst: Title/Body direct, of via TextKey uit `Config/EWGesprekken.json` -> "readables" (zie FEWConversationData).
 * Python: unreal.EWReadable; properties title, body, prompt_name, text_key, fact_on_read; mesh via
 * get_component_by_class(unreal.StaticMeshComponent). Console: ew.TestRead [naam-deel].
 */
UCLASS(ClassGroup = (Exoworld))
class EXOWORLDGAMEPLAY_API AEWReadable : public AActor
{
	GENERATED_BODY()

public:
	AEWReadable();

	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Readable")
	FText Title;

	/** Meerdere alinea's: scheiden met een witregel. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Readable", meta = (MultiLine = true))
	FText Body;

	/** Naam in de prompt ("Lezen Plakkaat"); leeg = de titel. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Readable")
	FText PromptName;

	/** Sleutel onder "readables" in Config/EWGesprekken.json; gevonden tekst gaat boven Title/Body/PromptName. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Readable")
	FName TextKey;

	/** Wereldfeit dat bij het lezen op 1 gaat (leeg = geen). */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Readable")
	FName FactOnRead;

	/** Verder dan dit van de tekst weg = paneel dicht. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Readable", meta = (ClampMin = 0, Units = "cm"))
	float CloseDistance = 300.f;

	UFUNCTION(BlueprintCallable, Category = "Readable")
	void Open(AActor* Reader);

	UFUNCTION(BlueprintCallable, Category = "Readable")
	void Close();

	UFUNCTION(BlueprintPure, Category = "Readable")
	bool IsOpen() const { return Panel != nullptr; }

	/** Sluit het open leespaneel in deze wereld; true als er een open was (dan verbruikt het de interactietoets). */
	static bool CloseOpenReadable(const UWorld* World);

	UStaticMeshComponent* GetMesh() const { return Mesh; }
	UEWInteractableComponent* GetInteractable() const { return Interactable; }

protected:
	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type EndPlayReason) override;
	virtual void Tick(float DeltaSeconds) override;

private:
	UFUNCTION()
	void HandleInteracted(UEWInteractableComponent* Source, AActor* InteractingActor);

	/** Tekst uit het JSON-bestand en de prompt-naam toepassen. */
	void ApplyText();

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Components", meta = (AllowPrivateAccess = "true"))
	TObjectPtr<UStaticMeshComponent> Mesh;

	UPROPERTY(VisibleAnywhere, BlueprintReadOnly, Category = "Components", meta = (AllowPrivateAccess = "true"))
	TObjectPtr<UEWInteractableComponent> Interactable;

	UPROPERTY(Transient)
	TObjectPtr<UEWReadPanelWidget> Panel;

	TWeakObjectPtr<APawn> Reader;
	TWeakObjectPtr<APlayerController> ReaderController;
	/** Sluiten bij weglopen (niet als het paneel zonder lezer geopend is, bv. ew.TestRead van ver weg). */
	bool bCheckDistance = false;

	/** Het paneel dat nu open is (een tegelijk). */
	static TWeakObjectPtr<AEWReadable> OpenReadable;
};
