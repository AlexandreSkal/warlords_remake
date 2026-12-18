extends SceneTree

# T120: the Classic UI's regions at 1920x1080 and, scaled by 2/3, at 1280x720.
# Nothing overlaps, the card dialog opens above the bottom left block, and
# the middle of the bottom edge has no control: clicks there reach the map.
const Layout = preload("res://classic_layout.gd")
const Style = preload("res://classic_style.gd")
const UI = preload("res://ui_helpers.gd")

var scene

func _initialize():
	root.content_scale_mode = Window.CONTENT_SCALE_MODE_VIEWPORT
	root.content_scale_size = Vector2i(1920,1080)
	scene = load("res://main.tscn").instantiate()
	root.add_child(scene)
	await process_frame
	scene.set_process(false)
	scene.advance(50000)
	regions_do_not_overlap()
	for screen in [Vector2i(1920,1080), Vector2i(1280,720)]:
		root.content_scale_size = screen
		await process_frame
		await process_frame
		var factor = screen.y / 1080.0
		assert(is_equal_approx(scene.economy.scale.x, factor), "Not scaled at %s: %s" % [screen, scene.economy.scale])
		await regions_in_place(Vector2(screen), factor)
		await middle_stays_open(Vector2(screen), factor)
		await dialog_above_block(factor)
	quit()

# The layout itself: inside the reference screen, no two regions overlap, and
# the parts of the bottom left block lie inside it.
func regions_do_not_overlap():
	var outer = Layout.REGIONS.keys().filter(func(id): return id not in Layout.INSIDE_BLOCK)
	for list in [outer, Layout.INSIDE_BLOCK]:
		for i in list.size():
			var a = Layout.rect(list[i])
			assert(Rect2(Vector2.ZERO, Layout.REFERENCE).encloses(a), list[i])
			for j in range(i + 1, list.size()):
				assert(not a.intersects(Layout.rect(list[j])), "%s overlaps %s" % [list[i], list[j]])
	for id in Layout.INSIDE_BLOCK:
		assert(Layout.rect("block").encloses(Layout.rect(id)), id + " leaves the block")
	var open = Layout.open_rect()
	for id in outer:
		assert(not open.intersects(Layout.rect(id)), id + " in the open middle")
	# The open middle spans the bottom edge between the block and the minimap.
	assert(open.position.x == Layout.rect("block").end.x and open.end.x == Layout.rect("minimap").position.x)
	assert(open.end.y == Layout.REFERENCE.y)

func near(a: Rect2, b: Rect2) -> bool:
	return a.position.distance_to(b.position) < 1.5 and a.size.distance_to(b.size) < 1.5

func scaled(box: Rect2, factor: float) -> Rect2:
	return Rect2(box.position * factor, box.size * factor)

func regions_in_place(screen: Vector2, factor: float):
	scene.select([scene.actors.get_node("2")])
	scene.advance(50000)
	await process_frame
	for id in Layout.REGIONS:
		if id == "dialog":
			continue
		var shown = Style.screen_rect(scene.economy.region(id))
		var wanted = scaled(Layout.rect(id), factor)
		assert(near(shown, wanted), "%s at %s: %s, not %s" % [id, screen, shown, wanted])
		assert(Rect2(Vector2.ZERO, screen).encloses(shown.grow(-0.5)), id + " off screen")
	var minimap = Style.screen_rect(scene.economy.get_node("Minimap"))
	assert(Style.screen_rect(scene.economy.region("minimap")).encloses(minimap))
	assert(minimap.size.x > 200 * factor and is_equal_approx(minimap.size.x, minimap.size.y))
	var groups = Style.screen_rect(scene.economy.get_node("Groups"))
	assert(near(groups, scaled(Layout.rect("groups"), factor)))
	# The parts named by the owner are where WBC2 has them.
	var block = Style.screen_rect(scene.economy.region("block"))
	assert(block.position.x == 0 and is_equal_approx(block.end.y, screen.y))
	assert(Style.screen_rect(scene.economy.region("minimap")).end.is_equal_approx(screen))
	assert(absf(Style.screen_rect(scene.economy.region("message")).get_center().x - screen.x / 2) < 1)
	assert(Style.screen_rect(scene.economy.region("resources")).end == Vector2(screen.x, 44 * factor))

# Every control that takes the mouse, in any state of the UI.
func takers(node: Node, found: Array):
	for child in node.get_children():
		if child is CanvasItem and not child.visible:
			continue
		if child is Control and child.mouse_filter != Control.MOUSE_FILTER_IGNORE:
			found.append(child)
		takers(child, found)

func middle_stays_open(screen: Vector2, factor: float):
	var open = scaled(Layout.open_rect(), factor)
	# Hero with the build dialog, a group, a building with the produce dialog.
	var states = [
		func(): scene.select([scene.actors.get_node("2")]); scene.economy.open_build("build"),
		func(): scene.select([scene.actors.get_node("1"), scene.actors.get_node("2")]),
		func():
			scene.select([])
			assert(scene.sim.build(2, "palace", -600, -600))
			scene.advance(12000000)
			scene.economy.focus_site(scene.sim.sites().keys().filter(func(id): return scene.actors.has_node(str(id)) and scene.actors.get_node(str(id)).get_meta("kind") == "palace")[0])
			scene.economy.open_produce(),
	]
	for state in states:
		state.call()
		scene.advance(50000)
		await process_frame
		var found = []
		takers(scene.economy, found)
		assert(found.size() > 10)
		for control in found:
			var area = Style.screen_rect(control)
			assert(not area.intersects(open), "%s in the open middle at %s: %s" % [control.name, screen, area])
	# A right-click there reaches the map: the selection walks to it.
	scene.reset()
	scene.advance(50000)
	scene.select([scene.actors.get_node("1")])
	var point = open.get_center() + Vector2(0, -open.size.y * 0.3)
	var target = scene.economy.ground(point)
	assert(target != null)
	for down in [true, false]:
		var event = InputEventMouseButton.new()
		event.button_index = MOUSE_BUTTON_RIGHT
		event.position = point
		event.pressed = down
		root.push_input(event, true)
	assert(not scene.sim.waypoints(1).is_empty(), "The click in the open middle did not reach the map")

func dialog_above_block(factor: float):
	scene.select([scene.actors.get_node("2")])
	UI.key_with(root, KEY_B)
	scene.advance(50000)
	await process_frame
	var dialog = Style.screen_rect(scene.economy.dialog)
	var block = Style.screen_rect(scene.economy.region("block"))
	assert(scene.economy.dialog.visible)
	assert(scaled(Layout.rect("dialog"), factor).grow(1).encloses(dialog), str(dialog))
	assert(dialog.end.y < block.position.y and dialog.position.x < block.end.x)
	UI.key_with(root, KEY_ESCAPE)
	assert(not scene.economy.dialog.visible)
