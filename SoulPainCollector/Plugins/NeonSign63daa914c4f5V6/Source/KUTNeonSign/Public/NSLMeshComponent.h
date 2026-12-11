// Copyright KATSU 2026 All Rights Reserved.

#pragma once

#include "CoreMinimal.h"
#include "ProceduralMeshComponent.h"
#include "NSLMeshComponent.generated.h"

/**
 * Procedural mesh that does NOT write its generated vertices into the level file.
 * The geometry is rebuilt from the sign settings when the level loads (small level files, fast saving).
 */
UCLASS(ClassGroup = (Rendering))
class KUTNEONSIGN_API UNSLMeshComponent : public UProceduralMeshComponent
{
	GENERATED_BODY()

public:
	virtual void Serialize(FArchive& Ar) override;

	/** True when at least one section has vertices. */
	bool HasMeshData();
};
