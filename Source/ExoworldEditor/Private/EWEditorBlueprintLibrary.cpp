#include "EWEditorBlueprintLibrary.h"

#include "Engine/Blueprint.h"
#include "Kismet2/BlueprintEditorUtils.h"
#include "Kismet2/KismetEditorUtilities.h"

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
