extends Node3D

# Dots where the selected units are heading, and the selected building's flag.
const Models = preload("res://visuals/models.gd")
var battlefield
var trail := Node3D.new()
var flag := Node3D.new()
var reach: MeshInstance3D # How far the selected tower shoots
var converters := Node3D.new() # How far our Hero and each finished Palace convert (T102)
var missiles := Node3D.new()
const MISSILES = ["e9d8ae","8d9299","e9d8ae","ff6a2b","b06bff"] # By damage type

func _ready():
	add_child(trail)
	add_child(flag)
	flag.visible = false
	add_child(missiles)
	add_child(converters)
	var circle = TorusMesh.new()
	circle.inner_radius = 0.985
	circle.rings = 96
	circle.outer_radius = 1.0
	reach = Models.part(self,circle,Vector3.UP*0.08,"ffd27a")
	reach.visible = false
	over_fog(reach)
	over_fog(Models.ring(flag,0.3,0.3,0.04,Vector3.UP*0.04,"2b1c10",20))
	over_fog(Models.ring(flag,0.06,0.06,2.0,Vector3.ZERO,"f3dfb4",8),2)
	over_fog(Models.block(flag,Vector3(0.95,0.55,0.05),Vector3(0.5,1.7,0),"2f8cff"),3)

func dots() -> Array:
	return trail.get_children().filter(func(dot): return dot.visible)

func refresh():
	var points = []
	for actor in battlefield.selected:
		for point in battlefield.sim.waypoints(int(str(actor.name))):
			if point not in points:
				points.append(point)
	while trail.get_child_count() < points.size():
		trail.add_child(new_dot())
	for i in trail.get_child_count():
		var dot = trail.get_child(i)
		dot.visible = i < points.size()
		if dot.visible:
			dot.position = Vector3(points[i].x,0.1+battlefield.terrain.height(points[i].x,points[i].y),points[i].y)
	var tower = battlefield.economy.focused_tower()
	reach.visible = tower != null
	if tower:
		var radius = battlefield.sim.tower(battlefield.economy.focus).range
		reach.scale = Vector3(radius,1,radius)
		reach.position = tower.position + Vector3.UP*0.08
	draw_conversion_radii()
	var place = battlefield.sim.rally_point(battlefield.economy.focus)
	flag.visible = place != null
	if place != null:
		flag.position = Vector3(place.x,battlefield.terrain.height(place.x,place.y),place.y)

# Shown by default, for new players (owner, T102). Settings may show them only
# while Alt is held (T119); main.gd toggles converters.visible.
func draw_conversion_radii():
	var shown = []
	for actor in battlefield.actors.get_children():
		if actor.get_meta("team",0) != 1 or actor.get_meta("remembered",false):
			continue
		if actor.get_meta("role","") != "Hero" and actor.get_meta("kind","") != "palace":
			continue
		var radius = battlefield.sim.conversion_radius(int(str(actor.name)))
		if radius > 0:
			shown.append([actor.position,radius])
	while converters.get_child_count() < shown.size():
		var circle = TorusMesh.new()
		circle.inner_radius = 0.985
		circle.outer_radius = 1.0
		circle.rings = 128
		over_fog(Models.part(converters,circle,Vector3.ZERO,"8fd8ffb0"))
	for i in converters.get_child_count():
		var ring = converters.get_child(i)
		ring.visible = i < shown.size()
		if ring.visible:
			ring.position = shown[i][0] + Vector3.UP*0.06
			ring.scale = Vector3(shown[i][1],1,shown[i][1])

func rings() -> Array:
	return converters.get_children().filter(func(ring): return ring.visible)

# Missiles between actors on screen, so a hidden shooter stays hidden.
func shoot(shots: Array):
	for shot in shots:
		var from = battlefield.actors.get_node_or_null(str(shot[0]))
		var to = battlefield.actors.get_node_or_null(str(shot[1]))
		if not from or not to or missiles.get_child_count() > 200:
			continue
		var tall = from.get_meta("kind","") == "tower"
		var start = from.position + Vector3.UP * (2.8 if tall else 1.2)
		var finish = to.position + Vector3.UP
		if start.is_equal_approx(finish):
			continue
		var arrow = shot[2] < 3
		var size = Vector3(0.07,0.07,0.7) if arrow else Vector3(0.28,0.28,0.28)
		var missile = Models.block(missiles,size,start,MISSILES[shot[2]])
		missile.look_at_from_position(start,finish)
		over_fog(missile,4)
		var flight = missile.create_tween()
		flight.tween_property(missile,"position",finish,start.distance_to(finish)/35.0)
		flight.tween_callback(missile.queue_free)

func new_dot():
	var root = Node3D.new()
	for layer in [[0.34,"0b2b22"],[0.25,"4dffc0"]]:
		over_fog(Models.ring(root,layer[0],layer[0],0.03,Vector3.UP*0.03*root.get_child_count(),layer[1],20),root.get_child_count())
	return root

# Draw above the fog, which covers everything opaque.
static func over_fog(part, order := 1):
	part.material_override.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	part.material_override.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	part.material_override.render_priority = order
	part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
