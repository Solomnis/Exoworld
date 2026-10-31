#pragma once

#include "CoreMinimal.h"

class UAnimMontage;
class UAnimSequenceBase;

/** Eén stuk van een montage: (een deel van) een animatie, eventueel een aantal keer herhaald. */
struct FEWMontagePart
{
	UAnimSequenceBase* Animation = nullptr;
	/** Seconden in de animatie; End 0 = tot het eind. */
	float Start = 0.f;
	float End = 0.f;
	int32 Loops = 1;
};

namespace EWMontage
{
	/**
	 * Bouwt een dynamische montage op de DefaultSlot uit achter elkaar gezette stukken, zoals
	 * PlaySlotAnimationAsDynamicMontage dat met één animatie doet. Zo kun je bijv. hurken + opstaan of
	 * gaan zitten + een herhaalde zit-loop als één montage afspelen.
	 */
	EXOWORLDGAMEPLAY_API UAnimMontage* Build(TConstArrayView<FEWMontagePart> Parts, float BlendIn, float BlendOut);
}
