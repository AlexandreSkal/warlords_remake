extends Node3D

# Dots on the ground where the selected units are heading, in visiting order.
const Models = preload("res://visuals/models.gd")
var battlefield

func dots() -> Array:
	return get_children().filter(func(dot): return dot.visible)

func refresh():
	var points = []
	for actor in battlefield.selected:
		for point in battlefield.sim.waypoints(int(str(actor.name))):
			if point not in points:
				points.append(point)
	while get_child_count() < points.size():
		add_child(dot())
	for i in get_child_count():
		get_child(i).visible = i < points.size()
		if i < points.size():
			get_child(i).position = Vector3(points[i].x,0.1,points[i].y)

func dot():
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
