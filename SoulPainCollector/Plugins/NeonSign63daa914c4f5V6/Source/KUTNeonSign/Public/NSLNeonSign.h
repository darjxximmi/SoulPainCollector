// Copyright KATSU 2026 All Rights Reserved.

#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "NSLTypes.h"
#include "NSLNeonSign.generated.h"

class UNSLMeshComponent;
class UMaterialInterface;
class UMaterialInstanceDynamic;
class UPointLightComponent;

DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(FNSLSignEvent, ANSLNeonSign*, Sign);

/**
 * A neon sign made from text: type the text, pick a lettering style and a colour.
 * Light patterns run in the material; the sign can be turned on and off from Blueprint or Sequencer.
 */
UCLASS(BlueprintType, meta = (DisplayName = "Neon Sign"))
class KUTNEONSIGN_API ANSLNeonSign : public AActor
{
	GENERATED_BODY()

public:
	ANSLNeonSign();

	virtual void OnConstruction(const FTransform& Transform) override;
	virtual void PostRegisterAllComponents() override;
	virtual void BeginPlay() override;
	virtual void Tick(float DeltaSeconds) override;
	virtual bool ShouldTickIfViewportsOnly() const override { return true; }
#if WITH_EDITOR
	virtual void PostEditChangeProperty(FPropertyChangedEvent& Event) override;
#endif

	// ---------------- Neon Sign (main) ----------------

	/** Text to write in neon. Shift+Enter for a new line. Letters A-Z a-z, numbers and the usual signs. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Neon Sign", meta = (MultiLine = true))
	FString Text = TEXT("OPEN");

	/** Lettering style. Script joins the letters of a word into one tube. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Neon Sign")
	ENSLFont Font = ENSLFont::Retro;

	/** Height of the capital letters (cm). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Neon Sign", meta = (ClampMin = "1.0", UIMin = "5.0", UIMax = "500.0"))
	float TextHeight = 60.0f;

	/** Colour of the light. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Interp, Category = "Neon Sign")
	FLinearColor Color = FLinearColor(1.0f, 0.1f, 0.45f, 1.0f);

	/** Brightness of the tube (bloom makes it glow). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Interp, Category = "Neon Sign", meta = (ClampMin = "0.0", UIMax = "100.0"))
	float Brightness = 12.0f;

	/** Power. Turning it on plays the pattern from the start (Flicker On, Type On). Can be keyed in Sequencer. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Interp, Category = "Neon Sign")
	bool bOn = true;

	/** How the sign lights. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Neon Sign")
	ENSLPattern Pattern = ENSLPattern::Steady;

	/** Blink: blinks per second. Type On: letters per second. Flicker On / Broken Letter: how fast it flickers. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Interp, Category = "Neon Sign", meta = (ClampMin = "0.05", UIMax = "10.0"))
	float Speed = 1.0f;

	// ---------------- Pattern ----------------

	/** Blink: part of each blink the sign is on (0-1). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Neon Sign|Pattern", meta = (ClampMin = "0.05", ClampMax = "0.95"))
	float BlinkOnPart = 0.6f;

	/** Broken Letter: which letter flickers (0 = first). -1 = picked from the Seed. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Neon Sign|Pattern", meta = (ClampMin = "-1"))
	int32 BrokenLetter = -1;

	/** Type On: start again after all letters are lit and Hold Time has passed. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Neon Sign|Pattern")
	bool bLoopTypeOn = true;

	/** Type On: seconds the whole text stays lit before it starts again. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Neon Sign|Pattern", meta = (ClampMin = "0.0", UIMax = "10.0", EditCondition = "bLoopTypeOn"))
	float HoldTime = 2.0f;

	/** Plays the turn-on (Flicker On, Type On) when the game starts. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Neon Sign|Pattern")
	bool bTurnOnAtStart = true;

	/** Changes the random flicker. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Neon Sign|Pattern")
	int32 Seed = 0;

	/** How bright an unlit tube still looks (0 = black). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Neon Sign|Pattern", meta = (ClampMin = "0.0", ClampMax = "0.5"))
	float OffLevel = 0.01f;

	// ---------------- Lettering ----------------

	/** Space between letters (relative to the letter height). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Neon Sign|Lettering", meta = (UIMin = "0.0", UIMax = "1.0"))
	float LetterSpacing = 0.22f;

	/** Extra space between lines (relative to the letter height). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Neon Sign|Lettering", meta = (UIMin = "0.0", UIMax = "2.0"))
	float LineSpacing = 0.5f;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Neon Sign|Lettering")
	ENSLTextAlign TextAlign = ENSLTextAlign::Center;

	/** Rounds sharp corners like bent glass (cm). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Neon Sign|Lettering", meta = (ClampMin = "0.0", UIMax = "30.0"))
	float CornerRadius = 4.0f;

	/** Extra points between the font points for smooth curves (0 = off). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Neon Sign|Lettering", meta = (ClampMin = "0", ClampMax = "6"))
	int32 CurveSmoothing = 2;

	// ---------------- Tube ----------------

	/** Radius of the glowing tube (cm). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Neon Sign|Tube", meta = (ClampMin = "0.05", UIMin = "0.2", UIMax = "10.0"))
	float TubeRadius = 1.2f;

	/** Adds a clear glass tube around the glowing core. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Neon Sign|Tube")
	bool bShowGlass = true;

	/** Glass radius relative to the tube radius. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Neon Sign|Tube", meta = (ClampMin = "1.0", UIMax = "4.0", EditCondition = "bShowGlass"))
	float GlassRadiusScale = 1.7f;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Neon Sign|Tube", meta = (EditCondition = "bShowGlass"))
	FLinearColor GlassColor = FLinearColor(0.8f, 0.9f, 1.0f, 1.0f);

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Neon Sign|Tube", meta = (ClampMin = "0.0", ClampMax = "1.0", EditCondition = "bShowGlass"))
	float GlassOpacity = 0.06f;

	/** Number of sides around the tube. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Neon Sign|Tube", AdvancedDisplay, meta = (ClampMin = "3", ClampMax = "32"))
	int32 RadialSegments = 10;

	/** Distance between mesh rings along the tube (cm). Smaller = smoother. */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Neon Sign|Tube", AdvancedDisplay, meta = (ClampMin = "0.5", UIMax = "20.0"))
	float SampleSpacing = 3.0f;

	// ---------------- Light ----------------

	/** Adds a light in front of the sign that lights the wall and floor around it (follows the pattern). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Neon Sign|Light")
	bool bCastLight = true;

	/** Brightness of that light (candela). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Interp, Category = "Neon Sign|Light", meta = (ClampMin = "0.0", UIMax = "200.0", EditCondition = "bCastLight"))
	float LightIntensity = 8.0f;

	/** How far the light reaches (cm). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Neon Sign|Light", meta = (ClampMin = "10.0", UIMax = "3000.0", EditCondition = "bCastLight"))
	float LightRadius = 400.0f;

	/** Distance of the light in front of the sign (cm). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Neon Sign|Light", meta = (ClampMin = "0.0", UIMax = "200.0", EditCondition = "bCastLight"))
	float LightDistance = 60.0f;

	// ---------------- Time ----------------

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Neon Sign|Time")
	ENSLTimeSource TimeSource = ENSLTimeSource::Automatic;

	/** Seconds, used when Time Source is Manual. Key it in Sequencer (0 at the first frame, the length at the last). */
	UPROPERTY(EditAnywhere, BlueprintReadOnly, Interp, Category = "Neon Sign|Time", meta = (EditCondition = "TimeSource == ENSLTimeSource::Manual"))
	float ManualTime = 0.0f;

	// ---------------- Materials ----------------

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Neon Sign|Materials", AdvancedDisplay)
	TSoftObjectPtr<UMaterialInterface> CoreMaterial;

	UPROPERTY(EditAnywhere, BlueprintReadOnly, Category = "Neon Sign|Materials", AdvancedDisplay)
	TSoftObjectPtr<UMaterialInterface> GlassMaterial;

	// ---------------- Events ----------------

	/** Called when the sign is turned on. */
	UPROPERTY(BlueprintAssignable, Category = "Neon Sign")
	FNSLSignEvent OnTurnedOn;

	/** Called when the sign is turned off. */
	UPROPERTY(BlueprintAssignable, Category = "Neon Sign")
	FNSLSignEvent OnTurnedOff;

	// ---------------- Blueprint ----------------

	UFUNCTION(BlueprintCallable, Category = "Neon Sign")
	void TurnOn();

	UFUNCTION(BlueprintCallable, Category = "Neon Sign")
	void TurnOff();

	UFUNCTION(BlueprintCallable, Category = "Neon Sign")
	void Toggle();

	/** Changes the text and rebuilds the tubes (works while playing). */
	UFUNCTION(BlueprintCallable, Category = "Neon Sign")
	void SetText(const FString& NewText);

	UFUNCTION(BlueprintCallable, Category = "Neon Sign")
	void SetColor(FLinearColor NewColor);

	UFUNCTION(BlueprintCallable, Category = "Neon Sign")
	void SetPattern(ENSLPattern NewPattern);

	/** Plays the turn-on again (Flicker On, Type On) - a button in the Details panel. */
	UFUNCTION(BlueprintCallable, CallInEditor, Category = "Neon Sign")
	void ReplayTurnOn();

	/** Rebuilds the tubes. */
	UFUNCTION(BlueprintCallable, Category = "Neon Sign")
	void RebuildSign();

	/** Number of letters with tubes. */
	UFUNCTION(BlueprintPure, Category = "Neon Sign")
	int32 GetLetterCount() const { return LetterCount; }

	/** How much of the sign is lit right now (0-1), as used for the light. */
	UFUNCTION(BlueprintPure, Category = "Neon Sign")
	float GetLitAmount() const { return LitAmount; }

protected:
	UPROPERTY()
	TObjectPtr<USceneComponent> SceneRoot;

	UPROPERTY()
	TObjectPtr<UNSLMeshComponent> CoreMesh;

	UPROPERTY()
	TObjectPtr<UNSLMeshComponent> GlassMesh;

	UPROPERTY()
	TObjectPtr<UPointLightComponent> Light;

	UPROPERTY(Transient)
	TObjectPtr<UMaterialInstanceDynamic> CoreMID;

	UPROPERTY(Transient)
	TObjectPtr<UMaterialInstanceDynamic> GlassMID;

	UPROPERTY(VisibleAnywhere, Category = "Neon Sign", AdvancedDisplay)
	int32 LetterCount = 1;

private:
	void ApplyMaterials();
	void RecoverMaterialInstances();
	void UpdatePattern();
	float GetClock() const;
	int32 GetBrokenIndex() const;
	float EvalLit(float Clock, float SinceOn) const;

	bool bRebuilding = false;
	bool bLastOn = true;
	bool bHaveLastOn = false;
	/** Clock value when the sign was last turned on (-1e6 = long ago: no turn-on effect). */
	float OnStartClock = -1000000.0f;
	float EditorClock = 0.0f;
	float LitAmount = 1.0f;
	FVector SignCenter = FVector::ZeroVector;
};
