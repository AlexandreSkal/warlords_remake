extends SceneTree

# Elevation (T107): raised ground is drawn, units stand at its height, and a
# click on a plateau lands where the cursor points, not on the plane below.
func _initialize():
	root.content_scale_size = Vector2i(960,540)
	root.content_scale_mode = Window.CONTENT_SCALE_MODE_VIEWPORT
	var scene = load("res://main.tscn").instantiate()
	root.add_child(scene)
	await process_frame
	scene.set_process(false)
	const Terrain = preload("res://terrain.gd")

	# The prototype map has hills: middle and high ground and ramps.
	var grounds = scene.sim.grounds()
	assert(grounds.size() == 108 * 108)
	for code in [1,2,3,4]:
		assert(code in grounds)
	assert(scene.terrain.mesh != null and scene.terrain.mesh.get_surface_count() > 0)
	scene.advance(50000)
	assert(is_zero_approx(scene.actors.get_node("2").position.y))

	# A middle plateau x 4..14, z -6..6, its high top x 8..12, z -2..2, and a
	# ramp up to the plateau from the west.
	assert(scene.sim.reset(JSON.stringify({"version":1,
		"ground":[{"x0":4,"z0":-6,"x1":14,"z1":6,"level":1},{"x0":8,"z0":-2,"x1":12,"z1":2,"level":2}],
		"ramps":[{"x0":0,"z0":-2,"x1":4,"z1":2,"level":0,"up":"+x"}],
		"entities":[{"id":1,"type":"unit","name":"Knight","x":10,"z":4,"tick":1,"team":1},
			{"id":2,"type":"unit","name":"Knight","x":-6,"z":0,"tick":1,"team":1},
			{"id":3,"type":"unit","name":"Knight","x":2,"z":4,"tick":1,"team":1}]})) == "")
	scene.terrain.build()
	scene.economy.restart()
	scene.advance(50000)
	var rise = Terrain.RISE
	assert(is_equal_approx(scene.actors.get_node("1").position.y, rise))
	assert(is_zero_approx(scene.actors.get_node("2").position.y))
	assert(is_equal_approx(scene.terrain.height(2,0), rise / 2))
	assert(is_equal_approx(scene.terrain.height(10,0), 2 * rise))
	assert(scene.terrain.mesh.get_surface_count() > 0)

	# A click on the plateau finds the plateau under the cursor.
	var point = scene.camera.unproject_position(Vector3(6,rise,0))
	var ground = scene.economy.ground(point)
	assert(ground != null and ground.distance_to(Vector3(6,rise,0)) < 0.1)
	scene.selected.assign([scene.actors.get_node("2")])
	scene.order_move(point)
	var route = scene.sim.waypoints(2)
	assert(route.size() > 0 and route[-1].distance_to(Vector2(6,0)) < 0.1)
	if "--capture" in OS.get_cmdline_user_args():
		await process_frame
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png("/tmp/warlords-elevation.png")
	quit()
