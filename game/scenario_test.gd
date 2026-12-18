extends SceneTree

func _initialize():
	root.content_scale_size = Vector2i(960,540)
	root.content_scale_mode = Window.CONTENT_SCALE_MODE_VIEWPORT
	if not ClassDB.class_exists("WarlordsSimulation"):
		push_error("Missing WarlordsSimulation extension")
		quit(1)
		return
	var sim = ClassDB.instantiate("WarlordsSimulation")
	var error = sim.reset(FileAccess.get_file_as_string("res://bin/scene.json"))
	if error != "" or sim.snapshot() != []:
		push_error("Reset failed")
		quit(1)
		return
	sim.step()
	if sim.snapshot() != [[1,"unit",-3.0,1.0,1,10,10,"Peasant"], [2,"unit",0.0,3.0,1,300,300,"Hero"], [4,"unit",108.0,-3.0,2,300,300,"Hero"], [5,"unit",111.0,-1.0,2,10,10,"Peasant"],
			[900000000,"celestial temple",36.0,-50.0,0,600,600,""], [900000001,"dragon temple",36.0,50.0,0,600,600,""],
			[900000002,"elemental temple",72.0,50.0,0,600,600,""], [900000003,"infernal temple",72.0,-50.0,0,600,600,""]]:
		push_error("Unexpected native snapshot")
		quit(1)
		return
	if not sim.has_method("move_to") or not sim.move_to(1, -200, 100):
		push_error("Missing native move order")
		quit(1)
		return
	sim.step()
	assert(is_equal_approx(sim.snapshot()[0][2], -2.89))
	sim.reset(FileAccess.get_file_as_string("res://bin/scene.json"))
	sim.step()
	assert(not sim.attack(2,4)) # Hidden by fog
	sim.reset(FileAccess.get_file_as_string("res://bin/scene.json").replace("\"fog\": true","\"fog\": false"))
	sim.step()
	assert(sim.attack(2,4))
	for tick in 2000: # The heroes start 108 units apart
		sim.step()
	# Both Heroes are hurt; blue's may already have fallen to red's camp.
	var heroes = sim.snapshot().filter(func(row): return row[7] == "Hero")
	assert(heroes.size() >= 1 and heroes.all(func(row): return row[5] < 300))
	assert(heroes.any(func(row): return row[0] == 4))
	sim.reset(FileAccess.get_file_as_string("res://bin/scene.json"))
	sim.step()
	var scene = load("res://main.tscn").instantiate()
	root.add_child(scene)
	await process_frame
	scene.set_process(false)
	if not scene.has_method("advance"):
		push_error("Main scene cannot advance")
		quit(1)
		return
	for schedule in [[100000], [16000, 19000, 15000, 50000]]:
		scene.reset()
		for elapsed in schedule:
			scene.advance(elapsed)
		if scene.sim.tick() != 2 or scene.sim.snapshot() != sim.snapshot() or scene.actors.get_child_count() != 2:
			push_error("Frame schedule or reset mismatch")
			quit(1)
			return
		for row in sim.view():
			var actor = scene.actors.get_node_or_null(str(row[0]))
			if not actor or actor.position != Vector3(row[2], 0, row[3]):
				push_error("Bad actor placement")
				quit(1)
				return
	# No Palace at the start (T102): the Hero's bar stays clear of the top panel.
	var hero_bar = scene.actors.get_node("2/Health")
	assert(hero_bar.position.y > root.content_scale_size.y * 0.12)
	if "--capture" in OS.get_cmdline_user_args():
		await process_frame
		await process_frame
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png("/tmp/warlords-demo.png")
	quit(0)
