#pragma once

#include "CoreMinimal.h"
#include "NavAreas/NavArea.h"
#include "WarGateAreas.generated.h"

/** The ground of an open gate on the nav mesh. A kind for each side: the ways of the others leave it out (UWarWalls::WaysOf). */
UCLASS(Abstract)
class UWarGateArea : public UNavArea
{
	GENERATED_BODY()
};

UCLASS() class UWarGate1 : public UWarGateArea { GENERATED_BODY() };
UCLASS() class UWarGate2 : public UWarGateArea { GENERATED_BODY() };
UCLASS() class UWarGate3 : public UWarGateArea { GENERATED_BODY() };
UCLASS() class UWarGate4 : public UWarGateArea { GENERATED_BODY() };
UCLASS() class UWarGate5 : public UWarGateArea { GENERATED_BODY() };
UCLASS() class UWarGate6 : public UWarGateArea { GENERATED_BODY() };
UCLASS() class UWarGate7 : public UWarGateArea { GENERATED_BODY() };
UCLASS() class UWarGate8 : public UWarGateArea { GENERATED_BODY() };

namespace WarGate
{
	constexpr int32 Sides = 8;
	/** Of a side, from 1; null for one that has no kind: its gates let nobody through. */
	inline UClass* AreaOf(int32 Side)
	{
		UClass* const All[Sides] = {UWarGate1::StaticClass(), UWarGate2::StaticClass(), UWarGate3::StaticClass(), UWarGate4::StaticClass(), UWarGate5::StaticClass(), UWarGate6::StaticClass(), UWarGate7::StaticClass(), UWarGate8::StaticClass()};
		return Side >= 1 && Side <= Sides ? All[Side - 1] : nullptr;
	}
}
