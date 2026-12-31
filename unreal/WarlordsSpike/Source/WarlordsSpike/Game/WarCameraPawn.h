#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Pawn.h"
#include "WarCameraPawn.generated.h"

class UCameraComponent;
class URTSCameraComponent;

/** The player's eye: arrows, the screen edge and a middle drag move it, the wheel zooms. URTSCameraComponent turns it. */
UCLASS()
class WARLORDSSPIKE_API AWarCameraPawn : public APawn
{
	GENERATED_BODY()

public:
	AWarCameraPawn();

	/** How far from the middle of the map it may look, in cm. */
	UPROPERTY(EditAnywhere, Category = "RTS Camera") float Bounds = 11000.f;
	UPROPERTY(EditAnywhere, Category = "RTS Camera") bool bEdgeScroll = true;

	/** Looks at a place. */
	void GoTo(const FVector& Place);
	/** Moves over the ground: X to the right of the screen, Y up it, in widths of the view. */
	void Pan(const FVector2D& Screens);
	/** Steps of the wheel; up is closer. */
	void Zoom(float Steps);
	float Width() const;
	/** Shows so many cm across the ground, as far as the wheel goes. */
	void Widen(float Wide);

	virtual void BeginPlay() override;
	virtual void Tick(float DeltaTime) override;

private:
	UPROPERTY(VisibleAnywhere, Category = "RTS Camera") TObjectPtr<UCameraComponent> Camera;
	UPROPERTY(VisibleAnywhere, Category = "RTS Camera") TObjectPtr<URTSCameraComponent> View;
	FVector2D LastMouse = FVector2D::ZeroVector;
};
