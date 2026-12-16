extends SceneTree

func _initialize():
	var sim = ClassDB.instantiate("WarlordsSimulation")
	assert(sim.has_method("economy"))
	assert(sim.reset(FileAccess.get_file_as_string("res://bin/scene.json")) == "")
	sim.step()
	assert(sim.economy().gold == 80 and sim.deposits().size() == 24)
	assert(not sim.gather(1,0)) # Neutral until the Hero takes it
	assert(not sim.build(2,"barracks",-200,0))
	assert(sim.deposits()[0] == ["gold",-5.0,0.0,10000,2,0,0])
	assert(not sim.convert(1) and sim.convert(2) and sim.convertible(2) == 4)
	assert(sim.move_to(1,-300,250)) # Off the ground of the barracks
	for i in 200:
		sim.step()
	assert(sim.deposits()[0][5] == 1 and sim.convertible(2) == 0)
	for i in 200:
		sim.step()
	assert(sim.economy().gold == 90)
	assert(not sim.can_build(1,"barracks",-200,0))
	assert(sim.sites()[6] == [0,0,0,1,0,0])
	assert(sim.recruit(6,"Peasant") and not sim.recruit(6,"Pikeman") and not sim.recruit(6,"Nobody"))
	assert(sim.sites()[6] == [0,1,66,1,0,66])
	assert(sim.missing("Pikeman") == "" and sim.missing("Squire") == "Archery Range")
	root.content_scale_size = Vector2i(960,540)
	root.content_scale_mode = Window.CONTENT_SCALE_MODE_VIEWPORT
	var scene = load("res://main.tscn").instantiate()
	root.add_child(scene)
	await process_frame
	scene.set_process(false)
	for mouse in [false,true]:
		await exercise_economy(scene,mouse)
		await exercise_tower(scene,mouse)
		await exercise_base(scene,mouse)
	quit()

func load_rich(scene,changes := {}):
	var text = FileAccess.get_file_as_string("res://bin/scene.json")
	var resources = {"gold":20000,"stone":20000,"metal":20000,"crystal":20000}
	resources.merge(changes,true)
	var pattern = RegEx.create_from_string("\"resources\": \\{[^}]*\\}")
	text = pattern.sub(text,"\"resources\": " + JSON.stringify(resources))
	text = text.replace("\"enemy_attack_tick\": 1200,","").replace("\"fog\": true,","")
	text = text.left(text.find("\"trees100\"")).strip_edges().trim_suffix(",") + "}"
	scene.reset()
	assert(scene.sim.reset(text) == "")
	scene.advance(50000)

func at(x, z, height := 1.0):
	return root.get_camera_3d().unproject_position(Vector3(x,height,z))

func blue(scene,role):
	return scene.sim.snapshot().filter(func(row): return row[4]==1 and row[7]==role)

func exercise_economy(scene,mouse):
	scene.reset()
	scene.advance(50000)
<<<<<<< HEAD
	click(MOUSE_BUTTON_LEFT, at(-3,1))
	click(MOUSE_BUTTON_RIGHT, at(-5,0,0.4))
	scene.advance(2500000)
	assert(scene.sim.economy().gold == 90)
	key(KEY_B)
	assert(scene.economy.placing.is_empty() and scene.economy.status.text == "Need 100 gold and 100 stone")
	load_rich(scene,{"gold":130,"stone":100,"metal":40,"crystal":0})
	click(MOUSE_BUTTON_LEFT, at(-3,1))
=======
	var camera = root.get_camera_3d()
	assert(scene.has_node("Economy"))
	# A Peasant cannot enter a neutral mine. The Hero converts all four at once.
	click(MOUSE_BUTTON_LEFT, camera.unproject_position(Vector3(-3,1,1)))
	click(MOUSE_BUTTON_RIGHT, camera.unproject_position(Vector3(-5,0.4,0)))
	assert(scene.economy.status.text == "Only a Hero or the Palace converts mines")
	assert(not scene.economy.convert_button.is_visible_in_tree())
	click(MOUSE_BUTTON_LEFT, camera.unproject_position(Vector3(0,1,3)))
	assert(scene.economy.convert_button.text.contains("4 in reach"))
	await command(scene,mouse,KEY_V)
	scene.advance(3000000)
	assert(scene.economy.convert_button.disabled and scene.economy.convert_button.text.contains("%"))
	scene.advance(7000000)
	for i in 4:
		assert(scene.sim.deposits()[i][5] == 1)
		assert(scene.economy.deposits[i].get_node("Banner").visible)
	assert(scene.economy.convert_button.disabled)
	scene.advance(20000000)
	assert(scene.sim.economy().gold >= 100)
	click(MOUSE_BUTTON_LEFT, camera.unproject_position(Vector3(-3,1,1)))
	click(MOUSE_BUTTON_RIGHT, camera.unproject_position(Vector3(-3,0,2.5))) # Off the ground of the barracks
	scene.advance(2000000)
>>>>>>> c6521a2 (Convert leveled mines and staff them with Peasants, led by a Hero (T082))
	await command(scene,mouse,KEY_B)
	click(MOUSE_BUTTON_LEFT, at(-6,-3,0))
	assert(scene.sim.sites().size() == 2)
	click(MOUSE_BUTTON_LEFT, at(2,-2,0))
	scene.advance(50000)
	assert(scene.sim.sites().size() == 3 and scene.actors.has_node("8"))
	assert(scene.actors.get_node("8").get_meta("kind") == "barracks")
<<<<<<< HEAD
	assert(scene.sim.economy().stone == 0 and scene.sim.economy().gold == 30)
=======
	assert(scene.sim.economy().stone < 30)
>>>>>>> c6521a2 (Convert leveled mines and staff them with Peasants, led by a Hero (T082))
	scene.advance(5750000)
	assert(scene.sim.sites()[8][0] == 0)
	click(MOUSE_BUTTON_LEFT, at(2,-2))
	key(KEY_2)
	assert(scene.sim.sites()[8][1] == 0 and scene.economy.status.text == "Squire requires Archery Range")
	await command(scene,mouse,KEY_1)
	assert(scene.sim.sites()[8][1] == 1 and scene.sim.economy().metal == 0)
	key(KEY_1)
	assert(scene.sim.sites()[8][1] == 1 and scene.economy.status.text == "Need 40 metal")
	key(KEY_P)
	assert(scene.sim.sites()[8][1] == 1)
	click(MOUSE_BUTTON_LEFT, at(-6,-3))
	assert(scene.economy.recruits.palace[0].button.visible and not scene.economy.recruits.barracks[0].button.visible)
	await command(scene,mouse,KEY_P)
	assert(scene.sim.sites()[6][1] == 1)
	scene.advance(3500000)
	assert(blue(scene,"Pikeman").size() == 1 and blue(scene,"Peasant").size() == 2)
	# Soldiers cannot build.
	var recruit = scene.actors.get_node(str(blue(scene,"Pikeman")[0][0]))
	click(MOUSE_BUTTON_LEFT, root.get_camera_3d().unproject_position(recruit.position + Vector3.UP))
	assert(scene.selected == [recruit] and not scene.economy.palette.visible)
	key(KEY_B)
	assert(scene.economy.placing.is_empty())
<<<<<<< HEAD
=======
	scene.advance(3000000)
	var workers = scene.sim.snapshot().filter(func(row): return row[4] == 1 and row[7] == "Peasant")
	assert(workers.size() == 2 and scene.actors.has_node(str(workers[1][0])))
	# Right-click sends it into a mine, where it stays and pays.
	var miner = scene.actors.get_node(str(workers[1][0]))
	click(MOUSE_BUTTON_LEFT,camera.unproject_position(miner.position + Vector3.UP))
	assert(scene.selected == [miner])
	click(MOUSE_BUTTON_RIGHT,camera.unproject_position(Vector3(-5,0.4,0)))
	assert(scene.economy.status.text.begins_with("1 sent to the gold mine"))
	scene.advance(5000000)
	assert(scene.sim.deposits()[0][6] == 1 and scene.selected.is_empty())
	assert(scene.economy.deposits[0].get_node("Stock").text.contains("1/8 Peasants"))
	# The Palace converts too, and cannot train meanwhile.
	scene.reset()
	scene.advance(50000)
	click(MOUSE_BUTTON_LEFT,camera.unproject_position(Vector3(-6,1,-3)))
	await command(scene,mouse,KEY_V)
	scene.advance(1000000)
	key(KEY_P)
	assert(scene.sim.sites()[6][1] == 0 and scene.economy.peasant_button.disabled)
	scene.advance(20000000)
	assert(scene.sim.deposits()[0][5] == 1 and scene.sim.deposits()[1][5] == 1)
>>>>>>> c6521a2 (Convert leveled mines and staff them with Peasants, led by a Hero (T082))
	scene.reset()
	scene.advance(50000)
	assert(scene.sim.sites().size() == 2 and scene.sim.economy().gold == 80)
	assert(not scene.actors.has_node("9"))
<<<<<<< HEAD

# Every building, Palace level and recruit of the Human base, in tier order.
func exercise_base(scene,mouse):
	load_rich(scene)
	click(MOUSE_BUTTON_LEFT, at(-3,1))
	for kind in ["stables","archery range","market","cathedral","library"]:
		assert(scene.economy.build_actions[kind].disabled)
	key(KEY_H)
	assert(scene.economy.placing.is_empty() and scene.economy.status.text == "Stables requires Palace Lv 2")
	var sites = {}
	var plan = [["barracks",KEY_B,3,-4],["smithy",KEY_K,8,-4],["",KEY_U],
		["archery range",KEY_E,0,-1],["stables",KEY_H,4,8],["market",KEY_M,-1,9],["",KEY_U],
		["cathedral",KEY_X,9,1],["",KEY_U],["library",KEY_I,-6,4],["",KEY_U],["tower",KEY_R,9,6]]
	for step in plan:
		if step[0] == "":
			click(MOUSE_BUTTON_LEFT, at(-6,-3))
			var level = scene.sim.level()
			await command(scene,mouse,step[1])
			assert(scene.sim.sites()[6][4] > 0)
			scene.advance(16500000)
			assert(scene.sim.level() == level+1)
			assert(scene.actors.get_node("6/Health").value == 500+100*level)
			continue
		scene.select([scene.actors.get_node("1")])
		scene.advance(50000)
		await command(scene,mouse,step[1])
		assert(scene.economy.placing == step[0])
		var known = scene.sim.sites().keys()
		click(MOUSE_BUTTON_LEFT, at(step[2],step[3],0))
		var fresh = scene.sim.sites().keys().filter(func(id): return id not in known)
		assert(fresh.size() == 1, "No site for " + step[0])
		sites[step[0]] = fresh[0]
		scene.advance(22000000)
		assert(scene.sim.sites()[fresh[0]][0] == 0, "Unfinished " + step[0])
		assert(scene.actors.get_node(str(fresh[0])).get_meta("kind") == step[0])
=======
	click(MOUSE_BUTTON_LEFT,camera.unproject_position(Vector3(-3,1,1)))
	await command(scene,mouse,KEY_H)
	click(MOUSE_BUTTON_LEFT,camera.unproject_position(Vector3(-2,0,0)))
	scene.advance(5750000)
	click(MOUSE_BUTTON_LEFT,camera.unproject_position(Vector3(-2,1,0)))
	await command(scene,mouse,KEY_T)
	scene.advance(3000000)
	assert(scene.sim.economy().crystal == 10)
	assert(scene.actors.get_node("8").get_meta("kind") == "shrine")
	assert(scene.actors.get_node("9").get_meta("role") == "Black Mage")
	assert(scene.actors.get_node("9").has_node("Crest"))
	scene.reset()
	var data = FileAccess.get_file_as_string("res://bin/scene.json")
	data = data.replace("\"gold\": 80", "\"gold\": 700").replace("\"stone\": 30", "\"stone\": 300")
	data = data.replace("\"metal\": 20", "\"metal\": 60")
	assert(scene.sim.reset(data) == "")
	scene.advance(50000)
	click(MOUSE_BUTTON_LEFT,camera.unproject_position(Vector3(-6,1,-3)))
	await command(scene,mouse,KEY_U)
	assert(scene.sim.economy().gold == 660)
	scene.advance(5000000)
	assert(scene.actors.get_node("6/Health").value == 600)
	assert(scene.sim.build(1,"barracks",200,-200))
	scene.advance(7500000)
	click(MOUSE_BUTTON_LEFT,camera.unproject_position(Vector3(2,1,-2)))
	assert(scene.economy.options[2].visible and not scene.economy.options[2].disabled)
	assert(scene.economy.options[5].disabled)
	assert(scene.economy.options[5].text.contains("40 gold"))
	assert(scene.economy.options[4].text.contains("25 gold"))
	await command(scene,mouse,KEY_2)
	assert(scene.sim.sites()[8][1] == 1)
	scene.advance(3000000)
	assert(scene.sim.snapshot().any(func(row): return row[7]=="Mercenary" and row[4]==1))
	key(KEY_5)
	assert(scene.sim.sites()[8][1] == 0)
	key(KEY_2)
	assert(scene.sim.sites()[8][1] == 1)
	click(MOUSE_BUTTON_LEFT,camera.unproject_position(Vector3(-6,1,-3)))
	for tier in [3,4,5]:
		await command(scene,mouse,KEY_U)
		scene.advance(5000000)
		assert(scene.sim.level() == tier)
	assert(scene.sim.build(1,"shrine",-300,400))
	scene.advance(8500000)
	click(MOUSE_BUTTON_LEFT,camera.unproject_position(Vector3(2,1,-2)))
	key(KEY_3)
	assert(scene.sim.sites()[8][1] == 0)
	await command(scene,mouse,KEY_5)
	assert(scene.sim.sites()[8][1] == 1)
	click(MOUSE_BUTTON_LEFT,camera.unproject_position(Vector3(-3,1,4)))
	await command(scene,mouse,KEY_3)
	await command(scene,mouse,KEY_4)
	scene.advance(6500000)
	for role in ["Knight Lord","Red Mage","White Mage"]:
		assert(scene.sim.snapshot().any(func(row): return row[7]==role and row[4]==1))
>>>>>>> c6521a2 (Convert leveled mines and staff them with Peasants, led by a Hero (T082))
	assert(scene.sim.level() == 5)
	for row in [["barracks",KEY_1,"Pikeman"],["barracks",KEY_2,"Squire"],["smithy",KEY_1,"Catapult"],
			["stables",KEY_1,"Mercenary"],["stables",KEY_2,"Knight"],["stables",KEY_3,"Knight Lord"],
			["library",KEY_1,"White Mage"],["library",KEY_2,"Red Mage"],["library",KEY_3,"Black Mage"],
			["cathedral",KEY_1,"Sirian"]]:
		var place = scene.actors.get_node(str(sites[row[0]])).position
		click(MOUSE_BUTTON_LEFT, at(place.x,place.z))
		assert(scene.economy.focus == sites[row[0]], "Cannot select " + row[0])
		var before = blue(scene,row[2]).size()
		await command(scene,mouse,row[1])
		assert(scene.sim.sites()[sites[row[0]]][1] == 1)
		scene.advance(82000000 if row[2] == "Sirian" else 28000000)
		assert(blue(scene,row[2]).size() == before+1, "No " + row[2])
		var unit = blue(scene,row[2]).back()
		assert(scene.actors.get_node(str(unit[0])).get_meta("role") == row[2])
		assert(scene.sim.move_to(unit[0],-1500,roundi(100*unit[3])) or true)
	click(MOUSE_BUTTON_LEFT, at(9,1))
	key(KEY_1)
	assert(scene.economy.status.text == "Only one Sirian")

func exercise_tower(scene,mouse):
	var data = JSON.parse_string(FileAccess.get_file_as_string("res://bin/scene.json"))
	data.erase("enemy_attack_tick")
	data.erase("fog")
	for row in data.entities + data.deposits:
		for field in row:
			if row[field] is float:
				row[field] = int(row[field])
	data.version = 1
	data.trees100 = []
	data.enemy_gold = 10
	data.resources = {"gold":350,"stone":249,"metal":20,"crystal":20}
	scene.reset()
	assert(scene.sim.reset(JSON.stringify(data)) == "")
	scene.advance(50000)
	var camera = root.get_camera_3d()
	click(MOUSE_BUTTON_LEFT,camera.unproject_position(Vector3(-3,1,1)))
	key(KEY_R)
	assert(scene.economy.placing.is_empty() and scene.economy.status.text == "Need 350 gold and 250 stone")
	data.resources.stone = 250
	assert(scene.sim.reset(JSON.stringify(data)) == "")
	scene.advance(50000)
	await command(scene,mouse,KEY_R)
	assert(scene.economy.placing == "tower")
	click(MOUSE_BUTTON_LEFT,camera.unproject_position(Vector3(2,0,0)))
	scene.advance(50000)
	assert(scene.sim.sites()[8][0] > 190 and scene.sim.economy().stone == 0)
	var tower = scene.actors.get_node("8")
	assert(tower.get_meta("kind") == "tower")
	assert(tower.scale.y < 0.3)
	scene.advance(15000000)
	assert(scene.sim.sites()[8][0] == 0 and is_equal_approx(tower.scale.y,1))
	# The Hero and the Peasant enter by right-click.
	var inside = [camera.unproject_position(Vector3(0,1,3)),camera.unproject_position(scene.actors.get_node("1").position+Vector3.UP)]
	for point in inside:
		click(MOUSE_BUTTON_LEFT,point)
		assert(scene.selected.size() == 1)
		click(MOUSE_BUTTON_RIGHT,camera.unproject_position(Vector3(2,1.5,0)))
		scene.advance(5000000)
		assert(scene.selected.is_empty())
	assert(scene.sim.crew(8).size() == 2 and not scene.actors.has_node("2"))
	click(MOUSE_BUTTON_LEFT,camera.unproject_position(Vector3(2,1.5,0)))
	assert(scene.economy.focus == 8)
	assert(scene.markers.reach.visible)
	assert(scene.economy.dock.details.text.contains("Combat 22"))
	assert(scene.economy.dock.details.text.contains("2/4"))
	assert(not scene.economy.dock.actions.get_children().any(func(button): return button.visible and "Pikeman" in button.text))
	# A single unit leaves from its own button, the rest with the command.
	var seat = scene.economy.seats[0]
	assert(seat.visible and seat.text.contains("Hero") and not scene.economy.seats[2].visible)
	if mouse:
		await process_frame
		await process_frame
		click(MOUSE_BUTTON_LEFT,seat.get_global_rect().get_center())
	else:
		seat.pressed.emit()
	scene.advance(50000)
	assert(scene.sim.crew(8).size() == 1 and scene.actors.has_node("2"))
	await command(scene,mouse,KEY_N)
	scene.advance(50000)
	assert(scene.sim.crew(8).is_empty() and scene.actors.has_node("1"))
	assert(not scene.economy.unload_button.visible)
	# An enemy in range is shot, and can be picked by right-click.
	data.entities.append({"id":20,"type":"unit","tick":1,"x":6,"z":0,"team":2,"name":"Knight","hp":9000})
	data.resources = {"gold":700,"stone":500}
	assert(scene.sim.reset(JSON.stringify(data)) == "")
	scene.advance(50000)
	assert(scene.sim.build(1,"tower",200,0))
	scene.advance(15000000)
	click(MOUSE_BUTTON_LEFT,camera.unproject_position(Vector3(2,1.5,0)))
	assert(scene.economy.focus == 21)
	click(MOUSE_BUTTON_RIGHT,camera.unproject_position(Vector3(6,1,0)))
	assert(scene.economy.status.text == "Tower attacks this enemy")
	var before = scene.actors.get_node("20/Health").value
	scene.advance(50000)
	var flown = 0
	for i in 100:
		scene.advance(50000)
		flown = maxi(flown,scene.markers.missiles.get_child_count())
	assert(flown > 0 and scene.actors.get_node("20/Health").value < before)

func command(scene,mouse,code):
	if not mouse:
		key(code)
		return
	# Wait for the selected building's command bar to finish layout.
	await process_frame
	await process_frame
	var label = OS.get_keycode_string(code)
	var matches = scene.economy.dock.find_children("*","Button",true,false).filter(
		func(button): return button.is_visible_in_tree() and button.text.strip_edges().get_slice(" ",0) == label)
	assert(matches.size()==1, "Expected one visible button for " + label)
	var target = matches[0]
	assert(not target.disabled)
	assert(target.get_global_rect().end.x <= root.get_visible_rect().end.x)
	var point = target.get_global_rect().get_center()
	assert(root.get_visible_rect().has_point(point))
	for down in [true,false]:
		var event = InputEventMouseButton.new()
		event.button_index = MOUSE_BUTTON_LEFT
		event.position = point
		event.pressed = down
		root.push_input(event,true)
		# A refresh while held must preserve the pending release.
		scene.advance(100000)

func click(button, point):
	for down in [true,false]:
		var event = InputEventMouseButton.new()
		event.button_index = button
		event.position = point
		event.pressed = down
		root.push_input(event,true)

func key(code):
	for down in [true,false]:
		var event = InputEventKey.new()
		event.keycode = code
		event.pressed = down
		root.push_input(event,true)
