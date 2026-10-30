#include "EWItemDefinition.h"

FPrimaryAssetId UEWItemDefinition::GetPrimaryAssetId() const
{
	return FPrimaryAssetId(TEXT("EWItem"), GetFName());
}
