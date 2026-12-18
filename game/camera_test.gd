extends SceneTree

const Scenes = preload("res://test_scenes.gd")
const UI = preload("res://ui_helpers.gd")

var scene

func wheel(button, times):
	for i in times:
		var event = InputEventMouseButton.new()
		event.button_index = button
		event.position = Vector2(480,200)
		event.pressed = true
		root.push_input(event,true)

func on_screen(point):
	return root.get_visible_rect().has_point(scene.camera.unproject_position(point)) and scene.camera.is_position_in_frustum(point)

func _initialize():
	root.content_scale_size = Vector2i(960,540)
	root.content_scale_mode = Window.CONTENT_SCALE_MODE_VIEWPORT
	scene = load("res://main.tscn").instantiate()
	root.add_child(scene)
	await process_frame
	scene.set_process(false)
	scene.reset()
	assert(scene.sim.reset(Scenes.scene_with_palaces()) == "")
	scene.economy.restart()
	scene.advance(50000)
	# The opening view covers the base and 15 units of ground around it.
	for side in [Vector3(15,0,0),Vector3(-15,0,0),Vector3(0,0,15),Vector3(0,0,-15)]:
		assert(on_screen(side))
	var bar = scene.actors.get_node("2/Health")
	scene.position_bars()
	var near = bar.size.x
	var labels = [scene.actors.get_node("6/Badge")]
	var text = labels.map(func(label): return label.pixel_size)
	# Zoomed out, the whole map is in view and nothing is cut by the camera.
	wheel(MOUSE_BUTTON_WHEEL_DOWN,40)
	scene.look_at_ground(Vector3.ZERO)
	for x in [-36,36]:
		for z in [-36,36]:
			assert(on_screen(Vector3(x,0,z)))
	for corner in [Vector2.ZERO,Vector2(960,0),Vector2(0,540),Vector2(960,540)]:
		assert(scene.economy.ground(corner) != null)
	# Bars of neighbours in a formation, 2.4 units apart, do not overlap.
	scene.position_bars()
	var gap = scene.camera.unproject_position(Vector3(2.4,0,0)).distance_to(scene.camera.unproject_position(Vector3.ZERO))
	assert(bar.size.x < near and bar.size.x <= gap)
	for i in labels.size():
		assert(labels[i].pixel_size < text[i] * 0.7)
	var far = scene.camera.size
	wheel(MOUSE_BUTTON_WHEEL_UP,60)
	assert(scene.camera.size <= 12 and scene.camera.size < far)
	assert(is_equal_approx(scene.camera.size,scene.ZOOM_NEAR))
	scene.reset()
	assert(scene.camera.size == scene.ZOOM_START)
	# T119: the arrow keys and the mouse at a screen edge move the camera; WASD does not.
	var origin = scene.camera.position
	for code in [KEY_W, KEY_A, KEY_S, KEY_D]:
		UI.hold(code, true)
		scene._process(0.5)
		UI.hold(code, false)
	assert(scene.camera.position == origin)
	var moved = {}
	for code in [KEY_LEFT, KEY_RIGHT, KEY_UP, KEY_DOWN]:
		scene.camera.position = origin
		UI.hold(code, true)
		scene._process(0.5)
		UI.hold(code, false)
		moved[code] = scene.camera.position - origin
		assert(moved[code].length() > 1)
	var edges = {KEY_LEFT: Vector2(1,270), KEY_RIGHT: Vector2(959,270), KEY_UP: Vector2(480,1), KEY_DOWN: Vector2(480,539)}
	for code in edges:
		scene.camera.position = origin
		var motion = InputEventMouseMotion.new()
		motion.position = edges[code]
		root.push_input(motion, true)
		scene._process(0.5)
		assert((scene.camera.position - origin).is_equal_approx(moved[code]), str(code))
	# Away from the edges the camera stays.
	var motion = InputEventMouseMotion.new()
	motion.position = Vector2(480,270)
	root.push_input(motion, true)
	scene.camera.position = origin
	scene._process(0.5)
	assert(scene.camera.position == origin)
	# Middle drag pulls the ground along with the cursor.
	scene.camera.position = origin
	var grab = Vector2(400,300)
	var held = scene.economy.ground(grab)
	var drag = InputEventMouseButton.new()
	drag.button_index = MOUSE_BUTTON_MIDDLE
	drag.position = grab
	drag.pressed = true
	root.push_input(drag, true)
	var pull = InputEventMouseMotion.new()
	pull.position = grab + Vector2(120,-80)
	pull.relative = Vector2(120,-80)
	pull.button_mask = MOUSE_BUTTON_MASK_MIDDLE
	root.push_input(pull, true)
	drag = drag.duplicate()
	drag.position = pull.position
	drag.pressed = false
	root.push_input(drag, true)
	var under = scene.economy.ground(pull.position)
	assert(Vector2(under.x,under.z).distance_to(Vector2(held.x,held.z)) < 0.05, str(under, held))
	quit()
