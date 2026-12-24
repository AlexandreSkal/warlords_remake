#include "RTSBenchmark.h"

#include "GameFramework/PlayerController.h"

#include "Engine/World.h"
#include "GameFramework/Pawn.h"

bool URTSBenchmark::SpawnUnit(const UObject* Context, TSubclassOf<APawn> Unit, FVector At, float Yaw)
{
	FActorSpawnParameters Params;
	Params.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
	return Context->GetWorld()->SpawnActor<APawn>(Unit, At, FRotator(0.f, Yaw, 0.f), Params) != nullptr;
}

void URTSBenchmark::PressKey(APlayerController* Player, FName Key)
{
	for (const EInputEvent Event : {IE_Pressed, IE_Released})
	{
		Player->InputKey(FInputKeyEventArgs::CreateSimulated(FKey(Key), Event, Event == IE_Pressed ? 1.f : 0.f));
	}
}
