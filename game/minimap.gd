extends Control

const HALF_MAP = 108.0
const CENTER = Vector2(54,0) # Map centre, in world x and z
const OWNERS = [Color("dbbd68"),Color("75caff"),Color("ff7f72")] # Neutral, blue, red
var battlefield: Node3D

const Fog = preload("res://fog.gd")
const GROUND_SHADER = """
shader_type canvas_item;
uniform sampler2D vision : filter_linear, repeat_disable;
uniform vec4 grass : source_color;
""" + Fog.VEIL + """
void fragment() {
	COLOR = vec4(mix(grass.rgb, vec3(0.02, 0.04, 0.07), veil(vision, UV)), 1.0);
}
"""

func _ready():
	name = "Minimap"
	mouse_filter = Control.MOUSE_FILTER_STOP
	set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
	offset_left = -158
	offset_right = -14
	offset_top = 62
	offset_bottom = 206
	tooltip_text = "Click to move the camera\nRight-click to move the selection"
	var ground = ColorRect.new()
	ground.name = "Ground"
	ground.show_behind_parent = true
	ground.mouse_filter = Control.MOUSE_FILTER_IGNORE
	# The shader needs its code before the material uses it, or it never draws.
	var shader = Shader.new()
	shader.code = GROUND_SHADER
	ground.material = ShaderMaterial.new()
	ground.material.shader = shader
	ground.material.set_shader_parameter("vision",battlefield.fog.texture)
	ground.material.set_shader_parameter("grass",Color("4c7358"))
	add_child(ground)
	ground.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)

func _process(_delta):
	queue_redraw()

func map_point(world: Vector3) -> Vector2:
	return ((Vector2(world.x,world.z)-CENTER)/(2*HALF_MAP)+Vector2.ONE/2)*size

func world_point(point: Vector2) -> Vector3:
	var flat = (point/size-Vector2.ONE/2)*(2*HALF_MAP)+CENTER
	return Vector3(flat.x,0,flat.y)

func ground_at(screen: Vector2):
	var camera = battlefield.camera
	return Plane(Vector3.UP,0).intersects_ray(camera.project_ray_origin(screen),camera.project_ray_normal(screen))

# What the player knows, as points to draw. Deposits hide until explored.
func markers() -> Array:
	var marks = []
	for node in battlefield.economy.deposits:
		if node.visible:
			marks.append({"kind":"deposit","at":map_point(node.position),"radius":2.0,"ink":OWNERS[node.get_meta("team",0)]})
	for actor in battlefield.actors.get_children():
		var team = actor.get_meta("team",0)
		if team > 0:
			var ink = Color("75caff") if team==1 else Color("ff7f72")
			if actor.get_meta("remembered"):
				ink = ink.darkened(0.35)
			marks.append({"kind":"actor","at":map_point(actor.position),"radius":3.0 if actor.has_meta("kind") else 1.5,"ink":ink})
	return marks

func _draw():
	draw_rect(Rect2(Vector2.ZERO,size),Color("ba9c64"),false,2)
	for mark in markers():
		draw_circle(mark.at,mark.radius,mark.ink)
	var corners = PackedVector2Array()
	var viewport_size = get_viewport_rect().size
	for corner in [Vector2.ZERO,Vector2(viewport_size.x,0),viewport_size,Vector2(0,viewport_size.y)]:
		var ground = ground_at(corner)
		if ground != null:
			corners.append(map_point(ground).clamp(Vector2.ONE,size-Vector2.ONE))
	if corners.size()==4:
		corners.append(corners[0])
		draw_polyline(corners,Color("f6ead4"),1.5,true)

func _gui_input(event):
	if event is InputEventMouseButton and event.button_index==MOUSE_BUTTON_RIGHT:
		accept_event()
		if event.pressed:
			battlefield.march(world_point(event.position),event.shift_pressed)
	if event is InputEventMouseButton and event.button_index==MOUSE_BUTTON_LEFT:
		accept_event()
		if event.pressed:
			battlefield.look_at_ground(world_point(event.position))
			queue_redraw()
