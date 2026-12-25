#pragma once

#include "CoreMinimal.h"
#include "Game/WarTypes.h"
#include "GameFramework/HUD.h"
#include "GameFramework/PlayerController.h"
#include "WarPlayerController.generated.h"

class UWarBody;
class UWarMatch;
class UWarUnit;

/**
 * A player: what is selected, the mouse, and the way to the server for orders.
 * A mode takes the clicks over for a while, such as placing a building or
 * choosing whom to attack. Keys of the game's buttons belong to the HUD.
 */
UCLASS()
class WARLORDSSPIKE_API AWarPlayerController : public APlayerController
{
	GENERATED_BODY()

public:
	/** While set, a left click goes to Click and a right click or Esc ends the mode. Click returns true to end it. */
	struct FMode
	{
		TFunction<bool(UWarBody* Target, const FVector& Place, bool bQueue)> Click;
		TFunction<void(const FVector& Place)> Hover;
		TFunction<void()> Ended;
	};

	AWarPlayerController();

	UPROPERTY(Replicated) int32 Side = 1;

	const TArray<TWeakObjectPtr<UWarBody>>& Selection() const { return Selected; }
	TArray<UWarUnit*> SelectedUnits() const;
	/** Whether he sees it or knows that it stands there; no order and no click reaches what is not. */
	bool Shows(const UWarBody& Body) const;
	void Select(TConstArrayView<UWarBody*> Bodies, bool bAdd = false);
	FSimpleMulticastDelegate OnSelection;
	/** This player has just picked them; OnSelection also tells of those who drop out by themselves. */
	FSimpleMulticastDelegate OnPicked;

	void SetMode(FMode NewMode);
	void EndMode();
	bool HasMode() const { return bool(Mode.Click); }

	/** Orders for the selected units. */
	void Order(const FWarOrder& Order, bool bQueue);
	/** To some of them only. */
	void Order(const TArray<UWarUnit*>& Units, const FWarOrder& Order, bool bQueue);
	void Command(const FWarCommand& Command);
	/** Why the last command was refused, for the HUD. */
	DECLARE_MULTICAST_DELEGATE_OneParam(FOnRefused, const FString&);
	FOnRefused OnRefused;
	/** An order this player has just given, to show it on the ground. */
	DECLARE_MULTICAST_DELEGATE_OneParam(FOnOrdered, const FWarOrder&);
	FOnOrdered OnOrdered;
	/** What it has just asked of the server, which may still refuse. */
	DECLARE_MULTICAST_DELEGATE_OneParam(FOnAsked, const FWarCommand&);
	FOnAsked OnAsked;

	/** What is under a place on the screen: a body first, and the ground. */
	bool Under(const FVector2D& Screen, UWarBody*& Body, FVector& Ground) const;
	/** The own units inside a box on the screen; its own building when no unit is. */
	TArray<UWarBody*> InBox(const FBox2D& Box) const;
	/** The box being dragged; not valid when there is none. */
	FBox2D DragBox() const;

	virtual void PlayerTick(float DeltaTime) override;

private:
	UFUNCTION(Server, Reliable) void ServerOrder(const TArray<UWarUnit*>& Units, const FWarOrder& Order, bool bQueue);
	UFUNCTION(Server, Reliable) void ServerClick(const TArray<UWarUnit*>& Units, UWarBody* Target, FVector Place, bool bQueue);
	UFUNCTION(Server, Reliable) void ServerCommand(const FWarCommand& Command);
	UFUNCTION(Client, Reliable) void ClientRefused(const FString& Why);

	UWarMatch* Match() const;
	void ReadMouse();

	TArray<TWeakObjectPtr<UWarBody>> Selected;
	FMode Mode;
	FVector2D Pressed = FVector2D::ZeroVector;
	bool bDragging = false;
	double LastClick = -1.0;
	TWeakObjectPtr<UWarBody> LastBody;
};

/** Draws the selection box. */
UCLASS()
class WARLORDSSPIKE_API AWarHUD : public AHUD
{
	GENERATED_BODY()

public:
	virtual void DrawHUD() override;
};
