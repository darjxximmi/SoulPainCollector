// Copyright KATSU 2026 All Rights Reserved.

#pragma once

#include "CoreMinimal.h"
#include "NSLTypes.generated.h"

/** Lettering style. */
UENUM(BlueprintType)
enum class ENSLFont : uint8
{
	/** Simple single-line letters. */
	Sans = 0		UMETA(DisplayName = "Sans"),
	/** Rounded retro letters. */
	Retro = 1		UMETA(DisplayName = "Retro"),
	/** Joined handwriting: each word is one tube. */
	Script = 2		UMETA(DisplayName = "Script"),
	/** Traces the outline of bold letters. */
	BoldOutline = 3	UMETA(DisplayName = "Bold Outline")
};

UENUM(BlueprintType)
enum class ENSLTextAlign : uint8
{
	Left,
	Center,
	Right
};

/** How the sign lights. The numbers are read by the M_NSL_Core material. */
UENUM(BlueprintType)
enum class ENSLPattern : uint8
{
	/** Always on. */
	Steady = 0			UMETA(DisplayName = "Steady"),
	/** Sputters for a moment when it is turned on, then stays on. */
	FlickerOn = 1		UMETA(DisplayName = "Flicker On"),
	/** On and off. Speed = blinks per second. */
	Blink = 2			UMETA(DisplayName = "Blink"),
	/** One letter is broken and flickers, the rest stay on. */
	BrokenLetter = 3	UMETA(DisplayName = "Broken Letter"),
	/** The letters light one after another. Speed = letters per second. */
	TypeOn = 4			UMETA(DisplayName = "Type On")
};

/** Which clock drives the patterns. */
UENUM(BlueprintType)
enum class ENSLTimeSource : uint8
{
	/** Game time while playing, a running clock in the editor. */
	Automatic		UMETA(DisplayName = "Automatic"),
	/** Manual Time (key it in Sequencer: Movie Render Queue renders the same every time). */
	Manual			UMETA(DisplayName = "Manual")
};
