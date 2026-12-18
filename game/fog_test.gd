extends SceneTree

const Scenes = preload("res://test_scenes.gd")

var scene

func ids():
	return scene.actors.get_children().map(func(actor): return int(str(actor.name)))

func march(x, z, seconds):
	assert(scene.sim.move_to(2, x*100, z*100))
	scene.advance(seconds*1000000)

func _initialize():
	root.content_scale_size = Vector2i(960,540)
	root.content_scale_mode = Window.CONTENT_SCALE_MODE_VIEWPORT
	scene = load("res://main.tscn").instantiate()
	root.add_child(scene)
	await process_frame
	scene.set_process(false)
	scene.reset()
	scene.advance(50000)
	# The red camp starts hidden. Blue knows only its own two units: no Palace yet.
	assert(ids() == [1,2])
	enemies_come_and_go()
	briefly_seen_buildings_are_named()
	terrain_is_discovered()
	stock_goes_stale()
	lost_mine()
	depleted_mine()
	rebuilding_under_fog()
	memories_stay_still()
	quit()

# A quiet foggy field: blue Knight 2, a tough red Knight 3 and a red Palace 4.
func field():
	scene.reset()
	var data = {"version":1,"fog":true,"resources":{"gold":0},
		"deposits":[{"kind":"gold","x":0,"z":4,"amount":100},{"kind":"stone","x":20,"z":-4,"amount":100}],
		"entities":[
			{"id":2,"type":"unit","tick":1,"x":0,"z":0},
			{"id":3,"type":"unit","tick":1,"x":20,"z":3,"team":2,"hp":5000},
			{"id":4,"type":"palace","tick":1,"x":20,"z":0,"team":2}]}
	assert(scene.sim.reset(JSON.stringify(data)) == "")
	scene.economy.restart()
	scene.advance(50000)

func enemies_come_and_go():
	field()
	assert(ids() == [2])
	march(14,3,6)
	assert(scene.actors.has_node("3") and scene.actors.has_node("4"))
	assert(scene.sim.attack(2,3))
	scene.advance(4000000)
	assert(scene.actors.get_node("3/Health").value < 5000)
	march(-5,0,12)
	# Troops vanish. The Palace stays on the map as a memory.
	assert(not scene.actors.has_node("3") and scene.actors.has_node("4"))
	march(14,3,7)
	# Health lost earlier is not announced as a fresh hit.
	assert(scene.actors.get_node("3/Health").value < 5000)
	assert(not scene.actors.get_node("3").has_node("Damage"))

# A slow frame can skip past the moment a building was in sight.
func briefly_seen_buildings_are_named():
	field()
	for goal in [1400,-500]:
		assert(scene.sim.move_to(2,goal,0))
		for tick in 150:
			scene.sim.step()
	scene.advance(50000)
	assert(scene.actors.get_node("4").get_meta("remembered"))
	assert(scene.actors.get_node("4/Badge").text == "Palace")

func tree_at(x, z):
	for tree in scene.get_tree().get_nodes_in_group("trees"):
		if absf(tree.position.x - x) < 0.01 and absf(tree.position.z - z) < 0.01:
			return tree

# Deposits and trees show up when explored and stay known afterwards.
func terrain_is_discovered():
	field()
	var near = scene.economy.deposits[0]
	var far = scene.economy.deposits[1]
	assert(near.visible and not far.visible)
	# Trees stand on the centers of map cells (T106).
	assert(tree_at(-1,11).visible == false and tree_at(3,11).visible == false)
	assert(tree_at(5,-5).visible)
	assert(not tree_at(19,7).visible)
	assert(scene.fog.state_at(Vector3(0,0,0)) == 2)
	assert(scene.fog.state_at(Vector3(20,0,0)) == 0)
	march(15,2,7)
	assert(far.visible and tree_at(19,7).visible)
	march(-5,0,9)
	assert(far.visible and tree_at(19,7).visible)
	assert(scene.fog.state_at(Vector3(20,0,-4)) == 1)
	scene.reset()
	scene.advance(50000)
	assert(not tree_at(19,7).visible)
	assert(scene.fog.state_at(Vector3(20,0,-4)) == 0)

# Red keeps mining out of sight, but the label shows the last scouted amount.
func stock_goes_stale():
	scene.reset()
	scene.advance(50000)
	march(106,-2,42) # Beside red's gold mine, 113 units east
	var left = scene.sim.deposits()[4][3]
	assert(scene.economy.mine_text(4).begins_with("Gold mine  Lv 3\nStock %d" % left))
	march(92,-2,6)
	var scouted = scene.economy.mine_text(4)
	scene.advance(10000000)
	assert(scene.sim.deposits()[4][3] < left)
	assert(scene.economy.mine_text(4) == scouted)

func click(button, point):
	for down in [true,false]:
		var event = InputEventMouseButton.new()
		event.position = point
		event.button_index = button
		event.pressed = down
		root.push_input(event,true)

# A remembered Palace is dimmed in place, keeps its last known level and can be attacked.
func memories_stay_still():
	scene.reset()
	var peaceful = Scenes.scene_with_palaces().replace("\"enemy_attack_tick\": 1200","\"enemy_attack_tick\": 9000")
	assert(scene.sim.reset(peaceful) == "")
	scene.advance(50000)
	march(107,1,42)
	march(0,3,42)
	var palace = scene.actors.get_node("7")
	var badge = palace.get_node("Badge").text
	# Richer start mines (T102) may leave a Peasant in its queue when last seen.
	assert(badge == "Palace  Lv 1" or badge.ends_with("%") and badge.contains("queued"))
	assert(palace.get_meta("remembered"))
	scene.advance(150000000)
	assert(scene.sim.sites()[7][3] > 1)
	assert(palace.get_node("Badge").text == badge)
	# Right-clicking the memory sends the Knight to attack the real building.
	var start = scene.camera.position
	click(MOUSE_BUTTON_LEFT,scene.camera.unproject_position(scene.actors.get_node("2").position+Vector3.UP))
	assert(scene.selected.size() == 1)
	scene.camera.position = start + Vector3(114,0,0)
	click(MOUSE_BUTTON_RIGHT,scene.camera.unproject_position(palace.position+Vector3.UP))
	scene.camera.position = start
	# The path now bends around the grid mines next to the start.
	scene.advance(7000000)
	assert(scene.actors.get_node("2").position.x > 10)

func lost_mine():
	scene.reset()
	var data = {"version":1,"fog":true,"enemy_attack_tick":9000,
		"deposits":[{"kind":"gold","x":0,"z":0,"amount":100,"team":1}],
		"entities":[
			{"id":2,"type":"unit","name":"Hero","tick":1,"x":-16,"z":0},
			{"id":4,"type":"palace","tick":1,"x":4,"z":0,"team":2}]}
	assert(scene.sim.reset(JSON.stringify(data)) == "")
	scene.economy.restart()
	scene.advance(50000)
	var mine = scene.economy.deposits[0]
	assert(mine.get_meta("team") == 1)
	scene.advance(20200000)
	var stock = scene.economy.mine_text(0).get_slice("  ·  ",0)
	scene.advance(1800000)
	assert(scene.sim.deposits()[0][5] == 2 and scene.fog.state_at(mine.position) == 1)
	assert(mine.visible and not mine.get_node("Banner").visible)
	assert(scene.economy.mine_text(0).get_slice("  ·  ",0) == stock)
	scene.select([scene.actors.get_node("2")])
	click(MOUSE_BUTTON_RIGHT,scene.camera.unproject_position(mine.position + Vector3.UP*0.4))
	assert(scene.economy.status.text == "Converting the gold mine")

func depleted_mine():
	scene.reset()
	var data = {"version":1,"fog":true,
		"deposits":[{"kind":"gold","x":0,"z":0,"amount":2,"team":1}],
		"entities":[{"id":2,"type":"unit","name":"Hero","tick":1,"x":-16,"z":0}]}
	assert(scene.sim.reset(JSON.stringify(data)) == "")
	scene.economy.restart()
	scene.advance(50000)
	var mine = scene.economy.deposits[0]
	assert(mine.visible and mine.get_node("Banner").visible)
	scene.advance(5000000)
	assert(scene.sim.deposits()[0][3] == 0 and scene.fog.state_at(mine.position) == 2)
	assert(mine.visible and scene.economy.mine_text(0).contains("Run dry"))
	# Nothing is written over mines. A click shows the details in the selection panel.
	for node in scene.economy.deposits:
		assert(node.find_children("*","Label3D").is_empty())
	click(MOUSE_BUTTON_LEFT,scene.camera.unproject_position(Vector3(0,0.4,0)))
	assert(scene.economy.panel.heading.text == "Gold mine  Lv 1")
	assert(scene.economy.panel.details.text.contains("Run dry") and scene.economy.panel.details.text.contains("Yours"))
	assert(not scene.economy.panel.life.visible)
	assert(scene.get_node("Economy/Minimap").markers().any(func(mark): return mark.kind == "deposit"))

func rebuilding_under_fog():
	scene.reset()
	var data = {"version":1,"fog":true,
		"deposits":[{"kind":"gold","x":0,"z":0,"amount":800}],
		"entities":[{"id":2,"type":"unit","name":"Hero","tick":1,"x":-2,"z":0,"damage":600}]}
	assert(scene.sim.reset(JSON.stringify(data)) == "")
	scene.economy.restart()
	scene.advance(50000)
	assert(scene.sim.attack_mine(2,0))
	scene.advance(50000)
	assert(scene.economy.mine_text(0).contains("Rebuilding") and not scene.economy.mine_text(0).contains(" s"))
	click(MOUSE_BUTTON_LEFT,scene.camera.unproject_position(Vector3(0,0.4,0)))
	assert(scene.economy.panel.details.text.contains("Rebuilding") and not scene.economy.panel.details.text.contains("240"))
	scene.select([scene.actors.get_node("2")])
	var point = scene.camera.unproject_position(Vector3(0,0.4,0))
	click(MOUSE_BUTTON_RIGHT,point)
	assert(scene.economy.status.text.contains("Rebuilding") and not scene.economy.status.text.contains("240"))
	march(-20,0,10)
	var memory = scene.economy.mine_text(0)
	assert(memory.contains("Rebuilding"))
	scene.advance(241000000)
	assert(scene.economy.mine_text(0) == memory and not scene.sim.convert(2,0))
	click(MOUSE_BUTTON_RIGHT,point)
	assert(scene.economy.status.text.begins_with("Last seen"))
	assert(scene.economy.status.text.contains("Rebuilding"))
	# Under fog the panel shows the remembered mine, marked as last seen.
	scene.select([])
	click(MOUSE_BUTTON_LEFT,point)
	assert(scene.economy.panel.details.text.begins_with("Last seen") and scene.economy.panel.details.text.contains("Rebuilding"))
	march(-3,0,10)
	assert(not scene.economy.mine_text(0).contains("Rebuilding") and scene.sim.convert(2,0))
