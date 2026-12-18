extends SceneTree

# The red camp acts behind the fog, so read the simulation directly.
func row(scene,id):
	return scene.sim.snapshot().filter(func(entry): return entry[0]==id)[0]

# Red rows of a building kind or a unit role.
func red(scene,name):
	return scene.sim.snapshot().filter(func(entry): return entry[4]==2 and (entry[1]==name or entry[7]==name))

func _initialize():
	root.content_scale_size = Vector2i(960,540)
	root.content_scale_mode = Window.CONTENT_SCALE_MODE_VIEWPORT
	var scene = load("res://main.tscn").instantiate()
	root.add_child(scene)
	await process_frame
	scene.set_process(false)
	scene.reset()
	assert(scene.sim.has_method("outcome"))
	assert(scene.sim.countdown() == 1200)
	scene.advance(59950000)
	# Red founded its own Palace (T102), then a Barracks.
	var palace = red(scene,"palace")
	assert(palace.size() == 1 and scene.sim.sites()[palace[0][0]][0] == 0)
	assert(not scene.sim.recruit(palace[0][0],"Peasant")) # Not blue's
	assert(red(scene,"barracks").size() == 1)
	assert(scene.sim.outcome() == "playing")
	# The red Hero takes mines while the camp raises its first Pikeman to send.
	assert(row(scene,4)[7] == "Hero" and scene.sim.deposits()[4][5] == 2)
	scene.advance(10000000)
	var pikemen = red(scene,"Pikeman")
	assert(pikemen.size() > 0 and pikemen[0][2] < 108)
	# Red marches about 120 units before it wins.
	for i in 60:
		if scene.sim.outcome() != "playing":
			break
		scene.advance(10000000)
	assert(scene.sim.outcome() == "defeat")
	assert(scene.has_node("Match"))
	assert(scene.match_ui.result.visible and scene.match_ui.title.text == "Defeat")
	var last = scene.sim.tick()
	scene.advance(3000000)
	assert(scene.sim.tick() == last)
	if "--capture" in OS.get_cmdline_user_args():
		await process_frame
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png("/tmp/match61.png")
	var event = InputEventKey.new()
	event.keycode = KEY_ENTER
	event.pressed = true
	root.push_input(event,true)
	scene.advance(50000)
	assert(scene.sim.outcome() == "playing" and not scene.match_ui.result.visible)
	assert(scene.match_ui.timer.text.contains("60"))
	# Isolate victory against a surviving Palace without a funded worker queue.
	scene.reset()
	var siege = {"version":1,"enemy_attack_tick":1200,"entities":[
		{"id":1,"type":"unit","name":"Knight","x":0,"z":0,"tick":1},
		{"id":2,"type":"palace","team":2,"x":6,"z":0,"tick":1}]}
	assert(scene.sim.reset(JSON.stringify(siege)) == "")
	scene.advance(50000)
	assert(scene.sim.outcome() == "playing" and scene.sim.attack(1,2))
	scene.advance(120000000)
	assert(not scene.actors.has_node("2") and scene.sim.sites().is_empty())
	assert(scene.match_ui.result.visible and scene.match_ui.title.text == "Victory")
	quit()
