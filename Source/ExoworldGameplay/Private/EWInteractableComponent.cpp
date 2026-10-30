#include "EWInteractableComponent.h"

TArray<TWeakObjectPtr<UEWInteractableComponent>> UEWInteractableComponent::Registry;

UEWInteractableComponent::UEWInteractableComponent()
{
	PrimaryComponentTick.bCanEverTick = false;
}

void UEWInteractableComponent::Interact(AActor* Instigator)
{
	if (bEnabled)
	{
		OnInteracted.Broadcast(this, Instigator);
	}
}

FText UEWInteractableComponent::GetPromptText() const
{
	if (ObjectName.IsEmpty())
	{
		return ActionText;
	}
	return FText::Format(NSLOCTEXT("Exoworld", "InteractPrompt", "{0} {1}"), ActionText, ObjectName);
}

void UEWInteractableComponent::OnRegister()
{
	Super::OnRegister();
	Registry.AddUnique(this);
}

void UEWInteractableComponent::OnUnregister()
{
	Registry.Remove(this);
	Super::OnUnregister();
}

void UEWInteractableComponent::GetInteractablesInWorld(const UWorld* World, TArray<UEWInteractableComponent*>& Out)
{
	Registry.RemoveAll([](const TWeakObjectPtr<UEWInteractableComponent>& Item) { return !Item.IsValid(); });
	for (const TWeakObjectPtr<UEWInteractableComponent>& Item : Registry)
	{
		if (Item->GetWorld() == World && Item->bEnabled)
		{
			Out.Add(Item.Get());
		}
	}
}
