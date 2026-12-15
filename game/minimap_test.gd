extends SceneTree

func _initialize():
	root.content_scale_size = Vector2i(960,540)
	root.content_scale_mode = Window.CONTENT_SCALE_MODE_VIEWPORT
	var scene = load("res://main.tscn").instantiate()
	root.add_child(scene)
	await process_frame
	scene.set_process(false)
	scene.advance(50000)
	var minimap = scene.get_node_or_null("Economy/Minimap")
	assert(minimap != null)
	var previous = scene.camera.position
	var zoom = scene.camera.size
	var point = minimap.get_global_rect().position + minimap.size * Vector2(0.75,0.5)
	for down in [true,false]:
		var event = InputEventMouseButton.new()
		event.position = point
		event.button_index = MOUSE_BUTTON_LEFT
		event.pressed = down
		root.push_input(event,true)
	assert(scene.camera.position.x > previous.x + 12)
	var center = minimap.ground_at(root.get_visible_rect().size / 2)
	assert(center.distance_to(Vector3(18,0,0)) < 0.05)
	assert(scene.camera.size == zoom and not scene.dragging)
	scene.reset()
	assert(scene.camera.position == previous)
	quit()
