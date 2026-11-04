#pragma once

#include "CoreMinimal.h"
#include "Modules/ModuleInterface.h"

EXOWORLDCORE_API DECLARE_LOG_CATEGORY_EXTERN(LogExoworld, Log, All);

class FExoworldCoreModule : public IModuleInterface
{
public:
	virtual void StartupModule() override;
	virtual void ShutdownModule() override;

private:
	FDelegateHandle PostEngineInitHandle;
	FDelegateHandle PostWorldInitHandle;
};
