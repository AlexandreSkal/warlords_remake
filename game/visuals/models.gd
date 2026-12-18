extends RefCounted

static func part(parent, mesh, pos, color):
	var node = MeshInstance3D.new()
	node.mesh = mesh
	node.position = pos
	var material = StandardMaterial3D.new()
	material.albedo_color = Color(color)
	node.material_override = material
	parent.add_child(node)
	return node

static func ring(parent, base, top, height, pos, color, sides = 12):
	var mesh = CylinderMesh.new()
	mesh.radial_segments = sides
	mesh.bottom_radius = base
	mesh.top_radius = top
	mesh.height = height
	return part(parent, mesh, pos + Vector3.UP * height / 2, color)

static func block(parent, size, pos, color):
	var mesh = BoxMesh.new()
	mesh.size = size
	return part(parent, mesh, pos, color)

# A round shrine of six columns under a dome, with a glowing heart in the
# colour of its creatures and a banner in its owner's colour. A placeholder.
static func temple(root, kind, banner):
	var glow = {"celestial temple":"fff0a0","dragon temple":"45996b",
		"elemental temple":"4fb3e8","infernal temple":"d2402a"}[kind]
	ring(root,1.9,1.75,0.3,Vector3.ZERO,"8f8678",12)
	ring(root,1.55,1.55,0.18,Vector3.UP*0.3,"c9bfa9",12)
	for i in 6:
		ring(root,0.17,0.15,1.7,Vector3(0,0.48,1.25).rotated(Vector3.UP,i*TAU/6),"ece2c9",8)
	ring(root,1.6,1.5,0.22,Vector3.UP*2.18,"c9bfa9",12)
	ring(root,1.45,0.1,1.0,Vector3.UP*2.4,glow,12)
	var heart = part(root,SphereMesh.new(),Vector3.UP*1.2,glow)
	heart.scale = Vector3.ONE*0.7
	heart.material_override.emission_enabled = true
	heart.material_override.emission = Color(glow)
	ring(root,0.04,0.04,1.1,Vector3(0,3.3,0),"694029")
	block(root,Vector3(0.66,0.36,0.05),Vector3(0.33,4.2,0),banner)

# Height and half width of a building's clickable shape.
static func bounds(kind) -> Vector2:
	if kind == "wall":
		return Vector2(0.56,1.2)
	if kind == "gate":
		return Vector2(2.0,1.6)
	if kind == "tower":
		return Vector2(0.95,3.3)
	return Vector2(1.2 if kind in ["archery range","library"] else 1.6,2.1)

static func create(kind, enemy := false, role := "Knight", neutral := false):
	var root = Node3D.new()
	if kind == "unit" and role in ["Eagle","Pegasus","Dragon"]:
		root.set_meta("altitude",2.8)
		var color = {"Eagle":"98623e","Pegasus":"f3eddb","Dragon":"45996b"}[role]
		var body = Node3D.new()
		root.add_child(body)
		body.scale *= {"Eagle":0.78,"Pegasus":1.0,"Dragon":1.3}[role]
		block(body,Vector3(0.52,0.5,1.2),Vector3.UP*0.8,color)
		block(body,Vector3(0.4,0.48,0.48),Vector3(0,1.1,0.55),"fff3cb" if role == "Eagle" else color)
		block(body,Vector3(0.25,0.2,0.32),Vector3(0,1,0.88),"efb445" if role == "Eagle" else color)
		for side in [-1,1]:
			block(body,Vector3(1,0.14,0.7),Vector3(side*0.65,1.12,0),color).rotation.z = side*0.45
			for i in 4:
				block(body,Vector3(0.75-i*0.09,0.1,0.16),Vector3(side*(1.38-i*0.06),1.29,i*0.17-0.32),color).rotation.z = -side*0.25
			if role == "Pegasus":
				for z in [-0.4,0.4]:
					block(body,Vector3(0.13,0.52,0.15),Vector3(side*0.18,0.38,z),color)
			if role == "Dragon":
				ring(body,0.1,0,0.42,Vector3(side*0.14,1.3,0.5),"ffe5ae")
		block(body,Vector3(0.28,0.23,1.25 if role == "Dragon" else 0.5),Vector3(0,0.78,-0.78),color)
		ring(body,0.3,0.3,0.16,Vector3.UP*0.95,"af374b" if enemy else "255b9b")
	elif kind == "unit" and role in load("res://visuals/common.gd").ROLES:
		load("res://visuals/common.gd").creature(root,enemy,role)
	elif kind == "unit" and role in ["Catapult","Sirian"]:
		load("res://visuals/humans.gd").giant(root,enemy,role)
	elif kind == "unit":
		ring(root, 0.54, 0.54, 0.09, Vector3.ZERO, "edba60")
		for x in [-0.16, 0.16]:
			block(root, Vector3(0.22,0.45,0.32), Vector3(x,0.3,0), "473442")
		ring(root, 0.42, 0.3, 0.67, Vector3.UP * 0.45, "b42739" if enemy else "156499", 8)
		ring(root, 0.34, 0.37, 0.1, Vector3.UP, "ffc469")
		ring(root, 0.25, 0.26, 0.38, Vector3.UP * 1.1, "efae74")
		ring(root, 0.36, 0.19, 0.35, Vector3.UP * 1.38, "76203a" if enemy else "28456c", 8)
		if role == "Peasant":
			ring(root,0.52,0.46,0.08,Vector3.UP*1.5,"b97932")
			ring(root,0.37,0.12,0.34,Vector3.UP*1.58,"edb952")
			block(root,Vector3(0.42,0.45,0.34),Vector3(0,0.85,-0.37),"855033")
			return root
		if role in ["Pikeman","Squire"]:
			load("res://visuals/humans.gd").equip(root,enemy,role)
			return root
		if role == "Hero":
			ring(root,0.4,0.43,0.2,Vector3.UP*1.58,"ffce52",8)
			block(root,Vector3(0.62,0.95,0.08),Vector3(0,0.75,-0.36),"8c1d2f" if enemy else "c9a03a")
			block(root,Vector3(0.06,2.5,0.06),Vector3(-0.5,1.35,-0.1),"694029")
			block(root,Vector3(0.05,0.55,0.75),Vector3(-0.5,2.35,0.3),"d8404f" if enemy else "2f8cff")
		elif role == "Knight Lord":
			ring(root,0.4,0.43,0.2,Vector3.UP*1.58,"ffce52",8)
		elif role == "Mercenary":
			ring(root,0.42,0.26,0.24,Vector3.UP*1.46,"919ba9",8)
		if role in ["Black Mage","Red Mage","White Mage"]:
			var crest = ring(root,0.37,0,0.78,Vector3.UP*1.36,{"Black Mage":"873bbe","Red Mage":"ef422d","White Mage":"fffae0"}[role],7)
			crest.name = "Crest"
		ring(root, 0.1, 0.05, 0.2, Vector3.UP * 1.73, "ffc469")
		block(root, Vector3(0.58,0.67,0.12), Vector3(0.32,0.85,0.3), "ffc469")
		block(root, Vector3(0.47,0.55,0.13), Vector3(0.32,0.85,0.31), "b72436" if enemy else "126088")
		load("res://visuals/humans.gd").equip(root,enemy,role)
	elif kind != "building":
		root.set_meta("kind",kind)
		if kind in ["palace","barracks"]:
			ring(root,1.95,1.8,0.24,Vector3.ZERO,"776455")
		if kind == "palace":
			var roof_color = "af374b" if enemy else "255b9b"
			block(root,Vector3(2.5,1.9,2.1),Vector3.UP*1.1,"e7cc98")
			block(root,Vector3(0.85,1.4,0.16),Vector3(0,0.84,1.08),"624233")
			ring(root,1.38,0.16,1.2,Vector3.UP*2.04,roof_color,8)
			for x in [-1.1,1.1]:
				for z in [-0.95,0.95]:
					var corner = Vector3(x,0.12,z)
					ring(root,0.48,0.43,2.25,corner,"ffdfa8",8)
					ring(root,0.59,0.04,0.95,corner+Vector3.UP*2.25,roof_color,8)
					block(root,Vector3(0.13,0.46,0.09),corner+Vector3(0,1.7,0.42),"543940")
			ring(root,0.05,0.05,0.77,Vector3.UP*3.1,"694029")
			block(root,Vector3(0.72,0.34,0.06),Vector3(0.36,3.67,0),"ffbe42")
		elif kind == "barracks":
			block(root, Vector3(2.65,1.55,2.0),Vector3(0,1,0),"eec283")
			for side in [-1,1]:
				var roof = block(root,Vector3(3.05,0.18,1.63),Vector3(0,2.14,side*0.64),"a42a3f" if enemy else "23629c")
				roof.rotation.x = side*0.55
				block(root,Vector3(0.2,1.68,0.2),Vector3(side*1.18,1,1),"654537")
			block(root,Vector3(0.85,1.3,0.14),Vector3(0,0.87,1.01),"563740")
		elif kind == "wall":
			ring(root,0.62,0.58,1.05,Vector3.ZERO,"aa9681",8)
			ring(root,0.62,0.62,0.14,Vector3.UP*0.98,"e0c292",8)
			for x in [-0.32,0.32]:
				block(root,Vector3(0.33,0.25,0.65),Vector3(x,1.21,0),"ccb99b")
		elif kind == "gate":
			# Four cells across x (T118): posts at the ends and the middle and
			# a lintel; the door between them hides while the gate is open,
			# and an iron bar shows when locked (T114).
			for x in [-3.6,0.0,3.6]:
				ring(root,0.42,0.38,1.6,Vector3(x,0,0),"aa9681",8)
			block(root,Vector3(7.8,0.26,0.55),Vector3(0,1.6,0),"e0c292")
			block(root,Vector3(0.6,0.2,0.12),Vector3(0,1.6,0.33),"af374b" if enemy else "255b9b")
			var door = block(root,Vector3(6.6,1.2,0.16),Vector3(0,0.62,0),"7a4a2c")
			door.name = "Door"
			var bar = block(root,Vector3(7.0,0.12,0.12),Vector3(0,0.7,0.16),"3b3a40")
			bar.name = "Bar"
			bar.visible = false
		elif kind == "eyrie":
			ring(root,1.4,0.82,2.15,Vector3.ZERO,"ae9678",8)
			ring(root,0.88,1.55,0.5,Vector3.UP*2.15,"714a36",10)
			for i in 10:
				var pos = Vector3(0,2.68,1.3).rotated(Vector3.UP,i*TAU/10)
				block(root,Vector3(1,0.24,0.3),pos,"d8ab59").rotation.y = i*TAU/10
			for x in [-0.5,0,0.5]:
				ring(root,0.25,0.12,0.48,Vector3(x,2.65,0),"ffe6bd")
			block(root,Vector3(0.6,1.05,0.12),Vector3(0,1.42,1.06),"af374b" if enemy else "255b9b")
		elif kind == "tower":
			ring(root,1.0,0.92,0.22,Vector3.ZERO,"776455")
			ring(root,0.8,0.66,2.3,Vector3.UP*0.2,"e2c795",8)
			ring(root,0.7,0.95,0.3,Vector3.UP*2.4,"b99a6c",8)
			for i in 8:
				var merlon = block(root,Vector3(0.36,0.34,0.2),Vector3(0,2.86,0.82).rotated(Vector3.UP,i*TAU/8),"ffe2ae")
				merlon.rotation.y = i*TAU/8
			block(root,Vector3(0.46,0.85,0.14),Vector3(0,0.62,0.76),"563740")
			for i in 4:
				var slit = block(root,Vector3(0.12,0.42,0.1),Vector3(0,1.75,0.69).rotated(Vector3.UP,i*TAU/4),"493443")
				slit.rotation.y = i*TAU/4
			ring(root,0.05,0.05,1.5,Vector3.UP*2.6,"694029")
			block(root,Vector3(0.72,0.4,0.06),Vector3(0.36,3.85,0),"af374b" if enemy else "255b9b")
		elif kind.ends_with(" temple"):
			temple(root,kind,"cfc6b2" if neutral else "af374b" if enemy else "255b9b")
		else:
			load("res://visuals/humans.gd").raise(root,enemy,kind)
		var badge = Label3D.new()
		badge.visible = kind not in ["wall","gate"]
		badge.name = "Badge"
		badge.add_to_group("labels")
		badge.text = kind.capitalize()
		badge.position.y = {"eyrie":3.8,"wall":1.4,"gate":1.9,"palace":4.2,"tower":4.2,"cathedral":4.6,"library":3.6}.get(kind,4.6 if kind.ends_with(" temple") else 3.25)
		badge.billboard = BaseMaterial3D.BILLBOARD_ENABLED
		badge.fixed_size = true
		badge.pixel_size = 0.0018
		badge.font_size = 24
		root.add_child(badge)
	else:
		ring(root, 2, 1.85, 0.28, Vector3.ZERO, "79685d")
		ring(root, 1.5, 1.38, 2.1, Vector3.UP * 0.28, "efcb93")
		ring(root, 1.54, 1.54, 0.2, Vector3.UP * 2.18, "894b38")
		for i in 12:
			var angle = i * TAU / 12
			var window = block(root, Vector3(0.24,0.54,0.16), Vector3(sin(angle)*1.38,1.72,cos(angle)*1.38), "493443")
			window.rotation.y = angle
		block(root, Vector3(0.86,1.24,0.22), Vector3(0,0.88,1.44), "633838")
		ring(root, 1.86, 0.07, 1.75, Vector3.UP * 2.38, "195484")
		ring(root, 0.055, 0.055, 1, Vector3.UP * 4, "724532")
		block(root, Vector3(0.86,0.42,0.06), Vector3(0.43,4.78,0), "ffac36")
	return root

# Higher levels are taller and richer.
static func mine(parent, color, level):
	ring(parent,0.86,0.75,0.14,Vector3.ZERO,"594736",8)
	for i in 3 + 2*level:
		var offset = Vector3(0.42,0.12,0).rotated(Vector3.UP,i*TAU/(3+2*level))
		var gem = ring(parent,0.27,0.12,0.3 + 0.16*level + 0.13*(i%3),offset,color,5)
		gem.rotation.z = 0.12 * (i%5-2)
	for side in [-0.5,0.5]:
		var post = block(parent,Vector3(0.12,0.75+0.35*level,0.12),Vector3(side,0.4+0.17*level,-0.45),"694029")
		post.rotation.z = side * 0.3
	block(parent,Vector3(1.15,0.13,0.2),Vector3(0,0.75+0.35*level,-0.45),"8a5a34")

# The owner's banner over a mine. Neutral mines have none.
static func claim(node, team):
	var banner = node.get_node_or_null("Banner")
	if not banner:
		banner = Node3D.new()
		banner.name = "Banner"
		banner.position = Vector3(0.7,0,-0.5)
		node.add_child(banner)
		block(banner,Vector3(0.07,2.3,0.07),Vector3.UP*1.15,"694029")
		block(banner,Vector3(0.7,0.45,0.05),Vector3(0.35,2.0,0),"2f8cff").name = "Cloth"
	banner.visible = team > 0
	banner.get_node("Cloth").material_override.albedo_color = Color("d8404f" if team == 2 else "2f8cff")

static func landscape(parent):
	var camera = Camera3D.new()
	camera.projection = Camera3D.PROJECTION_ORTHOGONAL
	camera.size = 11
	parent.add_child(camera)
	camera.position = Vector3(10,14,18)
	camera.look_at(Vector3.UP * 0.8)
	var sun = DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-52,-35,0)
	sun.light_energy = 0.65
	sun.shadow_enabled = true
	sun.directional_shadow_max_distance = 220
	sun.name = "Sun"
	parent.add_child(sun)
	var sky = Environment.new()
	sky.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	sky.ambient_light_color = Color("d8e3ff")
	sky.ambient_light_energy = 0.52
	camera.environment = sky
	block(parent, Vector3(520,0.2,520), Vector3(54,-0.1,0), "739657")
	var rng = RandomNumberGenerator.new()
	rng.seed = 31
	for i in 4000:
		var point = Vector3(rng.randf_range(-54,162),0,rng.randf_range(-108,108))
		ring(parent, rng.randf_range(0.1,0.6), 0.08, 0.018, point, ["83a554","699354","8ca956"][i%3], 6)
	var fixture = JSON.parse_string(FileAccess.get_file_as_string("res://bin/scene.json"))
	for coords in fixture.get("trees100", []):
		var tree = Node3D.new()
		parent.add_child(tree)
		tree.add_to_group("trees")
		tree.position = Vector3(coords[0],0,coords[1]) / 100
		ring(tree, 0.16, 0.16, 0.9, Vector3.ZERO, "624339")
		ring(tree, 0.92, 0, 2.35, Vector3.UP * 0.56, "28594b", 7)
		ring(tree, 0.69, 0, 1.96, Vector3.UP * 1.42, "397553", 7)

static func health_bar(enemy: bool, maximum: int):
	var bar = ProgressBar.new()
	bar.name = "Health"
	bar.mouse_filter = Control.MOUSE_FILTER_IGNORE
	bar.show_percentage = false
	bar.size = Vector2(76, 11)
	bar.max_value = maximum
	bar.value = maximum
	var frame = StyleBoxFlat.new()
	frame.bg_color = Color("192332")
	frame.set_corner_radius_all(3)
	bar.add_theme_stylebox_override("background", frame)
	var fill = StyleBoxFlat.new()
	fill.bg_color = Color("ff5361" if enemy else "53edaa")
	fill.set_corner_radius_all(3)
	fill.set_border_width_all(2)
	fill.border_color = frame.bg_color
	bar.add_theme_stylebox_override("fill", fill)
	return bar

static func tint_health(bar, color):
	bar.get_theme_stylebox("fill").bg_color = Color(color)

static func show_damage(actor, amount):
	var previous = actor.get_node_or_null("Damage")
	if previous:
		previous.free()
	var label = Label3D.new()
	label.name = "Damage"
	label.text = "-%d" % amount
	label.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	label.no_depth_test = true
	label.fixed_size = true
	label.pixel_size = 0.0025
	label.font_size = 26
	label.outline_size = 7
	label.modulate = Color("ffda86")
	label.position = Vector3.UP * 2.65
	actor.add_child(label)
	var tween = label.create_tween()
	tween.tween_property(label, "position:y", 3.45, 0.65)
	tween.parallel().tween_property(label, "modulate:a", 0.0, 0.32).set_delay(0.33)
	tween.tween_callback(label.queue_free)
