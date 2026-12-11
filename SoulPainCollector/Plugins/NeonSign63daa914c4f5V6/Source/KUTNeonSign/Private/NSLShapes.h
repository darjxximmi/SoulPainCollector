// Copyright KATSU 2026 All Rights Reserved.

#pragma once

#include "CoreMinimal.h"
#include "NSLTypes.h"

/** A 2D poly-line. X = right, Y = up. */
struct FNSLStroke2D
{
	TArray<FVector2D> Points;
	/** Letter index per point. Same size as Points. */
	TArray<float> Letters;
	bool bClosed = false;
};

namespace NSLShapes
{
	/** Builds neon lettering centred on the origin. Height = capital letter height in cm. */
	void BuildText(const FString& Text, double Height, double LetterSpacing, double LineSpacing,
		ENSLTextAlign Align, ENSLFont Font, TArray<FNSLStroke2D>& OutStrokes);

	/** Smooths curves with Catmull-Rom points; corners sharper than CornerAngleDeg stay sharp. */
	void SmoothStroke(FNSLStroke2D& Stroke, int32 Subdivisions, double CornerAngleDeg = 40.0);

	/** Rounds sharp corners with the given radius (cm), like bent glass. */
	void FilletCorners(FNSLStroke2D& Stroke, double Radius);
}
