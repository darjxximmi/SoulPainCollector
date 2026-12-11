// Copyright KATSU 2026 All Rights Reserved.

#include "NSLNeonSign.h"
#include "NSLShapes.h"
#include "NSLMeshComponent.h"
#include "Components/PointLightComponent.h"
#include "Materials/MaterialInterface.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Engine/World.h"

namespace
{
	struct FTubeMeshData
	{
		TArray<FVector> Vertices;
		TArray<int32> Triangles;
		TArray<FVector> Normals;
		TArray<FVector2D> UV0;
		TArray<FVector2D> UV1;
		TArray<FVector2D> UV2;
		TArray<FVector2D> UV3;
		TArray<FColor> Colors;
		TArray<FProcMeshTangent> Tangents;
	};

	/** Removes duplicate points and subdivides long segments. Letters (optional) follow the points. */
	void Densify(const TArray<FVector>& In, const TArray<float>& InLetters, bool bClosed, double MaxStep,
		TArray<FVector>& Out, TArray<float>& OutLetters)
	{
		const bool bL = (InLetters.Num() == In.Num());
		TArray<FVector> Clean;
		TArray<float> CleanL;
		for (int32 i = 0; i < In.Num(); ++i)
		{
			if (Clean.Num() == 0 || FVector::DistSquared(Clean.Last(), In[i]) > 1e-4)
			{
				Clean.Add(In[i]);
				CleanL.Add(bL ? InLetters[i] : 0.0f);
			}
		}
		if (bClosed && Clean.Num() > 2 && FVector::DistSquared(Clean[0], Clean.Last()) <= 1e-4)
		{
			Clean.Pop();
			CleanL.Pop();
		}
		Out.Reset();
		OutLetters.Reset();
		const int32 N = Clean.Num();
		if (N < 2)
		{
			return;
		}
		const int32 SegCount = bClosed ? N : N - 1;
		for (int32 i = 0; i < SegCount; ++i)
		{
			const FVector A = Clean[i];
			const FVector B = Clean[(i + 1) % N];
			const int32 Steps = FMath::Max(1, FMath::CeilToInt(FVector::Dist(A, B) / MaxStep));
			for (int32 k = 0; k < Steps; ++k)
			{
				Out.Add(FMath::Lerp(A, B, (double)k / (double)Steps));
				// Switch letter at the middle of a segment that crosses a letter boundary
				OutLetters.Add((k * 2 < Steps) ? CleanL[i] : CleanL[(i + 1) % N]);
			}
		}
		// Closed: repeat the first point to close the ring. Open: add the last point.
		Out.Add(bClosed ? Clean[0] : Clean.Last());
		OutLetters.Add(bClosed ? CleanL[0] : CleanL.Last());
	}

	/** Builds one tube along the points (already densified). Appends to Mesh. */
	void BuildTubeSection(const TArray<FVector>& Pts, bool bClosed, double Radius, int32 Radial,
		double StartDist, double TotalLen, int32 StrokeIndex, bool bCaps, FTubeMeshData& M,
		const TArray<float>* Letters = nullptr)
	{
		auto LetterAt = [&](int32 Idx) -> double
		{
			return (Letters && Letters->IsValidIndex(Idx)) ? (double)(*Letters)[Idx] : (double)StrokeIndex;
		};
		const int32 N = Pts.Num();
		if (N < 2)
		{
			return;
		}

		// Tangents
		TArray<FVector> T;
		T.SetNum(N);
		for (int32 i = 0; i < N; ++i)
		{
			FVector D;
			if (bClosed)
			{
				// Pts[N-1] == Pts[0]
				const FVector Prev = (i == 0) ? Pts[N - 2] : Pts[i - 1];
				const FVector Next = (i == N - 1) ? Pts[1] : Pts[i + 1];
				D = Next - Prev;
			}
			else if (i == 0)
			{
				D = Pts[1] - Pts[0];
			}
			else if (i == N - 1)
			{
				D = Pts[N - 1] - Pts[N - 2];
			}
			else
			{
				D = (Pts[i + 1] - Pts[i]).GetSafeNormal() + (Pts[i] - Pts[i - 1]).GetSafeNormal();
			}
			T[i] = D.GetSafeNormal();
			if (T[i].IsNearlyZero())
			{
				T[i] = (i > 0) ? T[i - 1] : FVector::ForwardVector;
			}
		}

		// Parallel-transport frames
		TArray<FVector> Nrm;
		Nrm.SetNum(N);
		{
			const FVector Ref = (FMath::Abs(FVector::DotProduct(T[0], FVector::UpVector)) < 0.95) ? FVector::UpVector : FVector::ForwardVector;
			Nrm[0] = FVector::CrossProduct(Ref, T[0]).GetSafeNormal();
			for (int32 i = 1; i < N; ++i)
			{
				const FQuat Q = FQuat::FindBetweenNormals(T[i - 1], T[i]);
				FVector V = Q.RotateVector(Nrm[i - 1]);
				V = (V - T[i] * FVector::DotProduct(V, T[i])).GetSafeNormal();
				Nrm[i] = V.IsNearlyZero() ? Nrm[i - 1] : V;
			}
		}

		const int32 Ring = Radial + 1;
		const int32 Base = M.Vertices.Num();
		double Dist = 0.0;
		for (int32 i = 0; i < N; ++i)
		{
			if (i > 0)
			{
				Dist += FVector::Dist(Pts[i], Pts[i - 1]);
			}
			// Keep the wall thickness on corners (miter)
			double Scale = 1.0;
			if (i > 0 && i < N - 1)
			{
				const FVector Seg = (Pts[i] - Pts[i - 1]).GetSafeNormal();
				Scale = 1.0 / FMath::Max(0.5, FVector::DotProduct(Seg, T[i]));
			}
			const FVector B = FVector::CrossProduct(T[i], Nrm[i]);
			const double U = (TotalLen > 0.0) ? (StartDist + Dist) / TotalLen : 0.0;
			for (int32 j = 0; j < Ring; ++j)
			{
				const double A = 2.0 * UE_DOUBLE_PI * (double)j / (double)Radial;
				const FVector Dir = Nrm[i] * FMath::Cos(A) + B * FMath::Sin(A);
				M.Vertices.Add(Pts[i] + Dir * Radius * Scale);
				M.Normals.Add(Dir);
				M.UV0.Add(FVector2D(U, (double)j / (double)Radial));
				M.UV1.Add(FVector2D(StartDist + Dist, (double)StrokeIndex));
				M.UV2.Add(FVector2D(LetterAt(i), 0.0));
				M.Tangents.Add(FProcMeshTangent(T[i], false));
			}
		}
		for (int32 i = 0; i < N - 1; ++i)
		{
			for (int32 j = 0; j < Radial; ++j)
			{
				const int32 V00 = Base + i * Ring + j;
				const int32 V01 = V00 + 1;
				const int32 V10 = V00 + Ring;
				const int32 V11 = V10 + 1;
				M.Triangles.Append({ V00, V10, V11, V00, V11, V01 });
			}
		}

		if (bCaps && !bClosed)
		{
			for (int32 End = 0; End < 2; ++End)
			{
				const int32 i = (End == 0) ? 0 : N - 1;
				const FVector CapN = (End == 0) ? -T[i] : T[i];
				const double U = (TotalLen > 0.0) ? (StartDist + (End == 0 ? 0.0 : Dist)) / TotalLen : 0.0;
				const FVector2D UVb(StartDist + (End == 0 ? 0.0 : Dist), (double)StrokeIndex);
				const int32 Center = M.Vertices.Num();
				M.Vertices.Add(Pts[i]);
				M.Normals.Add(CapN);
				M.UV0.Add(FVector2D(U, 0.5));
				M.UV1.Add(UVb);
				M.UV2.Add(FVector2D(LetterAt(i), 0.0));
				M.Tangents.Add(FProcMeshTangent(Nrm[i], false));
				const FVector B = FVector::CrossProduct(T[i], Nrm[i]);
				for (int32 j = 0; j < Ring; ++j)
				{
					const double A = 2.0 * UE_DOUBLE_PI * (double)j / (double)Radial;
					const FVector Dir = Nrm[i] * FMath::Cos(A) + B * FMath::Sin(A);
					M.Vertices.Add(Pts[i] + Dir * Radius);
					M.Normals.Add(CapN);
					M.UV0.Add(FVector2D(U, (double)j / (double)Radial));
					M.UV1.Add(UVb);
					M.UV2.Add(FVector2D(LetterAt(i), 0.0));
					M.Tangents.Add(FProcMeshTangent(Nrm[i], false));
				}
				for (int32 j = 0; j < Radial; ++j)
				{
					if (End == 0)
					{
						M.Triangles.Append({ Center, Center + 1 + j, Center + 2 + j });
					}
					else
					{
						M.Triangles.Append({ Center, Center + 2 + j, Center + 1 + j });
					}
				}
			}
		}
	}
}


namespace NSLParams
{
#define NSL_PARAM(Name) inline const FName& Name() { static const FName N(TEXT(#Name)); return N; }
	NSL_PARAM(NeonTime)
	NSL_PARAM(SinceOn)
	NSL_PARAM(Pattern)
	NSL_PARAM(Speed)
	NSL_PARAM(Color)
	NSL_PARAM(Intensity)
	NSL_PARAM(OffLevel)
	NSL_PARAM(Power)
	NSL_PARAM(TotalLetters)
	NSL_PARAM(Broken)
	NSL_PARAM(Duty)
	NSL_PARAM(Loop)
	NSL_PARAM(Hold)
	NSL_PARAM(Seed)
	NSL_PARAM(GlassColor)
	NSL_PARAM(GlassOpacity)
#undef NSL_PARAM

	/** Same hash as the material (frac(sin(x * 12.9898) * 43758.5453)). */
	inline float Hash(double X, double K = 12.9898)
	{
		const double V = FMath::Sin(X * K) * 43758.5453;
		return (float)(V - FMath::FloorToDouble(V));
	}
}

ANSLNeonSign::ANSLNeonSign()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.bStartWithTickEnabled = true;

	SceneRoot = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
	RootComponent = SceneRoot;

	CoreMesh = CreateDefaultSubobject<UNSLMeshComponent>(TEXT("CoreMesh"));
	CoreMesh->SetupAttachment(SceneRoot);
	CoreMesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	CoreMesh->SetCastShadow(false);
	CoreMesh->bUseAsyncCooking = true;

	GlassMesh = CreateDefaultSubobject<UNSLMeshComponent>(TEXT("GlassMesh"));
	GlassMesh->SetupAttachment(SceneRoot);
	GlassMesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	GlassMesh->SetCastShadow(false);
	GlassMesh->bUseAsyncCooking = true;

	Light = CreateDefaultSubobject<UPointLightComponent>(TEXT("Light"));
	Light->SetupAttachment(SceneRoot);
	Light->SetMobility(EComponentMobility::Movable);
	Light->SetCastShadows(false);
	Light->IntensityUnits = ELightUnits::Candelas;
	Light->SetIntensity(8.0f);
	Light->SetAttenuationRadius(400.0f);
	Light->SetRelativeLocation(FVector(60.0, 0.0, 0.0));

	CoreMaterial = TSoftObjectPtr<UMaterialInterface>(FSoftObjectPath(TEXT("/KUTNeonSign/Materials/M_NSL_Core.M_NSL_Core")));
	GlassMaterial = TSoftObjectPtr<UMaterialInterface>(FSoftObjectPath(TEXT("/KUTNeonSign/Materials/M_NSL_Glass.M_NSL_Glass")));
}

void ANSLNeonSign::OnConstruction(const FTransform& Transform)
{
	Super::OnConstruction(Transform);
	RebuildSign();
}

void ANSLNeonSign::PostRegisterAllComponents()
{
	Super::PostRegisterAllComponents();
	// The tube vertices are not stored in the level file: rebuild after loading.
	if (!bRebuilding && !IsTemplate() && CoreMesh && !CoreMesh->HasMeshData())
	{
		RebuildSign();
	}
	else if (!IsTemplate())
	{
		RecoverMaterialInstances();
	}
}

void ANSLNeonSign::BeginPlay()
{
	Super::BeginPlay();
	if (CoreMesh && !CoreMesh->HasMeshData())
	{
		RebuildSign();
	}
	else
	{
		RecoverMaterialInstances();
	}
	bLastOn = bOn;
	bHaveLastOn = true;
	OnStartClock = (bOn && bTurnOnAtStart) ? GetClock() : -1000000.0f;
	UpdatePattern();
}

void ANSLNeonSign::RecoverMaterialInstances()
{
	// The MID pointers are transient: in a duplicated world (Play In Editor, Movie Render Queue)
	// the meshes are copied but the pointers are not. Pick the copied instances up from the meshes.
	if (!CoreMID && CoreMesh)
	{
		CoreMID = Cast<UMaterialInstanceDynamic>(CoreMesh->GetMaterial(0));
		if (!CoreMID && CoreMesh->HasMeshData())
		{
			ApplyMaterials();
		}
	}
	if (!GlassMID && GlassMesh)
	{
		GlassMID = Cast<UMaterialInstanceDynamic>(GlassMesh->GetMaterial(0));
	}
}

#if WITH_EDITOR
void ANSLNeonSign::PostEditChangeProperty(FPropertyChangedEvent& Event)
{
	Super::PostEditChangeProperty(Event);
	UpdatePattern();
}
#endif

void ANSLNeonSign::RebuildSign()
{
	if (!CoreMesh || !GlassMesh || bRebuilding)
	{
		return;
	}
	TGuardValue<bool> Guard(bRebuilding, true);

	TArray<FNSLStroke2D> Strokes2D;
	NSLShapes::BuildText(Text, TextHeight, LetterSpacing, LineSpacing, TextAlign, Font, Strokes2D);

	const double Step = FMath::Max(0.5, (double)SampleSpacing);
	TArray<TArray<FVector>> Dense;
	TArray<TArray<float>> DenseLetters;
	TArray<bool> Closed;
	double Total = 0.0;
	float MaxLetter = 0.0f;
	FBox Bounds(ForceInit);
	for (FNSLStroke2D& S2 : Strokes2D)
	{
		NSLShapes::SmoothStroke(S2, CurveSmoothing);
		NSLShapes::FilletCorners(S2, CornerRadius);
		// Readable from the actor's front (+X): 2D X -> local -Y, 2D Y -> local Z
		TArray<FVector> Pts;
		for (const FVector2D& P : S2.Points)
		{
			Pts.Add(FVector(0.0, -P.X, P.Y));
		}
		if (S2.Letters.Num() != Pts.Num())
		{
			S2.Letters.Init(0.0f, Pts.Num());
		}
		TArray<FVector>& D = Dense.AddDefaulted_GetRef();
		TArray<float>& DL = DenseLetters.AddDefaulted_GetRef();
		Densify(Pts, S2.Letters, S2.bClosed, Step, D, DL);
		Closed.Add(S2.bClosed);
		for (const float Lt : DL)
		{
			MaxLetter = FMath::Max(MaxLetter, Lt);
		}
		for (int32 i = 0; i < D.Num(); ++i)
		{
			Bounds += D[i];
			if (i > 0)
			{
				Total += FVector::Dist(D[i], D[i - 1]);
			}
		}
	}
	LetterCount = FMath::Max(1, FMath::RoundToInt(MaxLetter) + 1);
	SignCenter = Bounds.IsValid ? Bounds.GetCenter() : FVector::ZeroVector;

	const int32 Radial = FMath::Clamp(RadialSegments, 3, 32);
	FTubeMeshData Core;
	FTubeMeshData Glass;
	double Start = 0.0;
	for (int32 s = 0; s < Dense.Num(); ++s)
	{
		BuildTubeSection(Dense[s], Closed[s], TubeRadius, Radial, Start, Total, s, true, Core, &DenseLetters[s]);
		if (bShowGlass)
		{
			BuildTubeSection(Dense[s], Closed[s], TubeRadius * GlassRadiusScale, Radial, Start, Total, s, true, Glass, &DenseLetters[s]);
		}
		for (int32 i = 1; i < Dense[s].Num(); ++i)
		{
			Start += FVector::Dist(Dense[s][i], Dense[s][i - 1]);
		}
	}

	CoreMesh->ClearAllMeshSections();
	GlassMesh->ClearAllMeshSections();
	if (Core.Vertices.Num() > 0)
	{
		CoreMesh->CreateMeshSection(0, Core.Vertices, Core.Triangles, Core.Normals, Core.UV0, Core.UV1, Core.UV2, Core.UV3, Core.Colors, Core.Tangents, false);
	}
	if (bShowGlass && Glass.Vertices.Num() > 0)
	{
		GlassMesh->CreateMeshSection(0, Glass.Vertices, Glass.Triangles, Glass.Normals, Glass.UV0, Glass.UV1, Glass.UV2, Glass.UV3, Glass.Colors, Glass.Tangents, false);
	}
	GlassMesh->SetVisibility(bShowGlass);
	ApplyMaterials();

	if (Light)
	{
		const double HalfWidth = Bounds.IsValid ? Bounds.GetExtent().Y : 50.0;
		Light->SetRelativeLocation(SignCenter + FVector(LightDistance, 0.0, 0.0));
		Light->SetAttenuationRadius(LightRadius);
		Light->SetSourceRadius((float)FMath::Clamp(HalfWidth * 0.5, 1.0, 100.0));
	}
	UpdatePattern();
}

void ANSLNeonSign::ApplyMaterials()
{
	UMaterialInterface* CoreMat = CoreMaterial.LoadSynchronous();
	if (CoreMat && CoreMesh->GetNumSections() > 0)
	{
		CoreMID = UMaterialInstanceDynamic::Create(CoreMat, this);
		CoreMesh->SetMaterial(0, CoreMID);
	}
	else
	{
		CoreMID = nullptr;
	}
	UMaterialInterface* GlassMat = GlassMaterial.LoadSynchronous();
	if (bShowGlass && GlassMat && GlassMesh->GetNumSections() > 0)
	{
		GlassMID = UMaterialInstanceDynamic::Create(GlassMat, this);
		GlassMesh->SetMaterial(0, GlassMID);
		GlassMID->SetVectorParameterValue(NSLParams::GlassColor(), GlassColor);
		GlassMID->SetScalarParameterValue(NSLParams::GlassOpacity(), GlassOpacity);
	}
	else
	{
		GlassMID = nullptr;
	}
}

float ANSLNeonSign::GetClock() const
{
	if (TimeSource == ENSLTimeSource::Manual)
	{
		return ManualTime;
	}
	const UWorld* W = GetWorld();
	if (W && W->IsGameWorld())
	{
		return W->GetTimeSeconds();
	}
	return EditorClock;
}

int32 ANSLNeonSign::GetBrokenIndex() const
{
	if (BrokenLetter >= 0)
	{
		return FMath::Min(BrokenLetter, LetterCount - 1);
	}
	return FMath::Clamp(FMath::FloorToInt(NSLParams::Hash(Seed + 1.7) * LetterCount), 0, LetterCount - 1);
}

float ANSLNeonSign::EvalLit(float Clock, float SinceOn) const
{
	if (!bOn)
	{
		return 0.0f;
	}
	const double Sp = FMath::Max(0.05, (double)Speed);
	const double NL = FMath::Max(1, LetterCount);
	switch (Pattern)
	{
	case ENSLPattern::FlickerOn:
	{
		const double Dur = 1.6 / Sp;
		if (SinceOn < Dur)
		{
			const float R = NSLParams::Hash(FMath::FloorToDouble(SinceOn * 14.0 * Sp) + Seed * 7.13);
			const double Prob = 0.15 + 0.85 * (SinceOn / Dur);
			return R < Prob ? 1.0f : 0.0f;
		}
		return 1.0f;
	}
	case ENSLPattern::Blink:
	{
		const double F = Clock * Sp;
		return (F - FMath::FloorToDouble(F)) < BlinkOnPart ? 1.0f : 0.0f;
	}
	case ENSLPattern::BrokenLetter:
	{
		const float R = NSLParams::Hash(FMath::FloorToDouble(Clock * 10.0 * Sp) * 1.37 + Seed * 3.17);
		const float Burst = NSLParams::Hash(FMath::FloorToDouble(Clock * 0.7 * Sp) + Seed, 78.233);
		const double Broken = (Burst < 0.55f && R < 0.5f) ? 0.06 : 1.0;
		return (float)((NL - 1.0 + Broken) / NL);
	}
	case ENSLPattern::TypeOn:
	{
		const double Per = 1.0 / Sp;
		const double Cyc = NL * Per + HoldTime;
		const double C = bLoopTypeOn ? FMath::Fmod(FMath::Max(0.0, (double)SinceOn), Cyc) : SinceOn;
		return (float)(FMath::Clamp(FMath::FloorToDouble(C / Per) + 1.0, 0.0, NL) / NL);
	}
	default:
		return 1.0f;
	}
}

void ANSLNeonSign::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	const UWorld* W = GetWorld();
	if (!W || !W->IsGameWorld())
	{
		EditorClock += DeltaSeconds;
		if (EditorClock > 36000.0f)
		{
			EditorClock -= 36000.0f;
			OnStartClock -= 36000.0f;
		}
	}
	UpdatePattern();
}

void ANSLNeonSign::UpdatePattern()
{
	const float Clock = GetClock();

	// Turned on / off (Details panel, Blueprint or a Sequencer key)
	if (!bHaveLastOn)
	{
		bLastOn = bOn;
		bHaveLastOn = true;
	}
	else if (bOn != bLastOn)
	{
		bLastOn = bOn;
		if (bOn)
		{
			OnStartClock = Clock;
			OnTurnedOn.Broadcast(this);
		}
		else
		{
			OnTurnedOff.Broadcast(this);
		}
	}
	float SinceOn = Clock - OnStartClock;
	if (SinceOn < 0.0f)
	{
		// The clock went back before the turn-on (scrubbing): show the sign as fully on
		OnStartClock = -1000000.0f;
		SinceOn = Clock - OnStartClock;
	}

	if (CoreMID)
	{
		namespace NP = NSLParams;
		CoreMID->SetScalarParameterValue(NP::NeonTime(), Clock);
		CoreMID->SetScalarParameterValue(NP::SinceOn(), SinceOn);
		CoreMID->SetScalarParameterValue(NP::Pattern(), (float)(uint8)Pattern);
		CoreMID->SetScalarParameterValue(NP::Speed(), Speed);
		CoreMID->SetVectorParameterValue(NP::Color(), Color);
		CoreMID->SetScalarParameterValue(NP::Intensity(), Brightness);
		CoreMID->SetScalarParameterValue(NP::OffLevel(), OffLevel);
		CoreMID->SetScalarParameterValue(NP::Power(), bOn ? 1.0f : 0.0f);
		CoreMID->SetScalarParameterValue(NP::TotalLetters(), (float)LetterCount);
		CoreMID->SetScalarParameterValue(NP::Broken(), (float)GetBrokenIndex());
		CoreMID->SetScalarParameterValue(NP::Duty(), BlinkOnPart);
		CoreMID->SetScalarParameterValue(NP::Loop(), bLoopTypeOn ? 1.0f : 0.0f);
		CoreMID->SetScalarParameterValue(NP::Hold(), HoldTime);
		CoreMID->SetScalarParameterValue(NP::Seed(), (float)Seed);
	}
	if (GlassMID)
	{
		GlassMID->SetVectorParameterValue(NSLParams::GlassColor(), GlassColor);
		GlassMID->SetScalarParameterValue(NSLParams::GlassOpacity(), GlassOpacity);
	}

	LitAmount = EvalLit(Clock, SinceOn);
	if (Light)
	{
		Light->SetVisibility(bCastLight);
		if (bCastLight)
		{
			Light->SetLightColor(Color);
			Light->SetIntensity(LightIntensity * LitAmount);
		}
	}
}

void ANSLNeonSign::TurnOn()
{
	bOn = true;
	UpdatePattern();
}

void ANSLNeonSign::TurnOff()
{
	bOn = false;
	UpdatePattern();
}

void ANSLNeonSign::Toggle()
{
	bOn = !bOn;
	UpdatePattern();
}

void ANSLNeonSign::SetText(const FString& NewText)
{
	Text = NewText;
	RebuildSign();
}

void ANSLNeonSign::SetColor(FLinearColor NewColor)
{
	Color = NewColor;
	UpdatePattern();
}

void ANSLNeonSign::SetPattern(ENSLPattern NewPattern)
{
	Pattern = NewPattern;
	OnStartClock = GetClock();
	UpdatePattern();
}

void ANSLNeonSign::ReplayTurnOn()
{
	if (!bOn)
	{
		bOn = true;
	}
	UpdatePattern();
	OnStartClock = GetClock();
	UpdatePattern();
}
