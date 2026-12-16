extends Node3D

# Dots where the selected units are heading, and the selected building's flag.
const Models = preload("res://visuals/models.gd")
var battlefield
var trail := Node3D.new()
var flag := Node3D.new()

func _ready():
	add_child(trail)
	add_child(flag)
	flag.visible = false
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
			dot.position = Vector3(points[i].x,0.1,points[i].y)
	var place = battlefield.sim.rally_point(battlefield.economy.focus)
	flag.visible = place != null
	if place != null:
		flag.position = Vector3(place.x,0,place.y)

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
