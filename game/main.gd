extends Node3D

const Models = preload("res://visuals/models.gd")
const TICK_US = 50000
var sim = WarlordsSimulation.new()
var actors = Node3D.new()
var remainder_us := 0
var camera: Camera3D
var selected: Array[Node3D] = []

func _ready():
	Models.landscape(self)
	camera = get_viewport().get_camera_3d()
	add_child(actors)
	reset()

func reset():
	var error = sim.reset(FileAccess.get_file_as_string("res://bin/scene.json"))
	if error != "":
		push_error(error)
		get_tree().quit(1)
		return
	remainder_us = 0
	selected.clear()
	for actor in actors.get_children():
		actor.free()

func _unhandled_key_input(event):
	if event.is_action_pressed("ui_accept"):
		reset()

func _process(delta):
	advance(roundi(delta * 1000000))

func advance(elapsed_us: int):
	remainder_us += elapsed_us
	if remainder_us < TICK_US:
		return
	while remainder_us >= TICK_US:
		remainder_us -= TICK_US
		sim.step()
	for row in sim.snapshot():
		var actor = actors.get_node_or_null(str(row[0]))
		if not actor:
			actor = Models.create(row[1])
			if row[1] == "unit":
				var ring = TorusMesh.new()
				ring.inner_radius = 0.65
				ring.outer_radius = 0.74
				var highlight = Models.part(actor, ring, Vector3.UP * 0.09, "28ffb3")
				highlight.name = "Selected"
				highlight.visible = false
			actor.name = str(row[0])
			actors.add_child(actor)
		actor.position = Vector3(row[2], 0, row[3])

func order_move(point: Vector2):
	var target = Plane(Vector3.UP, 0).intersects_ray(camera.project_ray_origin(point), camera.project_ray_normal(point))
	if target == null:
		return
	for actor in selected:
		sim.move_to(int(actor.name), roundi(target.x * 100), roundi(target.z * 100))

func _unhandled_input(event):
	if event is InputEventMouseButton and event.pressed:
		if event.button_index == MOUSE_BUTTON_LEFT:
			select_units(event.position)
		elif event.button_index == MOUSE_BUTTON_RIGHT:
			order_move(event.position)

func select_units(point: Vector2):
	selected.clear()
	var best = INF
	for actor in actors.get_children():
		var highlight = actor.get_node_or_null("Selected")
		if not highlight:
			continue
		highlight.visible = false
		var feet = camera.unproject_position(actor.position)
		var head = camera.unproject_position(actor.position + Vector3.UP * 1.9)
		var radius = camera.unproject_position(actor.position + camera.basis.x * 0.65).distance_to(feet)
		var distance = point.distance_to(Geometry2D.get_closest_point_to_segment(point, feet, head))
		if distance <= radius and distance < best:
			selected.assign([actor])
			best = distance
	for actor in selected:
		actor.get_node("Selected").visible = true
