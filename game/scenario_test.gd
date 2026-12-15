extends SceneTree

func _initialize():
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
	if sim.snapshot() != [[1,"unit",-3.0,1.0,1,100,100,"Peasant"], [2,"unit",0.0,3.0,1,100,100,"Knight"], [3,"building",2.0,-2.0,0,0,0,""], [4,"unit",3.0,1.0,2,100,100,"Knight"], [5,"unit",12.0,0.0,2,100,100,"Peasant"]]:
		push_error("Unexpected native snapshot")
		quit(1)
		return
	if not sim.has_method("move_to") or not sim.move_to(1, -200, 100):
		push_error("Missing native move order")
		quit(1)
		return
	sim.step()
	assert(is_equal_approx(sim.snapshot()[0][2], -2.85))
	sim.reset(FileAccess.get_file_as_string("res://bin/scene.json"))
	sim.step()
	assert(sim.attack(2,4))
	for tick in 100:
		sim.step()
	assert(sim.snapshot().size() == 4 and sim.snapshot()[1][0] == 3)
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
		if scene.sim.tick() != 2 or scene.sim.snapshot() != sim.snapshot() or scene.actors.get_child_count() != 5:
			push_error("Frame schedule or reset mismatch")
			quit(1)
			return
		for row in sim.snapshot():
			var actor = scene.actors.get_node_or_null(str(row[0]))
			if not actor or actor.position != Vector3(row[2], 0, row[3]):
				push_error("Bad actor placement")
				quit(1)
				return
	if "--capture" in OS.get_cmdline_user_args():
		await process_frame
		await process_frame
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png("/tmp/warlords-demo.png")
	quit(0)
