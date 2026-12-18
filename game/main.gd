extends Node3D

const Models = preload("res://visuals/models.gd")
const Settings = preload("res://settings.gd")
const TICK_US = 50000
# Height of the view in world units. The farthest shows the whole map.
const ZOOM_NEAR = 10.0
const ZOOM_START = 34.0
const ZOOM_FAR = 62.0
# How far the view may travel from the blue base, over the 216-unit map.
const MAP_MIN = Vector3(-54,0,-108)
const MAP_MAX = Vector3(162,0,108)
const EDGE = 8 # Pixels at the screen edge that move the camera (T119)
var sim = WarlordsSimulation.new()
var fog = preload("res://fog.gd").new(sim)
var terrain = preload("res://terrain.gd").new(sim)
var actors = Node3D.new()
var remainder_us := 0
var match_ui = preload("res://match_ui.gd").new()
var build_warning = Label.new()
var economy = preload("res://economy.gd").new()
var markers = preload("res://markers.gd").new()
var groups = preload("res://groups.gd").new()
var menu = preload("res://game_menu.gd").new()
var pointer = null # Last mouse position in the window, for edge scrolling
var camera: Camera3D
var sun: DirectionalLight3D
var home: Vector3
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
	sun = get_node("Sun")
	camera.size = ZOOM_START
	# Stand back so the wide view never dips below the ground.
	camera.position += Vector3(-1,0,-1) + camera.basis.z * 80
	home = camera.position
	add_child(terrain)
	add_child(actors)
	add_child(fog)
	markers.battlefield = self
	add_child(markers)
	economy.name = "Economy"
	var minimap = preload("res://minimap.gd").new()
	minimap.battlefield = self
	economy.add_child(minimap)
	groups.battlefield = self
	economy.add_child(groups)
	add_child(economy)
	match_ui.name = "Match"
	add_child(match_ui)
	economy.attach_clock(match_ui)
	menu.battlefield = self
	add_child(menu)
	var banner = CanvasLayer.new()
	banner.layer = 10
	build_warning.visible = false
	build_warning.position = Vector2(12, 96) # Under the top bar
	build_warning.add_theme_color_override("font_color", Color(1, 0.35, 0.3))
	build_warning.add_theme_font_size_override("font_size", 18)
	banner.add_child(build_warning)
	add_child(banner)
	var BuildCheck = preload("res://build_check.gd")
	var stale = BuildCheck.stale(BuildCheck.repo_root())
	if stale:
		show_build_warning(stale)
	reset()

# New scripts on an old native build misread the simulation (2026-12-18).
func show_build_warning(paths: Array):
	build_warning.text = "Out-of-date build (%d changed files). Close Godot, run bridge/build.sh and start again.\n%s" % [
		paths.size(), ", ".join(paths.slice(0, 3)) + (" ..." if paths.size() > 3 else "")]
	build_warning.visible = true
	push_warning(build_warning.text)

func reset():
	var error = sim.reset(FileAccess.get_file_as_string("res://bin/scene.json"))
	if error != "":
		push_error(error)
		get_tree().quit(1)
		return
	terrain.build()
	camera.position = home
	camera.size = ZOOM_START
	remainder_us = 0
	selected.clear()
	dragging = false
	box.hide()
	for actor in actors.get_children():
		actor.free()
	for missile in markers.missiles.get_children():
		missile.free()

	groups.clear()
	fog.refresh()
	economy.visible = true
	economy.restart()
	match_ui.update_match(sim.outcome(), sim.countdown())
	show_daylight()

# Restart is in the Esc menu (T119); Enter still plays again after a match.
func _unhandled_key_input(event):
	if match_ui.result.visible and event.pressed and event.keycode in [KEY_ENTER, KEY_KP_ENTER]:
		reset()

func _input(event):
	if event is InputEventMouse:
		pointer = event.position

func _notification(what):
	if what in [NOTIFICATION_WM_MOUSE_EXIT, NOTIFICATION_APPLICATION_FOCUS_OUT]:
		pointer = null

# Arrow keys, or the mouse at the screen edge (T119). WASD is kept for hotkeys.
func scroll_direction() -> Vector2:
	var direction = Input.get_vector("ui_left", "ui_right", "ui_up", "ui_down")
	if pointer != null:
		var size = get_viewport().get_visible_rect().size
		direction.x += int(pointer.x >= size.x - EDGE) - int(pointer.x < EDGE)
		direction.y += int(pointer.y >= size.y - EDGE) - int(pointer.y < EDGE)
	return direction

func _process(delta):
	if menu.visible:
		return
	markers.converters.visible = Settings.radius_always or Input.is_key_pressed(KEY_ALT)
	if match_ui.result.visible:
		return
	var direction = scroll_direction()
	var right = camera.basis.x
	var motion = right * direction.x + right.cross(Vector3.UP) * direction.y
	var offset = camera.position - home + motion.limit_length() * delta * camera.size
	camera.position = home + offset.clamp(MAP_MIN, MAP_MAX)
	if not economy.placing.is_empty():
		economy.preview(get_viewport().get_mouse_position())
	advance(roundi(delta * 1000000))

# Middle drag: the ground under the cursor follows it (T119).
func drag_camera(from: Vector2, to: Vector2):
	var ground = Plane(Vector3.UP)
	var before = ground.intersects_ray(camera.project_ray_origin(from), camera.project_ray_normal(from))
	var after = ground.intersects_ray(camera.project_ray_origin(to), camera.project_ray_normal(to))
	if before == null or after == null:
		return
	var offset = camera.position - home + before - after
	camera.position = home + offset.clamp(MAP_MIN, MAP_MAX)
	position_bars()

func look_at_ground(target: Vector3):
	var seen = economy.ground(get_viewport().get_visible_rect().size / 2)
	var offset = camera.position - home + Vector3(target.x-seen.x,0,target.z-seen.z)
	camera.position = home + offset.clamp(MAP_MIN, MAP_MAX)
	position_bars()

func advance(elapsed_us: int):
	if match_ui.result.visible:
		return
	remainder_us += elapsed_us
	if remainder_us < TICK_US:
		position_bars()
		return
	while remainder_us >= TICK_US:
		remainder_us -= TICK_US
		sim.step()
		markers.shoot(sim.shots())
		if sim.outcome() != "playing":
			break
	var alive = {}
	for row in sim.view():
		alive[str(row[0])] = true
		var actor = actors.get_node_or_null(str(row[0]))
		# A converted building is drawn again in its new owner's colours.
		if actor and actor.get_meta("team") != row[4]:
			selected.erase(actor)
			if economy.focus == row[0]:
				economy.focus = 0
			actor.free()
			actor = null
		if not actor:
			var enemy = row[4] > 1
			actor = Models.create(row[1], enemy, row[7], row[4] == 0)
			actor.set_meta("team", row[4])
			if row[6] > 0:
				actor.set_meta("role", row[7])
				if enemy or row[1] == "unit":
					actor.set_meta("enemy", enemy)
				var bar = Models.health_bar(enemy, row[6])
				bar.value = row[5]
				actor.add_child(bar)
			if row[4] == 1 and row[1] == "unit":
				var ring = TorusMesh.new()
				ring.inner_radius = 0.65
				ring.outer_radius = 0.74
				var highlight = Models.part(actor, ring, Vector3.UP * 0.09, "28ffb3")
				highlight.name = "Selected"
				highlight.visible = false
			actor.name = str(row[0])
			actors.add_child(actor)
		actor.position = Vector3(row[2], actor.get_meta("altitude",0) + terrain.height(row[2],row[3]), row[3])
		actor.set_meta("remembered", not row[8])

		if row[6] > 0:
			var health = actor.get_node("Health")
			health.max_value = row[6]
			if health.value > row[5]:
				Models.show_damage(actor, health.value - row[5])
			health.value = row[5]
			# Terrified units flee with a violet health bar.
			health.modulate = Color("d79bff") if row[1] == "unit" and sim.terrified(row[0]) else Color.WHITE
	for actor in actors.get_children():
		if not alive.has(str(actor.name)):
			selected.erase(actor)
			actor.free()
	draw_ruins()

	fog.refresh()
	economy.refresh()
	position_bars() # After the mines' health is read
	match_ui.update_match(sim.outcome(), sim.countdown())
	show_daylight()
	if match_ui.result.visible:
		dragging = false
		box.hide()
		economy.cancel()
		economy.visible = false

# Night dims the sun and turns the ambient light blue.
func show_daylight():
	var night = sim.night()
	match_ui.update_daylight(night, sim.daylight_change())
	sun.light_energy = 0.22 if night else 0.65
	sun.light_color = Color("8fa6ff") if night else Color.WHITE
	camera.environment.ambient_light_color = Color("6f82c8") if night else Color("d8e3ff")
	camera.environment.ambient_light_energy = 0.34 if night else 0.52

# Destroyed temples stay as broken stones with the time left until they return.
func draw_ruins():
	var ruins = get_node_or_null("Ruins")
	if not ruins:
		ruins = Node3D.new()
		ruins.name = "Ruins"
		add_child(ruins)
	for child in ruins.get_children():
		child.free()
	for row in sim.ruins():
		var ruin = Node3D.new()
		ruin.name = "Ruin"
		ruin.position = Vector3(row[1],terrain.height(row[1],row[2]),row[2])
		Models.ring(ruin,1.9,1.75,0.3,Vector3.ZERO,"6f685e",12)
		for i in 3:
			Models.ring(ruin,0.17,0.15,0.5+0.3*i,Vector3(0,0.3,1.25).rotated(Vector3.UP,i*2.1),"a89f8c",8)
		var label = Label3D.new()
		label.text = "%s ruin  ·  %d s" % [row[0].capitalize(),row[3]]
		label.position.y = 2.2
		label.billboard = BaseMaterial3D.BILLBOARD_ENABLED
		label.fixed_size = true
		label.pixel_size = 0.0018
		label.font_size = 22
		label.modulate = Color("cfc6b2")
		ruin.add_child(label)
		ruins.add_child(ruin)

func position_bars():
	for label in get_tree().get_nodes_in_group("labels"):
		label.pixel_size = 0.0018 * clampf(ZOOM_START / camera.size,0.6,1)
	var scale_px = get_viewport().get_visible_rect().size.y / camera.size
	for actor in actors.get_children():
		var bar = actor.get_node_or_null("Health")
		if bar:
			# Only what is hurt shows a bar; the selection panel always gives the health.
			bar.visible = bar.value < bar.max_value
			var small = actors.get_child_count() > 25 and not actor.has_meta("kind")
			var width = clampf(scale_px * (1.2 if small else 2.0),12,40 if small else 76)
			bar.size = Vector2(width,clampf(width/7,4,11))
			var badge = actor.get_node_or_null("Badge")
			var height = badge.position.y * actor.scale.y + 0.65 if badge else actor.get_meta("tall",2.1)
			var top = camera.unproject_position(actor.position + Vector3.UP * height)
			bar.position = (top - Vector2(bar.size.x / 2, bar.size.y)).round()
	for mine in economy.deposits:
		var bar = mine.get_node("Health")
		bar.visible = mine.visible and bar.value > 0 and bar.value < bar.max_value
		var width = clampf(scale_px * 2.0,12,76)
		bar.size = Vector2(width,clampf(width/7,4,11))
		var top = camera.unproject_position(mine.position + Vector3.UP * 1.6)
		bar.position = (top - Vector2(bar.size.x / 2, bar.size.y)).round()

func order_move(point: Vector2, queued := false):
	if selected.is_empty():
		if economy.focused_tower():
			var target = pick_unit(point, true)
			if target and sim.attack(economy.focus,int(str(target.name))):
				economy.status.text = "Tower attacks this enemy"
			return
		if economy.focus and economy.site_at(point) == economy.focus:
			economy.remove_flag()
		elif economy.ground(point) != null:
			march(economy.ground(point))
		return
	var enemy = pick_unit(point, true)
	if enemy:
		var attack = sim.queue_attack if queued else sim.attack_group
		if not attack.call(selected_ids(), int(str(enemy.name))) and enemy.has_meta("altitude"):
			economy.status.text = "Cannot reach fliers"
		return
	if economy.resume_site(point,queued) or economy.repair_site(point,queued) or economy.shelter(point,queued) or economy.use_mine(point,queued):
		return
	var target = economy.ground(point)
	if target != null:
		march(target,queued)

func selected_ids() -> Array:
	return selected.map(func(actor): return int(str(actor.name)))

func march(target: Vector3, queued := false):
	if selected.is_empty():
		economy.plant_flag(target)
	var ids = selected_ids()
	if not ids.is_empty():
		var order = sim.queue_move if queued else sim.move_group
		order.call(ids, roundi(target.x * 100), roundi(target.z * 100), economy.column)
	markers.refresh()

func _unhandled_input(event):
	if menu.visible:
		return
	# Esc closes a dialog or cancels placement or targeting first, then opens the menu (T119).
	if event is InputEventKey and event.pressed and not event.echo and event.keycode == KEY_ESCAPE \
			and not economy.busy():
		get_viewport().set_input_as_handled()
		menu.open()
		return
	if match_ui.result.visible:
		return
	if event is InputEventMouseMotion and event.button_mask & MOUSE_BUTTON_MASK_MIDDLE:
		drag_camera(event.position - event.relative, event.position)
		return
	if groups.handle(event) or economy.handle(event):
		return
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
		order_move(event.position,event.shift_pressed)
		markers.refresh()
	elif event.pressed and event.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN]:
		var scale_factor = 0.9 if event.button_index == MOUSE_BUTTON_WHEEL_UP else 1.0 / 0.9
		camera.size = clampf(camera.size * scale_factor, ZOOM_NEAR, ZOOM_FAR)
		position_bars()

func pick_unit(point: Vector2, enemy: bool):
	var best = INF
	var picked = null
	for actor in actors.get_children():
		if not actor.has_meta("enemy") or actor.get_meta("enemy") != enemy:
			continue
		var feet = camera.unproject_position(actor.position)
		var head = camera.unproject_position(actor.position + Vector3.UP * (Models.bounds(actor.get_meta("kind")).y if actor.has_meta("kind") else 1.9))
		var radius = camera.unproject_position(actor.position + camera.basis.x * (Models.bounds(actor.get_meta("kind")).x if actor.has_meta("kind") else 0.65)).distance_to(feet)
		var distance = point.distance_to(Geometry2D.get_closest_point_to_segment(point, feet, head))
		if distance <= radius and distance < best:
			picked = actor
			best = distance
	return picked

func select_units(point: Vector2):
	var found: Array[Node3D] = []
	var area = Rect2(drag_start, point - drag_start).abs()
	if area.size.length() > 5:
		for actor in actors.get_children():
			if actor.has_node("Selected") and area.has_point(camera.unproject_position(actor.position + Vector3.UP)):
				found.append(actor)
	else:
		var actor = pick_unit(point, false)
		if actor:
			found.append(actor)
	select(found)
	if area.size.length() <= 5 and selected.is_empty():
		economy.select_site(point)

func select(units: Array):
	economy.cancel()
	for actor in selected:
		actor.get_node("Selected").visible = false
	selected.assign(units)
	for actor in selected:
		actor.get_node("Selected").visible = true
	economy.focus = 0
	economy.close_dialog()
	var names: Array[String] = []
	for actor in selected:
		names.append(actor.get_meta("role"))
	var label = names[0] if names.size() == 1 else "%d selected" % names.size()
	economy.status.text = label + ("  ·  Ctrl+C converts mines  ·  B builds" if economy.hero() else "  ·  Mine or build: B, W" if economy.builder() else "  ·  A attack, G guard, P patrol")
	economy.update_sites()
