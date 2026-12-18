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
	# The Classic UI scales its layer, so read the rectangle on the screen (T120).
	var area = minimap.get_global_transform_with_canvas() * Rect2(Vector2.ZERO, minimap.size)
	var point = area.position + area.size * Vector2(0.75,0.5)
	for down in [true,false]:
		var event = InputEventMouseButton.new()
		event.position = point
		event.button_index = MOUSE_BUTTON_LEFT
		event.pressed = down
		root.push_input(event,true)
	assert(scene.camera.position.x > previous.x + 12)
	var center = minimap.ground_at(root.get_visible_rect().size / 2)
	assert(center.distance_to(Vector3(108,0,0)) < 0.05)
	assert(scene.camera.size == zoom and not scene.dragging)
	scene.reset()
	assert(scene.camera.position == previous)
	# Only explored deposits are marked: the four around the blue camp.
	scene.advance(50000)
	assert(minimap.markers().filter(func(mark): return mark.kind == "deposit").size() == 4)
	assert(minimap.markers().filter(func(mark): return mark.kind == "actor").size() == 2) # No Palace yet (T102)
	var ground = minimap.get_node("Ground")
	assert(ground.size == minimap.size and ground.material.get_shader_parameter("vision") == scene.fog.texture)
	# The headless renderer draws nothing, so check real pixels on the desktop.
	if "--capture" in OS.get_cmdline_user_args():
		await process_frame
		await process_frame
		await RenderingServer.frame_post_draw
		var image = root.get_texture().get_image()
		var corner = image.get_pixelv(area.position + Vector2(8,area.size.y-8))
		var base = image.get_pixelv(area.position + area.size/2 + Vector2(2,-9))
		assert(corner.v < 0.15 and base.g > 0.35 and base.g > base.r)
		image.save_png("/tmp/minimap73.png")
	quit()
