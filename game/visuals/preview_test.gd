extends SceneTree

func _initialize():
	var scene = load("res://visuals/preview.tscn")
	if not scene:
		quit(1)
		return
	var preview = scene.instantiate()
	root.add_child(preview)
	await process_frame
	var trees = JSON.parse_string(FileAccess.get_file_as_string("res://bin/scene.json")).trees100
	var trunks = get_nodes_in_group("trees")
	assert(trunks.size() == trees.size())
	for i in trees.size():
		assert(trunks[i].global_position.is_equal_approx(Vector3(trees[i][0],0,trees[i][1]) / 100))
	var camera = root.get_camera_3d()
	for kind in ["Unit", "Building"]:
		var model = preview.get_node_or_null(kind)
		if not model or not camera or not camera.is_position_in_frustum(model.global_position):
			push_error("Missing or offscreen: " + kind)
			quit(1)
			return
	if "--capture" in OS.get_cmdline_user_args():
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png("/tmp/warlords-preview.png")
	quit(0)
