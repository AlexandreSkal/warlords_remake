extends SceneTree

var scene

func click(point, button := MOUSE_BUTTON_LEFT, shift := false):
	for down in [true,false]:
		var event = InputEventMouseButton.new()
		event.position = point
		event.button_index = button
		event.shift_pressed = shift
		event.pressed = down
		root.push_input(event,true)

func screen(x, z, height := 0.0):
	return scene.camera.unproject_position(Vector3(x,height,z))

func order(x, z, shift := false):
	click(screen(x,z),MOUSE_BUTTON_RIGHT,shift)

func pick(id):
	click(scene.camera.unproject_position(scene.actors.get_node(str(id)).position + Vector3.UP))

# Where the dots are, rounded to tenths.
func dots():
	return scene.markers.dots().map(func(dot): return Vector2(snappedf(dot.position.x,0.1),snappedf(dot.position.z,0.1)))

func start():
	scene.reset()
	scene.advance(50000)

func _initialize():
	root.content_scale_size = Vector2i(960,540)
	root.content_scale_mode = Window.CONTENT_SCALE_MODE_VIEWPORT
	scene = load("res://main.tscn").instantiate()
	root.add_child(scene)
	await process_frame
	scene.set_process(false)
	shift_queues_points()
	flags_lead_recruits()
	quit()

func shift_queues_points():
	start()
	pick(2)
	assert(dots() == [])
	order(2,1)
	assert(dots() == [Vector2(2,1)])
	order(5,-2,true)
	order(1,-2,true)
	assert(dots() == [Vector2(2,1),Vector2(5,-2),Vector2(1,-2)])
	scene.advance(1200000)
	assert(dots() == [Vector2(5,-2),Vector2(1,-2)])
	# Dots belong to the selection.
	pick(1)
	assert(dots() == [])
	pick(2)
	assert(dots().size() == 2)
	scene.advance(4000000)
	assert(dots() == [])
	assert(scene.actors.get_node("2").position.distance_to(Vector3(1,0,-2)) < 0.05)
	# An order without Shift starts over. The minimap queues too.
	order(3,0)
	order(5,0,true)
	order(2,0)
	assert(dots() == [Vector2(2,0)])
	var minimap = scene.economy.get_node("Minimap")
	click(minimap.global_position + minimap.size * Vector2(0.75,0.5),MOUSE_BUTTON_RIGHT,true)
	assert(dots() == [Vector2(2,0),Vector2(18,0)])
	# With Shift, a deposit is just another place to visit.
	pick(1)
	order(-1,0)
	order(-5,0,true)
	assert(dots().size() == 2)
	scene.reset()
	assert(dots() == [])

func flags_lead_recruits():
	start()
	var flag = scene.markers.flag
	assert(not flag.visible)
	# Nothing selected: a right-click does nothing.
	order(3,0)
	click(screen(-6,-3,1))
	assert(scene.economy.focus == 6 and not flag.visible)
	order(3,0)
	assert(flag.visible and flag.position.distance_to(Vector3(3,0,0)) < 0.05)
	assert(scene.economy.status.text.begins_with("Recruits will gather here"))
	# Only the selected building shows its flag.
	pick(2)
	assert(not flag.visible)
	click(screen(-6,-3,1))
	assert(flag.visible)
	assert(scene.sim.train_peasant(6))
	scene.advance(10000000)
	var recruits = scene.sim.snapshot().filter(func(row): return row[4] == 1 and row[0] > 6)
	assert(recruits.size() == 1)
	assert(Vector2(recruits[0][2],recruits[0][3]).distance_to(Vector2(3,0)) < 0.1)
	# The minimap moves the flag. Right-clicking the building removes it.
	var minimap = scene.economy.get_node("Minimap")
	click(minimap.global_position + minimap.size * Vector2(0.75,0.5),MOUSE_BUTTON_RIGHT)
	assert(flag.position.distance_to(Vector3(18,0,0)) < 0.05)
	order(-6,-3)
	assert(not flag.visible)
	assert(scene.economy.focus == 6)
	order(3,0)
	scene.reset()
	assert(not flag.visible)
	# Barracks and shrines have their own flags.
	start()
	assert(scene.sim.build(1,"barracks",200,-200))
	scene.advance(50000)
	click(screen(2,-2,0.2))
	assert(scene.economy.focus == 8)
	order(5,0)
	assert(flag.visible)
	click(screen(-6,-3,1))
	assert(scene.economy.focus == 6 and not flag.visible)
	# An enemy building takes no flag.
	assert(not scene.sim.rally(7,0,0))
