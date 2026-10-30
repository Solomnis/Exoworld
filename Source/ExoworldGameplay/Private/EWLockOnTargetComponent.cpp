#include "EWLockOnTargetComponent.h"

TArray<TWeakObjectPtr<UEWLockOnTargetComponent>> UEWLockOnTargetComponent::Registry;

UEWLockOnTargetComponent::UEWLockOnTargetComponent()
{
	PrimaryComponentTick.bCanEverTick = false;
}

void UEWLockOnTargetComponent::OnRegister()
{
	Super::OnRegister();
	Registry.AddUnique(this);
}

void UEWLockOnTargetComponent::OnUnregister()
{
	Registry.Remove(this);
	Super::OnUnregister();
}

void UEWLockOnTargetComponent::GetTargetsInWorld(const UWorld* World, TArray<UEWLockOnTargetComponent*>& OutTargets)
{
	Registry.RemoveAll([](const TWeakObjectPtr<UEWLockOnTargetComponent>& Target) { return !Target.IsValid(); });
	for (const TWeakObjectPtr<UEWLockOnTargetComponent>& Target : Registry)
	{
		if (Target->GetWorld() == World && Target->bCanBeTargeted)
		{
			OutTargets.Add(Target.Get());
		}
	}
}
