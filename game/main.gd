extends Node3D

const Models = preload("res://visuals/models.gd")
const TICK_US = 50000
var sim = WarlordsSimulation.new()
var actors = Node3D.new()
var remainder_us := 0
var camera: Camera3D
var home: Vector3
var initial_zoom: float
var selected: Array[Node3D] = []

var drag_start: Vector2
var dragging := false
var box := ColorRect.new()

func _ready():
	box.color = Color(0.1, 1, 0.7, 0.3)
	box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(box)

	Models.landscape(self)
	camera = get_viewport().get_camera_3d()
	home = camera.position
	initial_zoom = camera.size
	add_child(actors)
	reset()

func reset():
	var error = sim.reset(FileAccess.get_file_as_string("res://bin/scene.json"))
	if error != "":
		push_error(error)
		get_tree().quit(1)
		return
	camera.position = home
	camera.size = initial_zoom
	remainder_us = 0
	selected.clear()
	dragging = false
	box.hide()
	for actor in actors.get_children():
		actor.free()

func _unhandled_key_input(event):
	if event.is_action_pressed("ui_accept"):
		reset()

func _process(delta):
	var direction = Input.get_vector("ui_left", "ui_right", "ui_up", "ui_down")
	direction.x += int(Input.is_physical_key_pressed(KEY_D)) - int(Input.is_physical_key_pressed(KEY_A))
	direction.y += int(Input.is_physical_key_pressed(KEY_S)) - int(Input.is_physical_key_pressed(KEY_W))
	var right = camera.basis.x
	var motion = right * direction.x + right.cross(Vector3.UP) * direction.y
	var offset = camera.position - home + motion.limit_length() * delta * camera.size
	camera.position = home + offset.clamp(Vector3(-18,0,-18), Vector3(18,0,18))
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
	var half_width = (selected.size() - 1) * 0.75
	var center = clampf(target.x, -18 + half_width, 18 - half_width)
	for i in selected.size():
		var offset = (i - (selected.size() - 1) * 0.5) * 1.5
		var x = center + offset
		var z = clampf(target.z, -18, 18)
		sim.move_to(int(selected[i].name), roundi(x * 100), roundi(z * 100))

func _unhandled_input(event):
	if event is InputEventMouseMotion and dragging:
		var area = Rect2(drag_start, event.position - drag_start).abs()
		box.position = area.position
		box.size = area.size
		box.show()
	if not event is InputEventMouseButton:
		return
	if event.button_index == MOUSE_BUTTON_LEFT:
		if event.pressed:
			drag_start = event.position
			dragging = true
		elif dragging:
			dragging = false
			box.hide()
			select_units(event.position)
	elif event.button_index == MOUSE_BUTTON_RIGHT and event.pressed:
		order_move(event.position)
	elif event.pressed and event.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN]:
		var scale_factor = 0.9 if event.button_index == MOUSE_BUTTON_WHEEL_UP else 1.0 / 0.9
		camera.size = clampf(camera.size * scale_factor, 6, 18)

func select_units(point: Vector2):
	selected.clear()
	var area = Rect2(drag_start, point - drag_start).abs()
	var best = INF
	for actor in actors.get_children():
		var highlight = actor.get_node_or_null("Selected")
		if not highlight:
			continue
		highlight.visible = false
		if area.size.length() > 5:
			if area.has_point(camera.unproject_position(actor.position + Vector3.UP)):
				selected.append(actor)
			continue
		var feet = camera.unproject_position(actor.position)
		var head = camera.unproject_position(actor.position + Vector3.UP * 1.9)
		var radius = camera.unproject_position(actor.position + camera.basis.x * 0.65).distance_to(feet)
		var distance = point.distance_to(Geometry2D.get_closest_point_to_segment(point, feet, head))
		if distance <= radius and distance < best:
			selected.assign([actor])
			best = distance
	for actor in selected:
		actor.get_node("Selected").visible = true
