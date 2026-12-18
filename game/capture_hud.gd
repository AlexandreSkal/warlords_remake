extends SceneTree

# Captures the Classic UI (T120) for the Hub. Needs a real renderer, so run it
# under a headless gamescope (see game/README.md):
#   gamescope --backend headless -W 1920 -H 1080 -w 1920 -h 1080 -- \
#     godot --path game --script capture_hud.gd -- <out-dir> [1920x1080]
# The optional size suffixes the file names when it is not 1920x1080.
# Writes classic-hero.png (Hero selected, build dialog open) and
# classic-building.png (a Barracks with its queue and the produce dialog).
const Scenes = preload("res://test_scenes.gd")

func _initialize():
	var args = OS.get_cmdline_user_args()
	var out = args[0] if args.size() > 0 else "/tmp"
	var size = Vector2i(1920, 1080)
	if args.size() > 1:
		size = Vector2i(int(args[1].get_slice("x", 0)), int(args[1].get_slice("x", 1)))
	root.size = size
	root.content_scale_size = size
	root.content_scale_mode = Window.CONTENT_SCALE_MODE_VIEWPORT
	var scene = load("res://main.tscn").instantiate()
	root.add_child(scene)
	await process_frame
	scene.set_process(false)
	# Park the pointer over the open battlefield so no tooltip shows.
	root.warp_mouse(Vector2(size.x * 0.6, size.y * 0.4))
	var text = Scenes.scene_with_palaces()
	text = RegEx.create_from_string("\"resources\": \\{[^}]*\\}").sub(text, "\"resources\": {\"gold\": 2400, \"stone\": 1800, \"metal\": 900, \"crystal\": 600}")
	assert(scene.sim.reset(text) == "")
	scene.economy.restart()
	scene.advance(50000)
	assert(scene.sim.build(1, "barracks", 800, -200))
	scene.advance(9000000)
	var barracks = scene.sim.sites().keys().filter(func(id): return scene.actors.has_node(str(id)) and scene.actors.get_node(str(id)).get_meta("kind") == "barracks")[0]
	scene.select([scene.actors.get_node("2")])
	scene.economy.open_build("build")
	scene.advance(100000)
	var suffix = "" if size == Vector2i(1920, 1080) else "-%dx%d" % [size.x, size.y]
	await shot(out + "/classic-hero" + suffix + ".png")
	scene.select([])
	scene.economy.focus_site(barracks)
	for i in 4:
		scene.economy.recruit("Pikeman")
	scene.economy.open_produce()
	scene.advance(2000000)
	await shot(out + "/classic-building" + suffix + ".png")
	quit()

func shot(path: String):
	for i in 3:
		await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(path)
	print("Saved ", path)
