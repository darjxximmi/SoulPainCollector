// Copyright KATSU 2026 All Rights Reserved.

#include "NSLMeshComponent.h"
#include "UObject/PropertyPortFlags.h"

void UNSLMeshComponent::Serialize(FArchive& Ar)
{
	const bool bStrip = Ar.IsSaving() && Ar.IsPersistent() && !Ar.IsTransacting() && !Ar.IsObjectReferenceCollector() && !(Ar.GetPortFlags() & PPF_Duplicate);
	if (!bStrip)
	{
		Super::Serialize(Ar);
		return;
	}

	// Move the generated buffers out while saving so they are not written to disk.
	// The render proxy keeps its own copy, so nothing changes on screen.
	const int32 Num = GetNumSections();
	TArray<TArray<FProcMeshVertex>> StashV;
	TArray<TArray<uint32>> StashI;
	StashV.SetNum(Num);
	StashI.SetNum(Num);
	for (int32 i = 0; i < Num; ++i)
	{
		if (FProcMeshSection* S = GetProcMeshSection(i))
		{
			StashV[i] = MoveTemp(S->ProcVertexBuffer);
			StashI[i] = MoveTemp(S->ProcIndexBuffer);
			S->ProcVertexBuffer.Reset();
			S->ProcIndexBuffer.Reset();
		}
	}

	Super::Serialize(Ar);

	for (int32 i = 0; i < Num; ++i)
	{
		if (FProcMeshSection* S = GetProcMeshSection(i))
		{
			S->ProcVertexBuffer = MoveTemp(StashV[i]);
			S->ProcIndexBuffer = MoveTemp(StashI[i]);
		}
	}
}

bool UNSLMeshComponent::HasMeshData()
{
	for (int32 i = 0; i < GetNumSections(); ++i)
	{
		if (const FProcMeshSection* S = GetProcMeshSection(i))
		{
			if (S->ProcVertexBuffer.Num() > 0)
			{
				return true;
			}
		}
	}
	return false;
}
