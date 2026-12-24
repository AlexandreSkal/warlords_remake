#include "RTSUnitOrders.h"

#include "GameFramework/Pawn.h"
#include "NavigationPath.h"
#include "NavigationSystem.h"

FVector URTSUnitOrders::WalkableGoal(const AActor* Actor, FVector Goal)
{
	const APawn* Unit = Cast<APawn>(Actor);
	UNavigationSystemV1* Nav = Unit ? FNavigationSystem::GetCurrent<UNavigationSystemV1>(Unit->GetWorld()) : nullptr;
	const FNavAgentProperties* Agent = Unit ? &Unit->GetNavAgentPropertiesRef() : nullptr;
	const ANavigationData* Data = Nav ? Nav->GetNavDataForProps(*Agent, Unit->GetNavAgentLocation()) : nullptr;
	if (!Data)
	{
		return Goal;
	}
	FNavLocation Near;
	constexpr float Tall = 1000.f;
	if (Nav->ProjectPointToNavigation(Goal, Near, FVector(100.f, 100.f, Tall), Data))
	{
		return Goal;
	}
	// Small boxes first: the search is cheap near the edge and gives the nearest place.
	for (float Reach = 400.f; Reach <= 6400.f; Reach *= 2.f)
	{
		if (!Nav->ProjectPointToNavigation(Goal, Near, FVector(Reach, Reach, Tall), Data))
		{
			continue;
		}
		// It may be a glade with no way in; the path then ends as near as one gets.
		FPathFindingQuery Query(Unit, *Data, Unit->GetNavAgentLocation(), Near.Location);
		Query.SetAllowPartialPaths(true);
		const FPathFindingResult Found = Nav->FindPathSync(*Agent, Query);
		return Found.IsSuccessful() && Found.Path->GetPathPoints().Num() ? Found.Path->GetEndLocation() : Near.Location;
	}
	return Goal;
}
