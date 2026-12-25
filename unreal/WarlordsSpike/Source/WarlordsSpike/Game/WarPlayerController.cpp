#include "Game/WarPlayerController.h"

#include "Engine/World.h"
#include "Game/Buildings/WarBuildings.h"
#include "Game/Record/WarRecorder.h"
#include "Game/Vision/WarSight.h"
#include "Game/WarBody.h"
#include "Game/WarMatch.h"
#include "Game/WarUnit.h"
#include "InputCoreTypes.h"
#include "Net/UnrealNetwork.h"

namespace
{
	constexpr float DragFrom = 6.f;          // pixels the mouse moves before a click becomes a box
	constexpr float NearUnit = 28.f;         // pixels around a unit that still hit it
	constexpr double DoubleClick = 0.3;      // seconds
}

AWarPlayerController::AWarPlayerController()
{
	bShowMouseCursor = true;
	DefaultMouseCursor = EMouseCursor::Default;
}

void AWarPlayerController::GetLifetimeReplicatedProps(TArray<FLifetimeProperty>& OutLifetimeProps) const
{
	Super::GetLifetimeReplicatedProps(OutLifetimeProps);
	DOREPLIFETIME(AWarPlayerController, Side);
}

UWarMatch* AWarPlayerController::Match() const
{
	return GetWorld()->GetSubsystem<UWarMatch>();
}

bool AWarPlayerController::Shows(const UWarBody& Body) const
{
	return GetWorld()->GetSubsystem<UWarSight>()->Shows(Side, Body);
}

TArray<UWarUnit*> AWarPlayerController::SelectedUnits() const
{
	TArray<UWarUnit*> Units;
	for (const TWeakObjectPtr<UWarBody>& Each : Selected)
	{
		UWarUnit* Unit = Cast<UWarUnit>(Each.Get());
		if (Unit && Unit->IsAlive() && Unit->GetSide() == Side)
		{
			Units.Add(Unit);
		}
	}
	return Units;
}

void AWarPlayerController::Select(TConstArrayView<UWarBody*> Bodies, bool bAdd)
{
	if (!bAdd)
	{
		Selected.Reset();
	}
	for (UWarBody* Body : Bodies)
	{
		if (IsValid(Body) && Body->IsAlive() && Shows(*Body))
		{
			Selected.AddUnique(Body);
		}
	}
	OnSelection.Broadcast();
	if (!Bodies.IsEmpty())
	{
		OnPicked.Broadcast();
	}
}

void AWarPlayerController::SetMode(FMode NewMode)
{
	EndMode();
	Mode = MoveTemp(NewMode);
}

void AWarPlayerController::EndMode()
{
	const FMode Was = MoveTemp(Mode);
	Mode = FMode();
	if (Was.Ended)
	{
		Was.Ended();
	}
}

void AWarPlayerController::Order(const FWarOrder& Wanted, bool bQueue)
{
	Order(SelectedUnits(), Wanted, bQueue);
}

void AWarPlayerController::Order(const TArray<UWarUnit*>& Units, const FWarOrder& Wanted, bool bQueue)
{
	if (!Units.IsEmpty())
	{
		ServerOrder(Units, Wanted, bQueue);
		OnOrdered.Broadcast(Wanted);
	}
}

void AWarPlayerController::Command(const FWarCommand& Wanted)
{
	ServerCommand(Wanted);
	OnAsked.Broadcast(Wanted);
}

void AWarPlayerController::ServerOrder_Implementation(const TArray<UWarUnit*>& Units, const FWarOrder& Wanted, bool bQueue)
{
	if (!IsValid(Wanted.Target) || Shows(*Wanted.Target)) // nothing leads into the fog
	{
		Match()->Order(Side, Units, Wanted, bQueue);
	}
}

void AWarPlayerController::ServerClick_Implementation(const TArray<UWarUnit*>& Units, UWarBody* Target, FVector Place, bool bQueue)
{
	Match()->Click(Side, Units, IsValid(Target) && Shows(*Target) ? Target : nullptr, Place, bQueue);
}

void AWarPlayerController::ServerCommand_Implementation(const FWarCommand& Wanted)
{
	const FString Why = Match()->Command(Side, Wanted);
	if (!Why.IsEmpty())
	{
		ClientRefused(Why);
	}
}

void AWarPlayerController::ClientRefused_Implementation(const FString& Why)
{
	OnRefused.Broadcast(Why);
}

bool AWarPlayerController::Under(const FVector2D& Screen, UWarBody*& Body, FVector& Ground) const
{
	Body = nullptr;
	FHitResult Hit;
	FCollisionQueryParams Through(TEXT("WarUnder"), false);
	bool bGround;
	do
	{
		bGround = GetHitResultAtScreenPosition(Screen, ECC_Visibility, Through, Hit);
		Body = bGround && Hit.GetActor() ? Hit.GetActor()->FindComponentByClass<UWarBody>() : nullptr;
		Through.AddIgnoredActor(Hit.GetActor());
	} while (Body && !Shows(*Body)); // the pointer tells nothing of what stands in the fog
	Ground = Hit.Location;
	// Units are small from above: the nearest one close to the pointer counts too.
	float Best = NearUnit;
	for (UWarBody* Each : Match()->Bodies())
	{
		FVector2D At;
		if (IsValid(Each) && Each->IsA<UWarUnit>() && Each->IsAlive() && Each->IsOnMap() && Shows(*Each) && ProjectWorldLocationToScreen(Each->Place(), At) && FVector2D::Distance(At, Screen) < Best)
		{
			Best = FVector2D::Distance(At, Screen);
			Body = Each;
		}
	}
	if (Body && !Body->IsAlive())
	{
		Body = nullptr;
	}
	return bGround || Body;
}

TArray<UWarBody*> AWarPlayerController::InBox(const FBox2D& Box) const
{
	TArray<UWarBody*> Units, Others;
	for (UWarBody* Each : Match()->Bodies())
	{
		FVector2D At;
		if (IsValid(Each) && Each->IsAlive() && Each->IsOnMap() && Each->GetSide() == Side && ProjectWorldLocationToScreen(Each->Place(), At) && Box.IsInside(At))
		{
			(Each->IsA<UWarUnit>() ? Units : Others).Add(Each);
		}
	}
	if (Units.IsEmpty() && !Others.IsEmpty())
	{
		return {Others[0]};
	}
	return Units;
}

FBox2D AWarPlayerController::DragBox() const
{
	FVector2D Now;
	if (!bDragging || !GetMousePosition(Now.X, Now.Y))
	{
		return FBox2D(ForceInit);
	}
	return FBox2D(FVector2D::Min(Pressed, Now), FVector2D::Max(Pressed, Now));
}

void AWarPlayerController::ReadMouse()
{
	FVector2D Mouse;
	const bool bMouse = GetMousePosition(Mouse.X, Mouse.Y);
	// "Look at this": a place, a moment and a picture for the record of the match.
	UWarRecorder* Recorder = GetWorld()->GetSubsystem<UWarRecorder>();
	if (WasInputKeyJustPressed(EKeys::F8) && Recorder && Recorder->IsOpen())
	{
		UWarBody* Pointed = nullptr;
		FVector At = GetPawn() ? GetPawn()->GetActorLocation() : FVector::ZeroVector;
		if (bMouse)
		{
			Under(Mouse, Pointed, At);
		}
		Recorder->Mark(Side, At);
		GetWorld()->GetSubsystem<UWarBuildings>()->OnTold.Broadcast(Side, TEXT("Marked for the record of this match"));
	}
	if (!bMouse)
	{
		return;
	}
	const bool bShift = IsInputKeyDown(EKeys::LeftShift) || IsInputKeyDown(EKeys::RightShift);
	UWarBody* Body = nullptr;
	FVector Ground = FVector::ZeroVector;

	if (HasMode())
	{
		const bool bHit = Under(Mouse, Body, Ground);
		if (WasInputKeyJustPressed(EKeys::RightMouseButton) || WasInputKeyJustPressed(EKeys::Escape))
		{
			EndMode();
		}
		else if (bHit && WasInputKeyJustPressed(EKeys::LeftMouseButton))
		{
			const auto Click = Mode.Click; // it may set another mode
			if (Click(Body, Ground, bShift))
			{
				EndMode();
			}
		}
		else if (bHit && Mode.Hover)
		{
			Mode.Hover(Ground);
		}
		bDragging = false;
		Pressed = FVector2D(-1.0, -1.0); // this press was the mode's
		return;
	}

	if (WasInputKeyJustPressed(EKeys::LeftMouseButton))
	{
		Pressed = Mouse;
	}
	if (IsInputKeyDown(EKeys::LeftMouseButton) && Pressed.X >= 0.0 && FVector2D::Distance(Pressed, Mouse) > DragFrom)
	{
		bDragging = true;
	}
	if (WasInputKeyJustReleased(EKeys::LeftMouseButton) && Pressed.X >= 0.0)
	{
		if (bDragging)
		{
			Select(InBox(DragBox()), bShift);
			bDragging = false;
		}
		else if (Under(Mouse, Body, Ground))
		{
			const double Now = GetWorld()->GetRealTimeSeconds();
			if (Body && Body == LastBody && Now - LastClick < DoubleClick && Body->GetSide() == Side)
			{
				// Twice on a unit: all of its kind on the screen.
				int32 Wide, High;
				GetViewportSize(Wide, High);
				TArray<UWarBody*> Alike = InBox(FBox2D(FVector2D::ZeroVector, FVector2D(Wide, High)));
				Alike.RemoveAll([&](const UWarBody* Each) { return Each->Type != Body->Type; });
				Select(Alike, bShift);
			}
			else
			{
				Select(Body ? TArray<UWarBody*>{Body} : TArray<UWarBody*>(), bShift);
			}
			LastClick = Now;
			LastBody = Body;
		}
		Pressed = FVector2D(-1.0, -1.0);
	}
	if (WasInputKeyJustPressed(EKeys::RightMouseButton) && Under(Mouse, Body, Ground))
	{
		const TArray<UWarUnit*> Units = SelectedUnits();
		if (!Units.IsEmpty())
		{
			// Read before the server acts on it: units may go into the target at once.
			FWarOrder Meant;
			const bool bRead = Match()->Reads(*Units[0], Body, Ground, Meant);
			ServerClick(Units, Body, Ground, bShift);
			if (bRead)
			{
				OnOrdered.Broadcast(Meant);
			}
		}
	}
}

void AWarPlayerController::PlayerTick(float DeltaTime)
{
	Super::PlayerTick(DeltaTime);
	if (Selected.RemoveAll([this](const TWeakObjectPtr<UWarBody>& Each) { return !Each.IsValid() || !Each->IsAlive() || !Each->IsOnMap() || !Shows(*Each); }))
	{
		OnSelection.Broadcast();
	}
	ReadMouse();
}

void AWarHUD::DrawHUD()
{
	Super::DrawHUD();
	const AWarPlayerController* Player = Cast<AWarPlayerController>(GetOwningPlayerController());
	const FBox2D Box = Player ? Player->DragBox() : FBox2D(ForceInit);
	if (Box.bIsValid)
	{
		const FVector2D Size = Box.GetSize();
		DrawRect(FLinearColor(0.9f, 0.8f, 0.4f, 0.12f), Box.Min.X, Box.Min.Y, Size.X, Size.Y);
		const FVector2D Corners[] = {Box.Min, FVector2D(Box.Max.X, Box.Min.Y), Box.Max, FVector2D(Box.Min.X, Box.Max.Y)};
		for (int32 Index = 0; Index < 4; ++Index)
		{
			const FVector2D& A = Corners[Index];
			const FVector2D& B = Corners[(Index + 1) % 4];
			DrawLine(A.X, A.Y, B.X, B.Y, FLinearColor(0.95f, 0.85f, 0.5f, 0.9f), 1.5f);
		}
	}
}
