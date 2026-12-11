// Copyright KATSU 2026 All Rights Reserved.

#include "NSLShapes.h"
#include "NSLFontData.inl"

namespace NSLShapes
{
	void BuildText(const FString& Text, double Height, double LetterSpacing, double LineSpacing,
		ENSLTextAlign Align, ENSLFont FontStyle, TArray<FNSLStroke2D>& Out)
	{
		FString Clean = Text.Replace(TEXT("\r"), TEXT(""));
		TArray<FString> Lines;
		Clean.ParseIntoArray(Lines, TEXT("\n"), false);
		const FNSLFontData* Font = GetNSLFontData((int32)FontStyle);
		if (Lines.Num() == 0 || !Font)
		{
			return;
		}

		const double CapUnits = (double)Font->CapHeight;
		const double Scale = Height / CapUnits;
		const double Spacing = (LetterSpacing - 0.22) * CapUnits * 0.6;
		const double LineAdv = CapUnits * (1.0 + LineSpacing) * 1.3;

		TArray<FNSLStroke2D> All;
		int32 LetterIndex = 0;
		for (int32 L = 0; L < Lines.Num(); ++L)
		{
			const FString& Line = Lines[L];
			TArray<FNSLStroke2D> LineStrokes;
			double Cursor = 0.0;
			double LastSpacing = 0.0;
			for (int32 c = 0; c < Line.Len(); ++c)
			{
				const int32 Code = (int32)Line[c];
				if (Code < 32 || Code > 126)
				{
					Cursor += CapUnits * 0.6;
					continue;
				}
				const FNSLGlyphData& G = Font->Glyphs[Code - 32];
				for (int32 si = 0; si < G.NumStrokes; ++si)
				{
					const FNSLStrokeData& SD = Font->Strokes[G.FirstStroke + si];
					FNSLStroke2D S;
					S.Points.Reserve(SD.NumPoints);
					for (int32 pi = 0; pi < SD.NumPoints; ++pi)
					{
						const int16* P = &Font->Points[(SD.FirstPoint + pi) * 2];
						S.Points.Add(FVector2D(Cursor + P[0], (double)P[1] - L * LineAdv));
						S.Letters.Add((float)LetterIndex);
					}
					LineStrokes.Add(MoveTemp(S));
				}
				if (G.NumStrokes > 0)
				{
					++LetterIndex;
				}
				Cursor += G.Advance + Spacing;
				LastSpacing = Spacing;
			}

			// Join strokes that touch end-to-start (script letters become one tube per word)
			if (!Font->bOutline && LineStrokes.Num() > 1)
			{
				const double JoinTol = CapUnits * 0.03;
				TArray<FNSLStroke2D> Joined;
				for (FNSLStroke2D& S : LineStrokes)
				{
					if (Joined.Num() > 0 && FVector2D::Distance(Joined.Last().Points.Last(), S.Points[0]) <= JoinTol)
					{
						for (int32 k = 1; k < S.Points.Num(); ++k)
						{
							Joined.Last().Points.Add(S.Points[k]);
							Joined.Last().Letters.Add(S.Letters.IsValidIndex(k) ? S.Letters[k] : 0.0f);
						}
					}
					else
					{
						Joined.Add(MoveTemp(S));
					}
				}
				LineStrokes = MoveTemp(Joined);
			}

			const double Width = FMath::Max(0.0, Cursor - LastSpacing);
			const double Shift = (Align == ENSLTextAlign::Left) ? 0.0 : (Align == ENSLTextAlign::Center ? -Width * 0.5 : -Width);
			for (FNSLStroke2D& S : LineStrokes)
			{
				for (FVector2D& P : S.Points)
				{
					P.X += Shift;
				}
				All.Add(MoveTemp(S));
			}
		}

		// Centre vertically on the cap height of the whole block
		const double CY = (CapUnits - (Lines.Num() - 1) * LineAdv) * 0.5;
		for (FNSLStroke2D& S : All)
		{
			for (FVector2D& P : S.Points)
			{
				P = FVector2D(P.X, P.Y - CY) * Scale;
			}
			if (S.Points.Num() > 2 && FVector2D::Distance(S.Points[0], S.Points.Last()) < Height * 0.005)
			{
				S.Points.Pop();
				if (S.Letters.Num() > S.Points.Num())
				{
					S.Letters.Pop();
				}
				S.bClosed = true;
			}
			if (S.Points.Num() >= 2)
			{
				Out.Add(MoveTemp(S));
			}
		}
	}

	void FilletCorners(FNSLStroke2D& S, double Radius)
	{
		const int32 N = S.Points.Num();
		if (Radius <= 0.0 || N < 3)
		{
			return;
		}
		const bool bLetters = (S.Letters.Num() == N);
		// Only real corners are rounded (direction change > 25 deg); smooth curves are left alone.
		const double MaxTheta = UE_DOUBLE_PI - FMath::DegreesToRadians(25.0);

		auto Theta = [&S, N](int32 i) -> double
		{
			const FVector2D B = S.Points[i];
			FVector2D U = S.Points[(i - 1 + N) % N] - B;
			FVector2D V = S.Points[(i + 1) % N] - B;
			const double LU = U.Size();
			const double LV = V.Size();
			if (LU < 1e-6 || LV < 1e-6)
			{
				return UE_DOUBLE_PI;
			}
			return FMath::Acos(FMath::Clamp(FVector2D::DotProduct(U / LU, V / LV), -1.0, 1.0));
		};

		TArray<int32> Corners;
		for (int32 i = S.bClosed ? 0 : 1; i < (S.bClosed ? N : N - 1); ++i)
		{
			if (Theta(i) < MaxTheta)
			{
				Corners.Add(i);
			}
		}
		if (Corners.Num() == 0)
		{
			return;
		}

		if (S.bClosed)
		{
			// Start the loop half-way between two corners, round it as an open stroke, then close again
			TArray<double> Cum;
			Cum.Add(0.0);
			for (int32 i = 0; i < N; ++i)
			{
				Cum.Add(Cum.Last() + FVector2D::Distance(S.Points[i], S.Points[(i + 1) % N]));
			}
			const double L = Cum.Last();
			const double Mid = FMath::Fmod((Cum[Corners.Last()] + Cum[Corners[0]] + L) * 0.5, L);
			int32 M = 0;
			double Best = TNumericLimits<double>::Max();
			for (int32 i = 0; i < N; ++i)
			{
				const double Dd = FMath::Abs(Cum[i] - Mid);
				if (Dd < Best)
				{
					Best = Dd;
					M = i;
				}
			}
			FNSLStroke2D Open;
			Open.bClosed = false;
			for (int32 k = 0; k <= N; ++k)
			{
				const int32 i = (M + k) % N;
				Open.Points.Add(S.Points[i]);
				if (bLetters)
				{
					Open.Letters.Add(S.Letters[i]);
				}
			}
			FilletCorners(Open, Radius);
			Open.Points.Pop();
			if (bLetters)
			{
				Open.Letters.Pop();
			}
			S.Points = MoveTemp(Open.Points);
			if (bLetters)
			{
				S.Letters = MoveTemp(Open.Letters);
			}
			return;
		}

		TArray<double> Cum;
		Cum.Add(0.0);
		for (int32 i = 0; i < N - 1; ++i)
		{
			Cum.Add(Cum.Last() + FVector2D::Distance(S.Points[i], S.Points[i + 1]));
		}
		auto PointAt = [&S, &Cum, N](double Dist) -> FVector2D
		{
			Dist = FMath::Clamp(Dist, 0.0, Cum.Last());
			int32 Lo = 0;
			int32 Hi = N - 1;
			while (Hi - Lo > 1)
			{
				const int32 Md = (Lo + Hi) / 2;
				if (Cum[Md] <= Dist) { Lo = Md; } else { Hi = Md; }
			}
			const double Seg = Cum[Hi] - Cum[Lo];
			const double T = (Seg < 1e-12) ? 0.0 : (Dist - Cum[Lo]) / Seg;
			return FMath::Lerp(S.Points[Lo], S.Points[Hi], T);
		};

		// Cut-back distance per corner (like bending glass around a radius)
		TArray<double> Cut;
		for (int32 k = 0; k < Corners.Num(); ++k)
		{
			const int32 c = Corners[k];
			double D = FMath::Min(Radius / FMath::Tan(Theta(c) * 0.5), Radius * 3.0);
			const double Prev = (k > 0) ? Cum[Corners[k - 1]] : 0.0;
			const double Next = (k + 1 < Corners.Num()) ? Cum[Corners[k + 1]] : Cum.Last();
			D = FMath::Min(D, FMath::Min(Cum[c] - Prev, Next - Cum[c]) * 0.45);
			Cut.Add(D);
		}

		TArray<FVector2D> Result;
		TArray<float> ResultLetters;
		Result.Reserve(N + Corners.Num() * 13);
		const int32 Steps = 12;
		int32 Ci = 0;
		int32 i = 0;
		while (i < N)
		{
			if (Ci < Corners.Num())
			{
				const int32 c = Corners[Ci];
				const double D = Cut[Ci];
				if (D <= 1e-6)
				{
					if (i >= c) { ++Ci; }
				}
				else if (Cum[i] > Cum[c] - D - 1e-9)
				{
					const FVector2D P1 = PointAt(Cum[c] - D);
					const FVector2D P2 = PointAt(Cum[c] + D);
					const FVector2D B = S.Points[c];
					for (int32 k = 0; k <= Steps; ++k)
					{
						const double T = (double)k / (double)Steps;
						Result.Add(P1 * ((1.0 - T) * (1.0 - T)) + B * (2.0 * (1.0 - T) * T) + P2 * (T * T));
						if (bLetters) { ResultLetters.Add(S.Letters[c]); }
					}
					while (i < N && Cum[i] <= Cum[c] + D + 1e-9)
					{
						++i;
					}
					++Ci;
					continue;
				}
			}
			Result.Add(S.Points[i]);
			if (bLetters) { ResultLetters.Add(S.Letters[i]); }
			++i;
		}
		S.Points = MoveTemp(Result);
		if (bLetters)
		{
			S.Letters = MoveTemp(ResultLetters);
		}
	}

	void SmoothStroke(FNSLStroke2D& S, int32 Subdivisions, double CornerAngleDeg)
	{
		const int32 N = S.Points.Num();
		if (Subdivisions <= 0 || N < 3)
		{
			return;
		}
		const bool bLetters = (S.Letters.Num() == N);
		const double CosLimit = FMath::Cos(FMath::DegreesToRadians(CornerAngleDeg));

		// A point is a corner when the direction changes more than CornerAngleDeg
		TArray<bool> Corner;
		Corner.SetNumZeroed(N);
		for (int32 i = 0; i < N; ++i)
		{
			if (!S.bClosed && (i == 0 || i == N - 1))
			{
				Corner[i] = true;
				continue;
			}
			const FVector2D A = S.Points[(i - 1 + N) % N];
			const FVector2D B = S.Points[i];
			const FVector2D C = S.Points[(i + 1) % N];
			const FVector2D D1 = (B - A).GetSafeNormal();
			const FVector2D D2 = (C - B).GetSafeNormal();
			Corner[i] = FVector2D::DotProduct(D1, D2) < CosLimit;
		}

		TArray<FVector2D> Out;
		TArray<float> OutL;
		Out.Reserve(N * (Subdivisions + 1));
		const int32 SegCount = S.bClosed ? N : N - 1;
		for (int32 i = 0; i < SegCount; ++i)
		{
			const int32 i1 = (i + 1) % N;
			const FVector2D P1 = S.Points[i];
			const FVector2D P2 = S.Points[i1];
			// At corners use the point itself as neighbour (keeps the corner sharp)
			const FVector2D P0 = Corner[i] ? P1 : S.Points[(i - 1 + N) % N];
			const FVector2D P3 = Corner[i1] ? P2 : S.Points[(i + 2) % N];
			Out.Add(P1);
			if (bLetters)
			{
				OutL.Add(S.Letters[i]);
			}
			for (int32 k = 1; k <= Subdivisions; ++k)
			{
				const double T = (double)k / (double)(Subdivisions + 1);
				const double T2 = T * T;
				const double T3 = T2 * T;
				const FVector2D Q = (P1 * 2.0 + (P2 - P0) * T + (P0 * 2.0 - P1 * 5.0 + P2 * 4.0 - P3) * T2 + (P1 * 3.0 - P0 - P2 * 3.0 + P3) * T3) * 0.5;
				Out.Add(Q);
				if (bLetters)
				{
					OutL.Add(T < 0.5 ? S.Letters[i] : S.Letters[i1]);
				}
			}
		}
		if (!S.bClosed)
		{
			Out.Add(S.Points.Last());
			if (bLetters)
			{
				OutL.Add(S.Letters.Last());
			}
		}
		S.Points = MoveTemp(Out);
		if (bLetters)
		{
			S.Letters = MoveTemp(OutL);
		}
	}
}
