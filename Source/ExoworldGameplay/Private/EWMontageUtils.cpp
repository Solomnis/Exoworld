#include "EWMontageUtils.h"

#include "Animation/AnimMontage.h"
#include "Animation/AnimSequenceBase.h"

UAnimMontage* EWMontage::Build(TConstArrayView<FEWMontagePart> Parts, float BlendIn, float BlendOut)
{
	if (Parts.IsEmpty() || !Parts[0].Animation)
	{
		return nullptr;
	}

	UAnimSequenceBase* First = Parts[0].Animation;
	UAnimMontage* Montage = NewObject<UAnimMontage>();
	Montage->SetSkeleton(First->GetSkeleton());
	FSlotAnimationTrack& Track = Montage->SlotAnimTracks[0];
	Track.SlotName = TEXT("DefaultSlot");

	float Position = 0.f;
	for (const FEWMontagePart& Part : Parts)
	{
		if (!Part.Animation)
		{
			continue;
		}
		FAnimSegment Segment;
		Segment.SetAnimReference(Part.Animation, true);
		const float Length = Part.Animation->GetPlayLength();
		Segment.AnimStartTime = FMath::Clamp(Part.Start, 0.f, Length);
		Segment.AnimEndTime = Part.End > Segment.AnimStartTime ? FMath::Min(Part.End, Length) : Length;
		Segment.LoopingCount = FMath::Max(Part.Loops, 1);
		Segment.StartPos = Position;
		Position += Segment.GetLength();
		Track.AnimTrack.AnimSegments.Add(Segment);
	}

	// SequenceLength is beschermd; SetCompositeLength zet hem
	Montage->SetCompositeLength(Position);

	FCompositeSection Section;
	Section.SectionName = TEXT("Default");
	Section.Link(First, First->GetPlayLength());
	Section.SetTime(0.f);
	Montage->CompositeSections.Add(Section);

	Montage->BlendIn.SetBlendTime(BlendIn);
	Montage->BlendOut.SetBlendTime(BlendOut);
	return Montage;
}
