extends SceneTree

func _initialize():
	var sim = ClassDB.instantiate("WarlordsSimulation")
	assert(sim.has_method("economy"))
	assert(sim.reset(FileAccess.get_file_as_string("res://bin/scene.json")) == "")
	sim.step()
	assert(sim.economy().gold == 80 and sim.deposits().size() == 12)
	assert(not sim.gather(2,0) and not sim.gather(5,0))
	assert(not sim.build(2,"barracks",-200,0))
	assert(sim.gather(1,0))
	for i in 50:
		sim.step()
	assert(sim.economy().gold == 90)
	assert(sim.can_build(1,"barracks",-200,0))
	assert(sim.build(1,"barracks",-200,0))
	assert(sim.sites()[8] == [80,0,0,1,0])
	for i in 115:
		sim.step()
	assert(sim.train(8))
	assert(sim.sites()[8] == [0,1,60,1,0])
	for i in 60:
		sim.step()
	assert(sim.snapshot().back()[0] == 9)
	root.content_scale_size = Vector2i(960,540)
	root.content_scale_mode = Window.CONTENT_SCALE_MODE_VIEWPORT
	var scene = load("res://main.tscn").instantiate()
	root.add_child(scene)
	await process_frame
	scene.set_process(false)
	for mouse in [false,true]:
		await exercise_economy(scene,mouse)
	quit()

func exercise_economy(scene,mouse):
	scene.reset()
	scene.advance(50000)
	var camera = root.get_camera_3d()
	click(MOUSE_BUTTON_LEFT, camera.unproject_position(Vector3(-3,1,1)))
	click(MOUSE_BUTTON_RIGHT, camera.unproject_position(Vector3(-5,0.4,0)))
	scene.advance(2500000)
	assert(scene.sim.economy().gold == 90)
	assert(scene.has_node("Economy"))
	await command(scene,mouse,KEY_B)
	click(MOUSE_BUTTON_LEFT, camera.unproject_position(Vector3(-6,0,-3)))
	assert(scene.sim.sites().size() == 2)
	click(MOUSE_BUTTON_LEFT, camera.unproject_position(Vector3(-2,0,0)))
	scene.advance(50000)
	assert(scene.sim.sites().size() == 3 and scene.actors.has_node("8"))
	assert(scene.actors.get_node("8").get_meta("kind") == "barracks")
	assert(scene.sim.economy().stone == 0)
	scene.advance(5750000)
	assert(scene.sim.sites()[8][0] == 0)
	click(MOUSE_BUTTON_LEFT,camera.unproject_position(Vector3(-2,1,0)))
	await command(scene,mouse,KEY_T)
	assert(scene.sim.sites()[8][1] == 1)
	key(KEY_P)
	assert(scene.sim.sites()[8][1] == 1)
	click(MOUSE_BUTTON_LEFT,camera.unproject_position(Vector3(-6,1,-3)))
	assert(scene.economy.peasant_button.visible and not scene.economy.recruit_button.visible)
	await command(scene,mouse,KEY_P)
	assert(scene.sim.sites()[6][1] == 1)
	scene.advance(3000000)
	var knights = scene.sim.snapshot().filter(func(row): return row[4]==1 and row[7]=="Knight" and row[0]!=2)
	assert(knights.size()==1)
	var recruit = scene.actors.get_node(str(knights[0][0]))
	click(MOUSE_BUTTON_LEFT,camera.unproject_position(recruit.position + Vector3.UP))
	assert(scene.selected == [recruit])
	key(KEY_B)
	assert(scene.economy.placing.is_empty())
	scene.advance(3000000)
	var workers = scene.sim.snapshot().filter(func(row): return row[4] == 1 and row[7] == "Peasant")
	assert(workers.size() == 2 and scene.actors.has_node(str(workers[1][0])))
	scene.reset()
	scene.advance(50000)
	assert(scene.sim.sites().size() == 2 and scene.sim.economy().gold == 80)
	assert(not scene.actors.has_node("9"))
	click(MOUSE_BUTTON_LEFT,camera.unproject_position(Vector3(-3,1,1)))
	click(MOUSE_BUTTON_RIGHT,camera.unproject_position(Vector3(-5,0.4,0)))
	scene.advance(2500000)
	await command(scene,mouse,KEY_H)
	click(MOUSE_BUTTON_LEFT,camera.unproject_position(Vector3(-2,0,0)))
	scene.advance(5750000)
	click(MOUSE_BUTTON_LEFT,camera.unproject_position(Vector3(-2,1,0)))
	await command(scene,mouse,KEY_T)
	scene.advance(3000000)
	assert(scene.sim.economy().crystal == 10)
	assert(scene.actors.get_node("8").get_meta("kind") == "shrine")
	assert(scene.actors.get_node("9").get_meta("role") == "Black Mage")
	assert(scene.actors.get_node("9").has_node("Crest"))
	scene.reset()
	var data = FileAccess.get_file_as_string("res://bin/scene.json")
	data = data.replace("\"gold\": 80", "\"gold\": 700").replace("\"stone\": 30", "\"stone\": 300")
	data = data.replace("\"metal\": 20", "\"metal\": 60")
	assert(scene.sim.reset(data) == "")
	scene.advance(50000)
	click(MOUSE_BUTTON_LEFT,camera.unproject_position(Vector3(-6,1,-3)))
	await command(scene,mouse,KEY_U)
	assert(scene.sim.economy().gold == 660)
	scene.advance(5000000)
	assert(scene.actors.get_node("6/Health").value == 600)
	assert(scene.sim.build(1,"barracks",200,-200))
	scene.advance(7500000)
	click(MOUSE_BUTTON_LEFT,camera.unproject_position(Vector3(2,1,-2)))
	assert(scene.economy.options[2].visible and not scene.economy.options[2].disabled)
	assert(scene.economy.options[5].disabled)
	assert(scene.economy.options[5].text.contains("40 gold"))
	assert(scene.economy.options[4].text.contains("25 gold"))
	await command(scene,mouse,KEY_2)
	assert(scene.sim.sites()[8][1] == 1)
	scene.advance(3000000)
	assert(scene.sim.snapshot().any(func(row): return row[7]=="Mercenary" and row[4]==1))
	key(KEY_5)
	assert(scene.sim.sites()[8][1] == 0)
	key(KEY_2)
	assert(scene.sim.sites()[8][1] == 1)
	click(MOUSE_BUTTON_LEFT,camera.unproject_position(Vector3(-6,1,-3)))
	for tier in [3,4,5]:
		await command(scene,mouse,KEY_U)
		scene.advance(5000000)
		assert(scene.sim.level() == tier)
	assert(scene.sim.build(1,"shrine",-300,400))
	scene.advance(8500000)
	click(MOUSE_BUTTON_LEFT,camera.unproject_position(Vector3(2,1,-2)))
	key(KEY_3)
	assert(scene.sim.sites()[8][1] == 0)
	await command(scene,mouse,KEY_5)
	assert(scene.sim.sites()[8][1] == 1)
	click(MOUSE_BUTTON_LEFT,camera.unproject_position(Vector3(-3,1,4)))
	await command(scene,mouse,KEY_3)
	await command(scene,mouse,KEY_4)
	scene.advance(6500000)
	for role in ["Knight Lord","Red Mage","White Mage"]:
		assert(scene.sim.snapshot().any(func(row): return row[7]==role and row[4]==1))
	assert(scene.sim.level() == 5)

func command(scene,mouse,code):
	if not mouse:
		key(code)
		return
	# Wait for the selected building's command bar to finish layout.
	await process_frame
	await process_frame
	var label = OS.get_keycode_string(code)
	if code >= KEY_2 and code <= KEY_5:
		label = "[" + label + "]"
	var matches = scene.economy.find_children("*","Button",true,false).filter(
		func(button): return button.is_visible_in_tree() and button.text.strip_edges().get_slice(" ",0) == label)
	assert(matches.size()==1, "Expected one visible button for " + label)
	var target = matches[0]
	assert(not target.disabled)
	assert(target.get_global_rect().end.x <= root.get_visible_rect().end.x)
	var point = target.get_global_rect().get_center()
	assert(root.get_visible_rect().has_point(point))
	for down in [true,false]:
		var event = InputEventMouseButton.new()
		event.button_index = MOUSE_BUTTON_LEFT
		event.position = point
		event.pressed = down
		root.push_input(event,true)
		# A refresh while held must preserve the pending release.
		scene.advance(100000)

func click(button, point):
	for down in [true,false]:
		var event = InputEventMouseButton.new()
		event.button_index = button
		event.position = point
		event.pressed = down
		root.push_input(event,true)

func key(code):
	for down in [true,false]:
		var event = InputEventKey.new()
		event.keycode = code
		event.pressed = down
		root.push_input(event,true)
