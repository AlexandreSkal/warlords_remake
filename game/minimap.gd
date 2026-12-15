extends Control

const HALF_MAP = 36.0
var battlefield: Node3D

func _ready():
	name = "Minimap"
	mouse_filter = Control.MOUSE_FILTER_STOP
	set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
	offset_left = -158
	offset_right = -14
	offset_top = 62
	offset_bottom = 206
	tooltip_text = "Click to move the camera"

func _process(_delta):
	queue_redraw()

func map_point(world: Vector3) -> Vector2:
	return (Vector2(world.x,world.z)/(2*HALF_MAP)+Vector2.ONE/2)*size

func ground_at(screen: Vector2):
	var camera = battlefield.camera
	return Plane(Vector3.UP,0).intersects_ray(camera.project_ray_origin(screen),camera.project_ray_normal(screen))

func _draw():
	draw_rect(Rect2(Vector2.ZERO,size),Color("253b30"))
	draw_rect(Rect2(Vector2.ZERO,size),Color("ba9c64"),false,2)
	for row in battlefield.sim.deposits():
		if row[3]>0:
			draw_circle(map_point(Vector3(row[1],0,row[2])),2,Color("dbbd68"))
	for actor in battlefield.actors.get_children():
		var team = actor.get_meta("team",0)
		if team > 0:
			var ink = Color("75caff") if team==1 else Color("ff7f72")
			draw_circle(map_point(actor.position),3 if actor.has_meta("kind") else 1.5,ink)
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
	if event is InputEventMouseButton and event.button_index==MOUSE_BUTTON_LEFT:
		accept_event()
		if event.pressed:
			var target = (event.position/size-Vector2.ONE/2)*(2*HALF_MAP)
			var ground = ground_at(get_viewport_rect().size/2)
			if ground != null:
				var delta = Vector3(target.x-ground.x,0,target.y-ground.z)
				var home = battlefield.home
				var offset = battlefield.camera.position-home+delta
				battlefield.camera.position = home+offset.clamp(Vector3(-HALF_MAP,0,-HALF_MAP),Vector3(HALF_MAP,0,HALF_MAP))
				battlefield.position_bars()
				queue_redraw()
