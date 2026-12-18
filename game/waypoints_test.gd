extends SceneTree

const Scenes = preload("res://test_scenes.gd")

var scene

func click(point, button := MOUSE_BUTTON_LEFT, shift := false):
	for down in [true,false]:
		var event = InputEventMouseButton.new()
		event.position = point
		event.button_index = button
		event.shift_pressed = shift
		event.pressed = down
		root.push_input(event,true)

func screen(x, z, height := 0.0):
	return scene.camera.unproject_position(Vector3(x,height,z))

func order(x, z, shift := false):
	click(screen(x,z),MOUSE_BUTTON_RIGHT,shift)

func pick(id):
	click(scene.camera.unproject_position(scene.actors.get_node(str(id)).position + Vector3.UP))

# Where the dots are, rounded to tenths.
func dots():
	return scene.markers.dots().map(func(dot): return Vector2(snappedf(dot.position.x,0.1),snappedf(dot.position.z,0.1)))

func start():
	scene.reset()
	var data = Scenes.scene_with_palaces()
	assert(scene.sim.reset(data.replace("\"gold\": 300","\"gold\": 130").replace("\"stone\": 300","\"stone\": 100")) == "")
	scene.advance(50000)

func _initialize():
	root.content_scale_size = Vector2i(960,540)
	root.content_scale_mode = Window.CONTENT_SCALE_MODE_VIEWPORT
	scene = load("res://main.tscn").instantiate()
	root.add_child(scene)
	await process_frame
	scene.set_process(false)
	shift_queues_points()
	flags_lead_recruits()
	commands_chain()
	quit()

func shift_queues_points():
	start()
	pick(2)
	assert(dots() == [])
	order(2,1)
	assert(dots() == [Vector2(2,1)])
	order(5,-2,true)
	order(1,-1,true)
	assert(dots() == [Vector2(2,1),Vector2(5,-2),Vector2(1,-1)])
	scene.advance(1200000)
	assert(dots() == [Vector2(5,-2),Vector2(1,-1)])
	# Dots belong to the selection.
	pick(1)
	assert(dots() == [])
	pick(2)
	assert(dots().size() == 2)
	scene.advance(4000000)
	assert(dots() == [])
	assert(scene.actors.get_node("2").position.distance_to(Vector3(1,0,-1)) < 0.05)
	# An order without Shift starts over. The minimap queues too.
	order(3,0)
	order(5,0,true)
	order(2,0)
	assert(dots() == [Vector2(2,0)])
	var minimap = scene.economy.get_node("Minimap")
	click(on_minimap(minimap),MOUSE_BUTTON_RIGHT,true)
	assert(dots() == [Vector2(2,0),Vector2(108,0)])
	# With Shift, a neutral mine is just a place to visit for a Peasant.
	pick(1)
	order(-1,0)
	order(-5,0,true)
	assert(dots().size() == 2)
	scene.reset()
	assert(dots() == [])

func flags_lead_recruits():
	start()
	var flag = scene.markers.flag
	assert(not flag.visible)
	# Nothing selected: a right-click does nothing.
	order(3,0)
	click(screen(-6,-5,1))
	assert(scene.economy.focus == 6 and not flag.visible)
	order(3,0)
	assert(flag.visible and flag.position.distance_to(Vector3(3,0,0)) < 0.05)
	assert(scene.economy.status.text.begins_with("Recruits will gather here"))
	# Only the selected building shows its flag.
	pick(2)
	assert(not flag.visible)
	click(screen(-6,-5,1))
	assert(flag.visible)
	assert(scene.sim.recruit(6,"Peasant"))
	scene.advance(14000000)
	var recruits = scene.sim.snapshot().filter(func(row): return row[4] == 1 and row[0] > 6)
	assert(recruits.size() == 1)
	assert(Vector2(recruits[0][2],recruits[0][3]).distance_to(Vector2(3,0)) < 0.1)
	# The minimap moves the flag. Right-clicking the building removes it.
	var minimap = scene.economy.get_node("Minimap")
	click(on_minimap(minimap),MOUSE_BUTTON_RIGHT)
	assert(flag.position.distance_to(Vector3(108,0,0)) < 0.05)
	order(-6,-5)
	assert(not flag.visible)
	assert(scene.economy.focus == 6)
	order(3,0)
	scene.reset()
	assert(not flag.visible)
	# Barracks have their own flags.
	start()
	assert(scene.sim.build(1,"barracks",-200,-200))
	scene.advance(50000)
	click(screen(-2,-2,0.2))
	assert(scene.economy.focus == 8)
	order(5,0)
	assert(flag.visible)
	click(screen(-6,-5,1))
	assert(scene.economy.focus == 6 and not flag.visible)
	# An enemy building takes no flag.
	assert(not scene.sim.rally(7,0,0))

func key(code):
	for down in [true,false]:
		var event = InputEventKey.new()
		event.keycode = code
		event.pressed = down
		root.push_input(event,true)

func peasant():
	return scene.actors.get_node("1")

func commands_chain():
	# Build, then walk away.
	start()
	pick(1)
	key(KEY_B)
	key(KEY_B) # Barracks (T120)
	click(screen(-2,-2),MOUSE_BUTTON_LEFT,true)
	assert(scene.economy.placing == "" and scene.sim.economy().gold == 30)
	assert(scene.selected == [peasant()])
	order(5,0,true)
	assert(dots() == [Vector2(-2,-2),Vector2(5,0)])
	scene.advance(1000000)
	var site = scene.sim.sites().keys().filter(func(id): return id > 7 and id < 900000000)[0]
	assert(scene.sim.sites()[site][0] > 0)
	scene.advance(9000000)
	assert(scene.sim.sites()[site][0] == 0)
	assert(peasant().position.distance_to(Vector3(5,0,0)) < 0.05)
	# Walk, build, then gather. The site appears at once.
	start()
	pick(1)
	order(0,0)
	key(KEY_B)
	key(KEY_S) # Smithy (T120)
	click(screen(-2,-2),MOUSE_BUTTON_LEFT,true)
	assert(scene.sim.sites().size() == 7 and dots() == [Vector2(0,0),Vector2(-2,-2)])
	assert(scene.sim.convert(2))
	scene.advance(10000000)
	order(-5,0,true)
	assert(scene.economy.status.text == "Work in the gold mine next")
	scene.advance(12000000)
	assert(scene.sim.deposits()[0][6] == 1)
	# The Hero takes one mine after the other.
	start()
	pick(2)
	order(-5,0)
	assert(scene.economy.status.text == "Converting the gold mine")
	order(5,3,true)
	assert(scene.economy.status.text == "Convert the crystal mine next" and dots().size() == 2)
	# Attack, then return. Both units follow the same plan.
	start()
	var duel = {"version":1,"entities":[
		{"id":1,"type":"unit","tick":1,"x":0,"z":0},
		{"id":2,"type":"unit","tick":1,"x":0,"z":3},
		{"id":3,"type":"unit","tick":1,"x":6,"z":0,"team":2,"hp":30}]}
	scene.reset()
	assert(scene.sim.reset(JSON.stringify(duel)) == "")
	scene.economy.restart()
	scene.advance(50000)
	scene.select([scene.actors.get_node("1"),scene.actors.get_node("2")])
	click(screen(6,0,1),MOUSE_BUTTON_RIGHT)
	order(-2,1,true)
	scene.advance(9000000)
	assert(not scene.actors.has_node("3"))
	for id in ["1","2"]:
		assert(scene.actors.get_node(id).position.distance_to(Vector3(-2,0,1)) < 1)
	start()
	assert(scene.sim.reset(JSON.stringify(duel)) == "")
	scene.advance(50000)
	scene.select([scene.actors.get_node("1")])
	order(-2,1)
	click(screen(6,0,1),MOUSE_BUTTON_RIGHT,true)
	assert(dots() == [Vector2(-2,1),Vector2(6,0)])
	scene.advance(9000000)
	assert(not scene.actors.has_node("3"))
	# Without Shift, a build order still starts over.
	start()
	pick(1)
	order(5,0)
	order(5,3,true)
	key(KEY_B)
	key(KEY_B) # Barracks (T120)
	click(screen(-2,-2))
	assert(dots() == [Vector2(-2,-2)])

# A point on the minimap, on the screen: its layer is scaled (T120).
func on_minimap(minimap):
	var area = minimap.get_global_transform_with_canvas() * Rect2(Vector2.ZERO, minimap.size)
	return area.position + area.size * Vector2(0.75,0.5)
