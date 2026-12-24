"""Units sent into a closed wood or a lake walk to its edge instead of ignoring
the order (T178): the player controller asks URTSUnitOrders::WalkableGoal, once
for the group, by its nearest unit. Run through headless.sh after the C++ is
built; safe to run again."""
import unreal

PLAYER, SCOPE = "/Game/Variant_Strategy/Blueprints/BP_StrategyPlayerController", "Do Move Units Command"
LOOP, GOAL = "(for _array_element (`self.Controlled Units`)", "_array_element (`local.Goal Location`) (=="
CALL = "`RTSUnitOrders.WalkableGoal`"


def dsl(method, *args):
    return unreal.get_default_object(unreal.BlueprintDslToolset).call_method(method, args)


def read(scope):
    return dsl("Read", PLAYER, scope, False).get_editor_property("dsl")


text, whole = read(SCOPE), read("")
if CALL in text:
    print("orders already go to the edge")
else:
    if text.count(LOOP) != 1 or text.count(GOAL) != 1:
        raise RuntimeError("the move command no longer looks as this script expects:\n" + text)
    want = text.replace(LOOP, f"(bind _reachable ({CALL} _closest (`local.Goal Location`)))\n    {LOOP}")
    dsl("Write", PLAYER, want.replace(GOAL, "_array_element _reachable (=="), SCOPE)
    if CALL not in read(SCOPE) or len(read("")) < len(whole):
        raise RuntimeError("the Blueprint did not come back whole; not saved")
    unreal.EditorAssetLibrary.save_asset(PLAYER, only_if_is_dirty=False)
    print("orders go to the edge")
