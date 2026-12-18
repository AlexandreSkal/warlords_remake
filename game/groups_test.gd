extends SceneTree

const Scenes = preload("res://test_scenes.gd")
const UI = preload("res://ui_helpers.gd")
const Style = preload("res://classic_style.gd")

var scene

func key(code, ctrl := false, shift := false):
	for down in [true,false]:
		var event = InputEventKey.new()
		event.keycode = code
		event.ctrl_pressed = ctrl
		event.shift_pressed = shift
		event.pressed = down
		root.push_input(event,true)

func click(point, button := MOUSE_BUTTON_LEFT):
	for down in [true,false]:
		var event = InputEventMouseButton.new()
		event.position = point
		event.button_index = button
		event.pressed = down
		root.push_input(event,true)

func pick(id, height := 1.0):
	click(scene.camera.unproject_position(scene.actors.get_node(str(id)).position + Vector3.UP*height))

func selection():
	var ids = scene.selected.map(func(actor): return int(str(actor.name)))
	ids.sort()
	return ids

func start(changes := {}):
	scene.reset()
	var data = Scenes.scene_with_palaces()
	for text in changes:
		assert(data.contains(text))
		data = data.replace(text,changes[text])
	assert(scene.sim.reset(data) == "")
	scene.economy.restart()
	scene.advance(50000)

func _initialize():
	root.content_scale_size = Vector2i(960,540)
	root.content_scale_mode = Window.CONTENT_SCALE_MODE_VIEWPORT
	scene = load("res://main.tscn").instantiate()
	root.add_child(scene)
	await process_frame
	scene.set_process(false)
	keys_save_and_recall()
	buildings_join_groups()
	await double_press_centres()
	await bar_shows_groups()
	for by_mouse in [false,true]:
		await idle_peasants_are_found(by_mouse)
	minimap_takes_orders()
	recall_ends_placement()
	quit()

func keys_save_and_recall():
	start()
	pick(1)
	key(KEY_1,true)
	pick(2)
	key(KEY_0,true)
	key(KEY_1)
	assert(selection() == [1])
	assert(scene.actors.get_node("1/Selected").visible and not scene.actors.get_node("2/Selected").visible)
	assert(scene.economy.commands.Build.visible)
	key(KEY_0)
	assert(selection() == [2])
	# Shift adds to a group. An empty group leaves the selection alone.
	key(KEY_1,false,true)
	key(KEY_7)
	assert(selection() == [2])
	key(KEY_1)
	assert(selection() == [1,2])
	scene.reset()
	scene.advance(50000)
	key(KEY_1)
	assert(selection() == [])

func buildings_join_groups():
	start({"\"gold\": 300":"\"gold\": 700","\"stone\": 300":"\"stone\": 300","\"metal\": 300":"\"metal\": 80"})
	assert(scene.sim.build(1,"barracks",-200,-200))
	scene.advance(7500000)
	pick(2)
	key(KEY_3,true)
	pick(6)
	assert(scene.economy.focus == 6)
	key(KEY_1,true)
	pick(8)
	assert(scene.economy.focus == 8)
	key(KEY_2,true)
	# A recalled Palace takes its own commands.
	key(KEY_3)
	key(KEY_1)
	assert(scene.economy.focus == 6 and scene.economy.commands.Upgrade.visible)
	key(KEY_U) # U upgrades (T120)
	scene.advance(8050000)
	assert(scene.sim.level() == 2)
	# Digits always recall, at a barracks too; K then P recruits there (T120).
	key(KEY_2)
	assert(scene.economy.focus == 8 and scene.sim.sites()[8][1] == 0)
	key(KEY_1)
	assert(scene.economy.focus == 6 and scene.sim.sites()[8][1] == 0)
	key(KEY_2)
	key(KEY_K)
	key(KEY_P)
	assert(scene.economy.focus == 8 and scene.sim.sites()[8][1] == 1)
	key(KEY_ESCAPE)
	key(KEY_3)
	assert(selection() == [2] and scene.economy.focus == 0)

func looking_at():
	return scene.economy.ground(root.get_visible_rect().size / 2)

func double_press_centres():
	start()
	pick(2)
	key(KEY_4,true)
	pick(6)
	key(KEY_5,true)
	scene.camera.position = scene.home + Vector3(20,0,10)
	var away = scene.camera.position
	key(KEY_4)
	assert(scene.camera.position == away)
	key(KEY_4)
	assert(looking_at().distance_to(Vector3(0,0,3)) < 0.05)
	# Two different groups, or two slow presses, are not a double press.
	scene.camera.position = away
	key(KEY_5)
	key(KEY_4)
	assert(scene.camera.position == away)
	# A SceneTree timer may count one long frame as the wait, so watch the clock.
	var pressed = Time.get_ticks_msec()
	while Time.get_ticks_msec() - pressed < 400:
		await process_frame
	key(KEY_4)
	assert(scene.camera.position == away)

func bar_shows_groups():
	start()
	var bar = scene.economy.get_node("Groups")
	assert(bar.get_children().filter(func(button): return button.visible).is_empty())
	pick(1)
	key(KEY_1,true)
	pick(2)
	key(KEY_1,false,true)
	key(KEY_3,true)
	await process_frame
	await process_frame
	var shown = bar.get_children().filter(func(button): return button.visible)
	assert(shown.map(func(button): return button.text) == ["1  ×2","3  ×1"])
	assert(shown[1].button_pressed and not shown[0].button_pressed)
	# Clicking recalls without disturbing the battlefield behind it. The bar
	# sits just above the bottom left block (T120).
	var point = UI.centre(shown[0])
	assert(root.get_visible_rect().has_point(point))
	var block = Style.screen_rect(scene.economy.region("block"))
	assert(not block.has_point(point) and point.y < block.position.y and point.x < block.end.x)
	click(point)
	assert(selection() == [1,2] and not scene.dragging)
	# Casualties leave their groups. An empty group leaves the bar.
	scene.reset()
	var duel = {"version":1,"entities":[
		{"id":1,"type":"unit","tick":1,"x":0,"z":0},
		{"id":2,"type":"unit","tick":1,"x":2,"z":4,"hp":1},
		{"id":3,"type":"unit","tick":1,"x":4,"z":4,"team":2,"hp":5000}]}
	assert(scene.sim.reset(JSON.stringify(duel)) == "")
	scene.economy.restart()
	scene.advance(50000)
	pick(2)
	key(KEY_2,true)
	key(KEY_1,true)
	pick(1)
	key(KEY_1,false,true)
	assert(shown[0].text == "1  ×2" and bar.get_child(1).visible)
	assert(scene.sim.attack(2,3))
	scene.advance(3000000)
	assert(not scene.actors.has_node("2"))
	assert(shown[0].text == "1  ×1" and not bar.get_child(1).visible)

func idle_peasants_are_found(by_mouse):
	start({"\"gold\": 300":"\"gold\": 90"})
	var button = scene.economy.idle_button
	assert(scene.sim.recruit(6,"Peasant"))
	scene.advance(3400000)
	await process_frame
	await process_frame
	assert(button.is_visible_in_tree() and button.text.contains("2"))
	var next = func():
		if by_mouse:
			click(UI.centre(button))
		else:
			key(KEY_PERIOD)
	scene.camera.position = scene.home + Vector3(20,0,10)
	next.call()
	assert(selection() == [1])
	assert(looking_at().distance_to(Vector3(-3,0,1)) < 0.05)
	next.call()
	assert(selection().size() == 1 and selection() != [1])
	var recruit = selection()[0]
	next.call()
	assert(selection() == [1])
	# Busy Peasants leave the count. With none idle the button hides.
	assert(scene.sim.move_to(1,0,-1400) and scene.sim.move_to(recruit,-900,0))
	scene.advance(50000)
	assert(not button.visible)
	key(KEY_PERIOD)
	assert(selection() == [1])
	assert(scene.economy.status.text == "No idle Peasants")

func minimap_takes_orders():
	start()
	var minimap = scene.economy.get_node("Minimap")
	var camera_before = scene.camera.position
	var knight = scene.actors.get_node("2")
	var goal = Style.screen_rect(minimap).position + Style.screen_rect(minimap).size * Vector2(0.75,0.5)
	click(goal,MOUSE_BUTTON_RIGHT)
	scene.advance(500000)
	assert(knight.position == Vector3(0,0,3))
	pick(2)
	click(goal,MOUSE_BUTTON_RIGHT)
	scene.advance(45000000) # 108 units east
	assert(knight.position.distance_to(Vector3(108,0,0)) < 0.3)
	assert(scene.camera.position == camera_before and selection() == [2])

func recall_ends_placement():
	start({"\"gold\": 300":"\"gold\": 100","\"stone\": 300":"\"stone\": 100"})
	pick(2)
	key(KEY_1,true)
	pick(1)
	key(KEY_B)
	key(KEY_B) # B opens the buildings; b is the Barracks card
	assert(scene.economy.placing == "barracks")
	key(KEY_1)
	assert(scene.economy.placing == "" and not scene.economy.ghost.visible)
