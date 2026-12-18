extends SceneTree

const Scenes = preload("res://test_scenes.gd")

func _initialize():
	var sim = ClassDB.instantiate("WarlordsSimulation")
	assert(sim.has_method("economy"))
	assert(sim.upgrades("eyrie")[0].palace == 4)
	# Wall sections stand one per cell, on cell centres (T106).
	assert(sim.wall_line(0,0,220,0) == [Vector2i(100,100),Vector2i(300,100)])
	assert(sim.reset(FileAccess.get_file_as_string("res://bin/scene.json")) == "")
	sim.step()
	assert(sim.economy().gold == 300 and sim.deposits().size() == 96)
	assert(not sim.gather(1,0)) # Neutral until the Hero takes it
	assert(not sim.build(2,"barracks",-200,0))
	# The four start mines are level 3 (T102). The Hero's radius reaches them all.
	assert(sim.deposits()[0] == ["gold",-6.0,0.0,15000,3,0,0,600,0,600])
	assert(sim.conversion_radius(2) == 8.0 and sim.conversion_radius(1) == 0.0)
	assert(not sim.convert(1) and sim.convert(2) and sim.convertible(2) == 4)
	assert(sim.move_to(1,-300,300)) # Off the ground of the barracks
	for i in 200:
		sim.step()
	assert(sim.deposits()[0][5] == 1 and sim.convertible(2) == 0)
	for i in 200:
		sim.step()
	assert(sim.economy().gold == 320)
	assert(sim.can_build(1,"barracks",-200,0))
	# No Palace at the start (T102): the Hero founds it where it used to stand.
	assert(sim.level() == 0 and not sim.snapshot().any(func(row): return row[1] == "palace" and row[4] == 1))
	assert(sim.build(2,"palace",-600,-600))
	var palace = sim.snapshot().filter(func(row): return row[1] == "palace" and row[4] == 1)[0][0]
	assert(sim.conversion_radius(palace) == 0.0)
	for i in 300:
		sim.step()
	assert(sim.sites()[palace] == [0,0,0,1,0,0,0,""] and sim.level() == 1)
	assert(sim.conversion_radius(palace) == 15.0)
	assert(sim.recruit(palace,"Peasant") and not sim.recruit(palace,"Pikeman") and not sim.recruit(palace,"Nobody"))
	assert(sim.sites()[palace] == [0,1,66,1,0,66,0,""])
	assert(sim.missing("Pikeman") == "" and sim.missing("Squire") == "Archery Range")
	root.content_scale_size = Vector2i(960,540)
	root.content_scale_mode = Window.CONTENT_SCALE_MODE_VIEWPORT
	var scene = load("res://main.tscn").instantiate()
	root.add_child(scene)
	await process_frame
	scene.set_process(false)
	for mouse in [false,true]:
		await raze_mine(scene,mouse)
		await exercise_economy(scene,mouse)
		await exercise_tower(scene,mouse)
		await exercise_many_towers(scene,mouse)
		await exercise_heal(scene,mouse)
		await exercise_spells(scene,mouse)
		await exercise_convert_building(scene,mouse)
		await exercise_temples(scene,mouse)
		await exercise_base(scene,mouse)
		await exercise_mixed(scene,mouse)
		await exercise_queue(scene,mouse)
		await exercise_repair(scene,mouse)
		await exercise_production(scene,mouse)
		await exercise_gate(scene,mouse)
		load_rich(scene,{"stone":120})
		click(MOUSE_BUTTON_LEFT,at(-3,1))
		await command(scene,mouse,KEY_TAB) # Page 2: F1 Eyrie, F2 Wall
		await command(scene,mouse,KEY_F2)
		var known = scene.sim.sites().keys()
		for down in [true,false]:
			var event = InputEventMouseButton.new()
			event.button_index = MOUSE_BUTTON_LEFT
			event.position = at(1 if down else 7,-9,0) # Four cells, clear of the stone mine
			event.pressed = down
			root.push_input(event,true)
			scene.advance(100000)
			if down:
				scene.economy.preview(at(7,-9,0))
				var sections = scene.economy.sections
				assert(sections.size()==4)
				assert(sections[2].material_override.albedo_color.g > 0.8)
				assert(sections[3].material_override.albedo_color.g < 0.5)
		var walls = scene.sim.sites().keys().filter(func(id): return id not in known)
		assert(walls.size() == 3)
		scene.advance(30000000)
		for id in walls:
			assert(scene.sim.sites()[id][0] == 0)
			assert(scene.actors.get_node(str(id)).get_meta("kind") == "wall")
	quit()

func raze_mine(scene,mouse):
	scene.reset()
	scene.advance(50000)
	click(MOUSE_BUTTON_LEFT,at(0,3))
	await command(scene,mouse,KEY_T)
	click(MOUSE_BUTTON_LEFT,at(-5,0,0.4))
	scene.advance(35000000)
	var mine = scene.economy.deposits[0]
	assert(mine.visible and scene.economy.mine_text(0).contains("Rebuilding"))
	assert(scene.sim.economy().gold == 600 and scene.sim.deposits()[0][3] == 14400)
	assert(not scene.sim.attack_mine(2,0))

func load_rich(scene,changes := {},palaces := false):
	var text = Scenes.scene_with_palaces() if palaces else FileAccess.get_file_as_string("res://bin/scene.json")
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

# Conversion rings on screen: centre and radius in world units.
func rings(scene):
	return scene.markers.rings().map(func(ring): return [Vector2(snappedf(ring.position.x,0.01),snappedf(ring.position.z,0.01)),snappedf(ring.scale.x,0.01)])

func blue(scene,role):
	return scene.sim.snapshot().filter(func(row): return row[4]==1 and row[7]==role)

func exercise_economy(scene,mouse):
	scene.reset()
	scene.advance(50000)
	var camera = root.get_camera_3d()
	assert(scene.has_node("Economy"))
	# A Peasant cannot enter a neutral mine. The Hero converts all four at once.
	click(MOUSE_BUTTON_LEFT, camera.unproject_position(Vector3(-3,1,1)))
	click(MOUSE_BUTTON_RIGHT, camera.unproject_position(Vector3(-5,0.4,0)))
	assert(scene.economy.status.text == "Only a Hero or the Palace converts mines")
	assert(not scene.economy.convert_button.is_visible_in_tree())
	click(MOUSE_BUTTON_LEFT, camera.unproject_position(Vector3(0,1,3)))
	assert(scene.economy.convert_button.text.contains("4 in reach"))
	await command(scene,mouse,KEY_F1) # The Hero's first action converts
	scene.advance(3000000)
	assert(scene.economy.convert_button.disabled and scene.economy.convert_button.text.contains("%"))
	scene.advance(7000000)
	for i in 4:
		assert(scene.sim.deposits()[i][5] == 1)
		assert(scene.economy.deposits[i].get_node("Banner").visible)
	assert(scene.economy.convert_button.disabled)
	click(MOUSE_BUTTON_LEFT,at(-3,1))
	click(MOUSE_BUTTON_RIGHT,at(-5,0,0.4))
	assert(scene.economy.status.text.begins_with("1 sent to the gold mine"))
	scene.advance(5000000)
	assert(scene.sim.deposits()[0][6] == 1 and scene.selected.is_empty())
	assert(scene.economy.mine_text(0).contains("1/8 Peasants"))
	# No Palace at the start (T102). The Hero builds one with P; a ring shows
	# its conversion radius, as it shows the Hero's.
	scene.reset()
	scene.advance(50000)
	assert(rings(scene) == [[Vector2(0,3),8.0]])
	click(MOUSE_BUTTON_LEFT,at(0,3))
	assert(scene.economy.palette.visible and scene.economy.build_actions.palace.text.contains("100 gold + 100 stone"))
	await command(scene,mouse,KEY_F2) # Convert F1, then the building menu
	assert(scene.economy.placing == "palace")
	# The ghost snaps to the map cells, which show while placing (T106).
	scene.economy.preview(at(-5.3,-3.6,0))
	var ghost = scene.economy.ghost.position
	assert(scene.economy.grid_lines.visible and Vector2(ghost.x,ghost.z).is_equal_approx(Vector2(-6,-4)))
	assert(scene.economy.ghost.scale.x == 4.0)
	click(MOUSE_BUTTON_LEFT,at(-6,-4,0))
	scene.advance(50000)
	assert(not scene.economy.grid_lines.visible)
	assert(scene.sim.sites().has(6) and scene.actors.get_node("6").get_meta("kind") == "palace")
	assert(scene.sim.economy().gold == 200 and scene.sim.economy().stone == 200)
	assert(rings(scene).size() == 1) # Not before it stands
	scene.advance(12000000)
	assert(scene.sim.sites()[6][0] == 0 and scene.sim.level() == 1)
	assert(rings(scene).has([Vector2(-6,-4),15.0]))
	# The Palace converts too, and cannot train meanwhile.
	click(MOUSE_BUTTON_LEFT,camera.unproject_position(Vector3(-6,1,-4)))
	assert(scene.economy.focus == 6)
	await command(scene,mouse,KEY_F3) # Peasant F1, Upgrade F2, Convert F3
	scene.advance(1000000)
	key(KEY_F1)
	assert(scene.sim.sites()[6][1] == 0 and scene.economy.recruits.palace[0].button.disabled)
	scene.advance(20000000)
	for i in 4:
		assert(scene.sim.deposits()[i][5] == 1)
	load_rich(scene,{"gold":99},true)
	click(MOUSE_BUTTON_LEFT,at(-3,1))
	key(KEY_F2)
	assert(scene.economy.placing.is_empty() and scene.economy.status.text == "Need 100 gold and 100 stone")
	load_rich(scene,{"gold":130,"stone":100,"metal":40,"crystal":0},true)
	click(MOUSE_BUTTON_LEFT, at(-3,1))
	await command(scene,mouse,KEY_F2)
	click(MOUSE_BUTTON_LEFT, at(-6,-4,0))
	assert(scene.sim.sites().size() == 6) # Two Palaces and four temples
	click(MOUSE_BUTTON_LEFT, at(2,0,0))
	scene.advance(50000)
	assert(scene.sim.sites().size() == 7 and scene.actors.has_node("8"))
	assert(scene.actors.get_node("8").get_meta("kind") == "barracks")
	assert(scene.sim.economy().stone == 0 and scene.sim.economy().gold == 30)
	scene.advance(5750000)
	assert(scene.sim.sites()[8][0] == 0)
	click(MOUSE_BUTTON_LEFT, at(2,0))
	key(KEY_F2)
	assert(scene.sim.sites()[8][1] == 0 and scene.economy.status.text == "Squire requires Archery Range")
	await command(scene,mouse,KEY_F1)
	assert(scene.sim.sites()[8][1] == 1 and scene.sim.economy().metal == 0)
	key(KEY_F1)
	assert(scene.sim.sites()[8][1] == 1 and scene.economy.status.text == "Need 40 metal")
	key(KEY_F3)
	assert(scene.sim.sites()[8][1] == 1 and scene.economy.status.text == "No action on F3")
	click(MOUSE_BUTTON_LEFT, at(-6,-4))
	assert(scene.economy.recruits.palace[0].button.visible and not scene.economy.recruits.barracks[0].button.visible)
	await command(scene,mouse,KEY_F1)
	assert(scene.sim.sites()[6][1] == 1)
	scene.advance(3500000)
	assert(blue(scene,"Pikeman").size() == 1 and blue(scene,"Peasant").size() == 2)
	# Soldiers cannot build.
	var recruit = scene.actors.get_node(str(blue(scene,"Pikeman")[0][0]))
	click(MOUSE_BUTTON_LEFT, root.get_camera_3d().unproject_position(recruit.position + Vector3.UP))
	assert(scene.selected == [recruit] and not scene.economy.palette.visible)
	key(KEY_F2)
	assert(scene.economy.placing.is_empty())
	scene.reset()
	scene.advance(50000)
	assert(scene.sim.sites().size() == 4 and scene.sim.economy().gold == 300) # Temples only
	assert(not scene.actors.has_node("6") and not scene.actors.has_node("9"))

# Every building, Palace level and recruit of the Human base, in tier order.
func exercise_base(scene,mouse):
	load_rich(scene)
	click(MOUSE_BUTTON_LEFT, at(-3,1))
	for kind in ["stables","archery range","market","cathedral","library"]:
		assert(scene.economy.build_actions[kind].disabled)
	key(KEY_F5)
	assert(scene.economy.placing.is_empty() and scene.economy.status.text == "Stables requires Palace Lv 2")
	var sites = {}
	# The Palace comes first: the match starts without one (T102).
	# A Peasant's menu: F1 Palace to F9 Tower, then Tab for Eyrie (F1), Wall, Gate and Repair.
	# Sites lie on the grid (T106) clear of the mines, trees and each other.
	var plan = [["palace",KEY_F1,-6,-4],["barracks",KEY_F2,8,-2],["smithy",KEY_F3,14,-2],["",KEY_F2],
		["archery range",KEY_F4,-12,-2],["stables",KEY_F5,-2,-8],["market",KEY_F6,14,-8],["",KEY_F2],
		["cathedral",KEY_F7,9,1],["",KEY_F2],["library",KEY_F8,-6,4],["",KEY_F2],["tower",KEY_F9,11,-9],["eyrie",KEY_F1,-8,8,true]]
	for step in plan:
		if step[0] == "":
			click(MOUSE_BUTTON_LEFT, at(-6,-4))
			var level = scene.sim.level()
			await command(scene,mouse,step[1])
			assert(scene.sim.sites()[sites.palace][4] > 0)
			scene.advance(16500000)
			assert(scene.sim.level() == level+1)
			assert(scene.actors.get_node(str(sites.palace)+"/Health").value == 500+100*level)
			continue
		scene.select([scene.actors.get_node("1")])
		scene.advance(50000)
		if step.size() > 4:
			await command(scene,mouse,KEY_TAB)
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
	assert(scene.sim.level() == 5)
	for target_level in [2,3]:
		click(MOUSE_BUTTON_LEFT, at(-8,8))
		scene.advance(50000)
		await command(scene,mouse,KEY_F4) # After Eagle, Pegasus and Dragon
		scene.advance(16500000)
		assert(scene.sim.sites()[sites.eyrie][3] == target_level)
	for row in [["barracks",KEY_F1,"Pikeman"],["barracks",KEY_F2,"Squire"],["smithy",KEY_F1,"Catapult"],
			["stables",KEY_F1,"Mercenary"],["stables",KEY_F2,"Knight"],["stables",KEY_F3,"Knight Lord"],
			["library",KEY_F1,"White Mage"],["library",KEY_F2,"Red Mage"],["library",KEY_F3,"Black Mage"],
			["eyrie",KEY_F1,"Eagle"],["eyrie",KEY_F2,"Pegasus"],["eyrie",KEY_F3,"Dragon"],["cathedral",KEY_F1,"Sirian"]]:
		var place = scene.actors.get_node(str(sites[row[0]])).position
		click(MOUSE_BUTTON_LEFT, at(place.x,place.z))
		assert(scene.economy.focus == sites[row[0]], "Cannot select " + row[0])
		var before = blue(scene,row[2]).size()
		await command(scene,mouse,row[1])
		assert(scene.sim.sites()[sites[row[0]]][1] == 1)
		scene.advance(82000000 if row[2] in ["Sirian","Dragon"] else 28000000)
		assert(blue(scene,row[2]).size() == before+1, "No " + row[2])
		var unit = blue(scene,row[2]).back()
		assert(scene.actors.get_node(str(unit[0])).get_meta("role") == row[2])
		if row[0] == "eyrie":
			assert(scene.actors.get_node(str(unit[0])).position.y > 2)
		assert(scene.sim.move_to(unit[0],-1500,roundi(100*unit[3])) or true)
	click(MOUSE_BUTTON_LEFT, at(9,1))
	key(KEY_F1)
	assert(scene.economy.status.text == "Only one Sirian")
	await exercise_research(scene,mouse,sites)

# Every research by its button or key. Slots shift as research is learned.
func exercise_research(scene,mouse,sites):
	# Research follows the recruits (and the Palace's Upgrade and Convert) on the F keys.
	var plan = [["palace",KEY_F4,"PPGU"],["palace",KEY_F4,"PRGU"],
		["smithy",KEY_F3,"PAR0"],["smithy",KEY_F2,"PWE0"],["smithy",KEY_F2,"PWE1"],["smithy",KEY_F2,"PAR1"],
		["stables",KEY_F4,"PWAR"],
		["archery range",KEY_F3,"PFLA"],["archery range",KEY_F2,"PBOW"],["archery range",KEY_F1,"PFLE"],
		["market",KEY_F1,"PIB0"],["market",KEY_F2,"PTRA"],["market",KEY_F1,"PIB1"],["market",KEY_F1,"PIB2"],
		["cathedral",KEY_F3,"PKNI"],["cathedral",KEY_F2,"PHOC"],["cathedral",KEY_F2,"PPAL"]]
	for step in plan:
		var place = scene.actors.get_node(str(sites[step[0]])).position
		click(MOUSE_BUTTON_LEFT, at(place.x,place.z))
		assert(scene.economy.focus == sites[step[0]], "Cannot select " + step[0])
		await command(scene,mouse,step[1])
		assert(scene.sim.sites()[sites[step[0]]][7] == step[2], "Not studying " + step[2])
		scene.advance(25000000)
		assert(step[2] in scene.sim.learned(), "Not learned " + step[2])
		if step[2] == "PTRA":
			await exercise_trade(scene,mouse)
	# Nothing is left to study in these buildings.
	for kind in ["smithy","archery range","cathedral","stables"]:
		var place = scene.actors.get_node(str(sites[kind])).position
		click(MOUSE_BUTTON_LEFT, at(place.x,place.z))
		scene.advance(50000)
		assert(scene.economy.study_buttons.all(func(button): return not button.visible))

func exercise_trade(scene,mouse):
	assert(scene.economy.pair_button.text.contains("Gold → Metal"))
	# Income II (F1), then the pair (F2) and the sale (F3).
	assert(scene.economy.pair_button.text.begins_with(" F2 ") and scene.economy.trade_button.text.begins_with(" F3 "))
	for pair in ["Gold → Stone","Gold → Crystal","Metal → Gold"]:
		await command(scene,mouse,KEY_F2)
		assert(scene.economy.pair_button.text.contains(pair))
	var metal = scene.sim.economy().metal
	await command(scene,mouse,KEY_F3)
	assert(metal - scene.sim.economy().metal == 100)
	assert(scene.economy.status.text.begins_with("Sold 100 metal"))
	if not mouse:
		for down in [true,false]:
			var event = InputEventKey.new()
			event.keycode = KEY_F3
			event.shift_pressed = true
			event.pressed = down
			root.push_input(event,true)
		assert(metal - scene.sim.economy().metal == 600)

# A walking White Mage does not heal by itself; F1 or its button casts Heal Group.
func exercise_heal(scene,mouse):
	scene.reset()
	var data = {"version":1,"deposits":[],"entities":[
		{"id":1,"type":"unit","name":"White Mage","tick":1,"x":0,"z":0},
		{"id":2,"type":"unit","name":"Knight","tick":1,"x":1,"z":0},
		{"id":3,"type":"unit","name":"Pikeman","tick":1,"x":3,"z":0,"team":2,"damage":40}]}
	assert(scene.sim.reset(JSON.stringify(data)) == "")
	scene.economy.restart()
	scene.advance(50000)
	scene.select([scene.actors.get_node("1")])
	scene.advance(50000)
	await command(scene,mouse,KEY_F1)
	assert(scene.economy.status.text.begins_with("No one hurt"))
	assert(scene.sim.move_group([1,2],0,-3000))
	assert(scene.sim.attack(3,2))
	for i in 100:
		if scene.sim.snapshot().any(func(row): return row[0] == 2 and row[5] < row[6]):
			break
		scene.advance(50000)
	assert(scene.sim.snapshot().any(func(row): return row[0] == 2 and row[5] < row[6]))
	await command(scene,mouse,KEY_F1)
	assert(scene.economy.status.text == "Healing the group")

# F1 and F2 cast each mage's two spells (T096, T104).
func exercise_spells(scene,mouse):
	scene.reset()
	var data = {"version":1,"deposits":[],"entities":[
		{"id":1,"type":"unit","name":"Red Mage","tick":1,"x":0,"z":0},
		{"id":2,"type":"unit","name":"Black Mage","tick":1,"x":0,"z":2},
		{"id":3,"type":"unit","name":"Knight","tick":1,"x":3,"z":1,"team":2},
		{"id":4,"type":"unit","name":"White Mage","tick":1,"x":-3,"z":5,"team":2}]} # Too far to heal the Knight
	assert(scene.sim.reset(JSON.stringify(data)) == "")
	scene.economy.restart()
	scene.advance(50000)
	for row in [[1,KEY_F1,"Ring of Fire"],[1,KEY_F2,"Resist Fire"],[2,KEY_F1,"Hand of Ice"],[2,KEY_F2,"Drain Mana"]]:
		scene.select([scene.actors.get_node(str(row[0]))])
		scene.advance(50000)
		var mana = scene.sim.mana(row[0])
		await command(scene,mouse,row[1])
		assert(scene.economy.status.text == row[2] + " cast", scene.economy.status.text)
		assert(scene.sim.mana(row[0]) < mana)
	assert(scene.sim.mana(4) == 0)
	scene.advance(100000)
	var knight = scene.sim.snapshot().filter(func(row): return row[0] == 3)[0]
	assert(knight[5] == 150-60-20)

# V with the Hero selected takes the red Barracks beside it.
func exercise_convert_building(scene,mouse):
	scene.reset()
	var data = {"version":1,"deposits":[],"entities":[
		{"id":1,"type":"unit","name":"Hero","tick":1,"x":0,"z":0},
		{"id":2,"type":"barracks","tick":1,"x":4,"z":0,"team":2},
		{"id":3,"type":"palace","tick":1,"x":-20,"z":0,"team":1}]}
	var problem = scene.sim.reset(JSON.stringify(data))
	assert(problem == "", str(problem))
	scene.economy.restart()
	scene.advance(50000)
	assert(scene.actors.get_node("2").get_meta("team") == 2)
	scene.select([scene.actors.get_node("1")])
	scene.advance(50000)
	assert(scene.economy.convert_button.text.contains("1 in reach"))
	await command(scene,mouse,KEY_F1)
	assert(scene.economy.status.text.begins_with("Converting"))
	scene.advance(11000000)
	assert(scene.sim.snapshot().any(func(row): return row[0] == 2 and row[4] == 1))
	assert(scene.actors.get_node("2").get_meta("team") == 1)
	var place = scene.actors.get_node("2").position
	click(MOUSE_BUTTON_LEFT, at(place.x,place.z))
	assert(scene.economy.focus == 2)

# The Hero takes four neutral temples with V; each creature by button and key.
func exercise_temples(scene,mouse):
	scene.reset()
	var data = {"version":1,"deposits":[],
		"resources":{"gold":20000,"stone":20000,"metal":20000,"crystal":20000},"entities":[
		{"id":1,"type":"unit","name":"Hero","tick":1,"x":0,"z":0},
		{"id":2,"type":"celestial temple","tick":1,"x":6,"z":-6,"team":0},
		{"id":3,"type":"dragon temple","tick":1,"x":6,"z":6,"team":0},
		{"id":4,"type":"elemental temple","tick":1,"x":-6,"z":6,"team":0},
		{"id":5,"type":"infernal temple","tick":1,"x":-6,"z":-6,"team":0},
		{"id":6,"type":"palace","tick":1,"x":-20,"z":0,"team":1}]}
	var problem = scene.sim.reset(JSON.stringify(data))
	assert(problem == "", str(problem))
	scene.economy.restart()
	scene.advance(50000)
	assert(scene.actors.get_node("3").get_meta("team") == 0)
	scene.select([scene.actors.get_node("1")])
	scene.advance(50000)
	assert(scene.economy.convert_button.text.contains("4 in reach"))
	await command(scene,mouse,KEY_F1)
	scene.advance(11000000)
	for id in [2,3,4,5]:
		assert(scene.actors.get_node(str(id)).get_meta("team") == 1, "Temple %d not taken" % id)
	for row in [[2,KEY_F1,"Archon"],[3,KEY_F1,"Dragon"],[4,KEY_F1,"Air Elemental"],[4,KEY_F2,"Fire Elemental"],
			[4,KEY_F3,"Earth Elemental"],[4,KEY_F4,"Water Elemental"],[5,KEY_F1,"Daemon"]]:
		var place = scene.actors.get_node(str(row[0])).position
		click(MOUSE_BUTTON_LEFT, at(place.x,place.z))
		assert(scene.economy.focus == row[0], "Cannot select temple %d" % row[0])
		var before = blue(scene,row[2]).size()
		await command(scene,mouse,row[1])
		assert(scene.sim.sites()[row[0]][1] == 1, "Not queued: " + row[2])
		scene.advance(50000000 if row[2] == "Dragon" else 17000000)
		assert(blue(scene,row[2]).size() == before+1, "No " + row[2])
		var unit = blue(scene,row[2]).back()
		assert(scene.actors.get_node(str(unit[0])).get_meta("role") == row[2])

func exercise_tower(scene,mouse):
	var data = JSON.parse_string(FileAccess.get_file_as_string("res://bin/scene.json"))
	data.erase("enemy_attack_tick")
	data.erase("fog")
	for row in data.entities + data.deposits + data.ground + data.ramps:
		for field in row:
			if row[field] is float:
				row[field] = int(row[field])
	data.version = 1
	data.trees100 = []
	data.erase("enemy_resources")
	data.resources = {"gold":350,"stone":249,"metal":20,"crystal":20}
	scene.reset()
	assert(scene.sim.reset(JSON.stringify(data)) == "")
	scene.advance(50000)
	var camera = root.get_camera_3d()
	click(MOUSE_BUTTON_LEFT,camera.unproject_position(Vector3(-3,1,1)))
	key(KEY_F9)
	assert(scene.economy.placing.is_empty() and scene.economy.status.text == "Need 350 gold and 250 stone")
	data.resources.stone = 250
	assert(scene.sim.reset(JSON.stringify(data)) == "")
	scene.advance(50000)
	await command(scene,mouse,KEY_F9)
	assert(scene.economy.placing == "tower")
	click(MOUSE_BUTTON_LEFT,camera.unproject_position(Vector3(2,0,0)))
	scene.advance(50000)
	assert(scene.sim.sites()[6][0] > 190 and scene.sim.economy().stone == 0)
	var tower = scene.actors.get_node("6")
	assert(tower.get_meta("kind") == "tower")
	assert(tower.scale.y < 0.3)
	scene.advance(15000000)
	assert(scene.sim.sites()[6][0] == 0 and is_equal_approx(tower.scale.y,1))
	# The Hero and the Peasant enter by right-click.
	var inside = [camera.unproject_position(Vector3(0,1,3)),camera.unproject_position(scene.actors.get_node("1").position+Vector3.UP)]
	for point in inside:
		click(MOUSE_BUTTON_LEFT,point)
		assert(scene.selected.size() == 1)
		click(MOUSE_BUTTON_RIGHT,camera.unproject_position(Vector3(2,1.5,0)))
		scene.advance(5000000)
		assert(scene.selected.is_empty())
	assert(scene.sim.crew(6).size() == 2 and not scene.actors.has_node("2"))
	click(MOUSE_BUTTON_LEFT,camera.unproject_position(Vector3(2,1.5,0)))
	assert(scene.economy.focus == 6)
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
	assert(scene.sim.crew(6).size() == 1 and scene.actors.has_node("2"))
	await command(scene,mouse,KEY_F1) # Unload all leads; each seat follows
	scene.advance(50000)
	assert(scene.sim.crew(6).is_empty() and scene.actors.has_node("1"))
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

func custom(scene,entities,deposits := [],trees := []):
	scene.reset()
	var data = {"version":1,"deposits":deposits,"entities":entities,
		"resources":{"gold":2000,"stone":2000,"metal":2000,"crystal":2000}}
	if not trees.is_empty():
		data["trees100"] = trees
	var problem = scene.sim.reset(JSON.stringify(data))
	assert(problem == "", str(problem))
	scene.economy.restart()
	scene.advance(50000)

func numbered(scene):
	return scene.economy.hotkeys.map(func(button): return button.get_meta("body","").get_slice("\n",0))

# T104: a mixed group lists every type's actions, grouped by type, F1 on;
# Tab turns the page past nine. One mage of the type casts: the closest to
# the cursor with the mana.
func exercise_mixed(scene,mouse):
	custom(scene,[
		{"id":1,"type":"unit","name":"Peasant","tick":1,"x":-6,"z":0},
		{"id":2,"type":"unit","name":"White Mage","tick":1,"x":-3,"z":0},
		{"id":3,"type":"unit","name":"Red Mage","tick":1,"x":0,"z":0},
		{"id":4,"type":"unit","name":"Red Mage","tick":1,"x":3,"z":0},
		{"id":5,"type":"unit","name":"Knight","tick":1,"x":6,"z":0,"team":2}])
	scene.select([1,2,3,4].map(func(id): return scene.actors.get_node(str(id))))
	scene.advance(50000)
	assert(numbered(scene) == ["Palace","Barracks","Smithy","Archery Range","Stables","Market","Cathedral","Library","Tower"])
	assert(scene.economy.page_button.visible and scene.economy.page_button.text.contains("1/2"))
	await command(scene,mouse,KEY_TAB)
	assert(numbered(scene) == ["Eyrie","Wall","Gate","Repair","Heal Group 15","Ring of Fire 30","Resist Fire 7"])
	# Without the Peasant both spell sets fit on one page.
	scene.select([2,3,4].map(func(id): return scene.actors.get_node(str(id))))
	scene.advance(50000)
	assert(numbered(scene) == ["Heal Group 15","Ring of Fire 30","Resist Fire 7"])
	assert(not scene.economy.page_button.visible)
	Input.warp_mouse(at(6,0,0))
	await command(scene,mouse,KEY_F2)
	assert(scene.economy.status.text == "Ring of Fire cast")
	assert(scene.sim.mana(4) < 40 and scene.sim.mana(3) == 40 and scene.sim.mana(2) == 40)

# T104: Shift + right-click, Shift + a spell key, Shift + right-click: the mage
# walks, casts where the first walk ends, then walks on. The Hero converts the
# same way.
func exercise_queue(scene,mouse):
	custom(scene,[
		{"id":1,"type":"unit","name":"Red Mage","tick":1,"x":0,"z":0},
		{"id":2,"type":"unit","name":"Knight","tick":1,"x":-9,"z":0,"team":2}])
	scene.select([scene.actors.get_node("1")])
	scene.advance(50000)
	shift_click(MOUSE_BUTTON_RIGHT,at(-6,0,0))
	await shifted(scene,mouse,KEY_F1)
	assert(scene.economy.status.text == "Ring of Fire next")
	shift_click(MOUSE_BUTTON_RIGHT,at(-6,6,0))
	scene.advance(500000)
	assert(scene.sim.mana(1) == 40)
	scene.advance(5000000)
	var knight = scene.sim.snapshot().filter(func(row): return row[0] == 2)[0]
	assert(scene.sim.mana(1) < 40 and knight[5] < knight[6])
	scene.advance(5000000)
	var mage = scene.actors.get_node("1").position
	assert(Vector2(mage.x,mage.z).distance_to(Vector2(-6,6)) < 1.0)
	custom(scene,[{"id":1,"type":"unit","name":"Hero","tick":1,"x":0,"z":0}],
		[{"kind":"gold","x":-20,"z":0,"level":1,"amount":500}])
	scene.select([scene.actors.get_node("1")])
	scene.advance(50000)
	shift_click(MOUSE_BUTTON_RIGHT,at(-15,0,0))
	await shifted(scene,mouse,KEY_F1)
	assert(scene.economy.status.text == "Convert there next", scene.economy.status.text)
	shift_click(MOUSE_BUTTON_RIGHT,at(-15,8,0))
	scene.advance(25000000)
	assert(scene.sim.deposits()[0][5] == 1)
	var hero = scene.actors.get_node("1").position
	assert(Vector2(hero.x,hero.z).distance_to(Vector2(-15,8)) < 1.0)

# T104: Peasants and the Hero repair a damaged building of their own, by the
# command (Shift queues it) or a right-click with Peasants. The bar hides when full.
func exercise_repair(scene,mouse):
	custom(scene,[
		{"id":1,"type":"unit","name":"Peasant","tick":1,"x":-4,"z":0},
		{"id":2,"type":"barracks","tick":1,"x":4,"z":0,"team":1},
		{"id":3,"type":"unit","name":"Knight","tick":1,"x":7,"z":0,"team":2,"damage":60}])
	assert(scene.sim.attack(3,2))
	scene.advance(3000000)
	assert(scene.sim.move_to(3,6000,0))
	scene.advance(50000)
	var bar = scene.actors.get_node("2/Health")
	assert(bar.visible and bar.value < bar.max_value)
	scene.select([scene.actors.get_node("1")])
	scene.advance(50000)
	await command(scene,mouse,KEY_TAB)
	assert(numbered(scene)[3] == "Repair") # After Eyrie, Wall and Gate (T114)
	await command(scene,mouse,KEY_F4)
	assert(scene.economy.targeting_repair)
	click(MOUSE_BUTTON_LEFT,at(4,0))
	assert(scene.economy.status.text == "Repairing  ·  Free" and scene.sim.repairing(1))
	var gold = scene.sim.economy().gold
	scene.advance(2000000)
	assert(bar.value > 0 and scene.sim.repairing(1))
	scene.sim.move_to(1,-400,0) # Called away: the right-click sends it back
	scene.advance(50000)
	assert(not scene.sim.repairing(1))
	click(MOUSE_BUTTON_RIGHT,at(4,0))
	assert(scene.sim.repairing(1))
	scene.advance(40000000)
	assert(bar.value == bar.max_value and not bar.visible and not scene.sim.repairing(1))
	assert(scene.sim.economy().gold == gold)

# T113: twelve Pikemen in one queue, one taken out by right-click on its slot
# or by Backspace; White, Red and Black Mage on repeat by Ctrl + their key or
# Ctrl + click come out W, R, B, W, R, B; repeat off stops after the one under way.
func exercise_production(scene,mouse):
	scene.reset()
	var data = {"version":1,"deposits":[],
		"resources":{"gold":20000,"stone":20000,"metal":20000,"crystal":20000},"entities":[
		{"id":1,"type":"unit","name":"Peasant","tick":1,"x":-14,"z":0},
		{"id":6,"type":"palace","tick":1,"x":-20,"z":0,"team":1}]}
	var problem = scene.sim.reset(JSON.stringify(data))
	assert(problem == "", str(problem))
	scene.economy.restart()
	scene.advance(50000)
	for level in 4:
		assert(scene.sim.upgrade(6))
		scene.advance(17000000)
	assert(scene.sim.level() == 5)
	var sites = {}
	for row in [["barracks",-200,-800],["library",-200,800]]:
		assert(scene.sim.build(1,row[0],row[1],row[2]), "Cannot build " + row[0])
		scene.advance(25000000)
		sites[row[0]] = scene.sim.snapshot().filter(func(e): return e[1] == row[0])[0][0]
		assert(scene.sim.sites()[sites[row[0]]][0] == 0, "Unfinished " + row[0])
		assert(scene.sim.rally(sites[row[0]],1500,row[2]))
	# Twelve Pikemen, no cap of five. Six slots show, a counter the rest.
	click(MOUSE_BUTTON_LEFT,at(-2,-8))
	assert(scene.economy.focus == sites.barracks)
	for i in 12:
		await command(scene,mouse,KEY_F1)
	assert(scene.sim.sites()[sites.barracks][1] == 12)
	var pike = scene.economy.recruits.barracks[0].button
	assert(pike.get_meta("body").begins_with("Pikeman  ×12"), pike.get_meta("body"))
	assert(scene.economy.dock.queue_row.is_visible_in_tree())
	assert(scene.economy.dock.queue_slots.all(func(slot): return slot.visible))
	assert(scene.economy.dock.queue_more.text == "+6")
	await process_frame
	var frame = scene.economy.dock.get_parent().get_global_rect().grow(1)
	for part in scene.economy.dock.queue_slots + [scene.economy.dock.queue_more,pike]:
		assert(frame.encloses(part.get_global_rect()), "Outside the panel: " + str(part.get_global_rect()))
	var metal = scene.sim.economy().metal
	if mouse:
		var slot = scene.economy.dock.queue_slots[2]
		await process_frame
		click(MOUSE_BUTTON_RIGHT,slot.get_global_rect().get_center())
	else:
		key(KEY_BACKSPACE)
	scene.advance(50000)
	assert(scene.sim.sites()[sites.barracks][1] == 11)
	assert(scene.sim.economy().metal == metal+40)
	assert(scene.economy.status.text.begins_with("Pikeman removed"), scene.economy.status.text)
	scene.advance(31000000)
	assert(blue(scene,"Pikeman").size() == 11)
	assert(not scene.economy.dock.queue_row.is_visible_in_tree())
	# White, Red and Black on repeat, in the order marked.
	click(MOUSE_BUTTON_LEFT,at(-2,8))
	assert(scene.economy.focus == sites.library)
	for code in [KEY_F1,KEY_F2,KEY_F3]:
		await with_ctrl(scene,mouse,code)
	assert(scene.economy.status.text == "Black Mage on repeat", scene.economy.status.text)
	assert(scene.sim.repeating(sites.library) == ["White Mage","Red Mage","Black Mage"])
	assert(scene.economy.recruits.library.all(func(row): return row.button.icon != null))
	assert(scene.economy.dock.cycle_text.is_visible_in_tree())
	assert(scene.economy.dock.cycle_text.text.contains("White Mage → Red Mage → Black Mage"))
	scene.advance(97000000)
	assert(mages(scene) == ["White Mage","Red Mage","Black Mage","White Mage","Red Mage","Black Mage"], str(mages(scene)))
	# Repeat off for all three: the White Mage under way is the last.
	for code in [KEY_F1,KEY_F2,KEY_F3]:
		await with_ctrl(scene,mouse,code)
	assert(scene.economy.status.text.begins_with("Black Mage off repeat"), scene.economy.status.text)
	assert(scene.sim.repeating(sites.library).is_empty() and scene.sim.sites()[sites.library][1] == 1)
	assert(scene.economy.recruits.library.all(func(row): return row.button.icon == null))
	scene.advance(34000000)
	assert(mages(scene).size() == 7 and mages(scene).back() == "White Mage")
	assert(scene.sim.sites()[sites.library][1] == 0)

# Blue mages in the order they were trained.
func mages(scene):
	var rows = scene.sim.snapshot().filter(func(row): return row[4] == 1 and row[7].ends_with("Mage"))
	rows.sort_custom(func(a, b): return a[0] < b[0])
	return rows.map(func(row): return row[7])

# A command with Ctrl held: its key with Ctrl, or a click on its button.
func with_ctrl(scene,mouse,code):
	if not mouse:
		for down in [true,false]:
			var event = InputEventKey.new()
			event.keycode = code
			event.ctrl_pressed = true
			event.pressed = down
			root.push_input(event,true)
		return
	hold_key(KEY_CTRL,true)
	await command(scene,mouse,code)
	hold_key(KEY_CTRL,false)

func hold_key(code, down):
	var event = InputEventKey.new()
	event.keycode = code
	event.pressed = down
	Input.parse_input_event(event)
	Input.flush_buffered_events()

func shift_click(button, point):
	for down in [true,false]:
		var event = InputEventMouseButton.new()
		event.button_index = button
		event.position = point
		event.pressed = down
		event.shift_pressed = true
		root.push_input(event,true)

# A command with Shift held: its key with Shift, or a click on its button.
func shifted(scene,mouse,code):
	if not mouse:
		for down in [true,false]:
			var event = InputEventKey.new()
			event.keycode = code
			event.shift_pressed = true
			event.pressed = down
			root.push_input(event,true)
		return
	hold_shift(true)
	scene.advance(50000) # The panel follows Shift at its next refresh
	await command(scene,mouse,code)
	hold_shift(false)

func hold_shift(down):
	var event = InputEventKey.new()
	event.keycode = KEY_SHIFT
	event.pressed = down
	Input.parse_input_event(event)
	Input.flush_buffered_events()

# Owner, T112: a third tower and more, by F9 and by the button, and a refused
# site says why, on the ghost and on the click.
func exercise_many_towers(scene,mouse):
	load_rich(scene,{"gold":5*350,"stone":5*250})
	var camera = root.get_camera_3d()
	click(MOUSE_BUTTON_LEFT,at(-3,1))
	assert(scene.selected.size() == 1 and scene.economy.builder() == 1)
	for x in [2,4,6,8]:
		await command(scene,mouse,KEY_F9)
		assert(scene.economy.placing == "tower")
		click(MOUSE_BUTTON_LEFT,camera.unproject_position(Vector3(x,0,-2)))
		assert(scene.economy.status.text == "Building tower", scene.economy.status.text)
		for i in 20:
			scene.advance(1000000)
	var towers = scene.sim.snapshot().filter(func(row): return row[1] == "tower" and row[4] == 1)
	assert(towers.size() == 4 and towers.all(func(row): return scene.sim.sites()[row[0]][0] == 0))
	# Refused: on a tower, on a mine, then for want of gold. Placement stays on.
	await command(scene,mouse,KEY_F9)
	scene.economy.preview(camera.unproject_position(Vector3(2.5,0,-1.5)))
	assert(scene.economy.ghost.material_override.albedo_color.r > 0.8)
	assert(scene.economy.status.text == "Cell occupied  ·  Choose another spot", scene.economy.status.text)
	scene.economy.preview(camera.unproject_position(Vector3(3,0,3)))
	assert(scene.economy.status.text.begins_with("Place tower"))
	click(MOUSE_BUTTON_LEFT,camera.unproject_position(Vector3(2.5,0,-1.5)))
	assert(scene.economy.status.text == "Cell occupied  ·  Choose another spot", scene.economy.status.text)
	click(MOUSE_BUTTON_LEFT,camera.unproject_position(Vector3(-6,0,0)))
	assert(scene.economy.status.text == "A mine is in the way  ·  Choose another spot", scene.economy.status.text)
	assert(scene.economy.placing == "tower")
	assert(scene.sim.build(1,"barracks",-400,-400))
	click(MOUSE_BUTTON_LEFT,camera.unproject_position(Vector3(3,0,3)))
	assert(scene.economy.status.text == "Not enough gold and stone  ·  Choose another spot", scene.economy.status.text)
	key(KEY_ESCAPE)
	# Other buildings and the wall give their reasons the same way.
	load_rich(scene)
	click(MOUSE_BUTTON_LEFT,at(-3,1))
	await command(scene,mouse,KEY_F2) # Barracks
	click(MOUSE_BUTTON_LEFT,camera.unproject_position(Vector3(-6,0,0)))
	assert(scene.economy.status.text == "A mine is in the way  ·  Choose another spot", scene.economy.status.text)
	key(KEY_ESCAPE)
	await command(scene,mouse,KEY_TAB)
	await command(scene,mouse,KEY_F2) # Wall
	for down in [true,false]:
		var event = InputEventMouseButton.new()
		event.button_index = MOUSE_BUTTON_LEFT
		event.position = camera.unproject_position(Vector3(-6,0,0))
		event.pressed = down
		root.push_input(event,true)
	assert(scene.economy.status.text == "A mine is in the way  ·  Choose another spot", scene.economy.status.text)
	key(KEY_ESCAPE)

# Owner, T114: a gate in a wall. A Peasant (Tab, F3) and the Hero (its page)
# build one over a wall section, by key and by button; the selected gate
# locks and unlocks on F1. Drawn closed, open while its units pass, locked.
# Trees close the rest of the row z = -9, so the wall is the only way.
func exercise_gate(scene,mouse):
	# A row of trees at z = -9 with eight wall sections (x -3 to 11) in it:
	# room for two four-cell gates (T118).
	var trees = []
	var walls = []
	for i in 108:
		var x = -5300 + 200*i
		if x < -300 or x > 1100:
			trees.append([x,-900])
	for i in 8:
		walls.append({"id":10+i,"type":"wall","tick":1,"x":-3+2*i,"z":-9,"team":1})
	custom(scene,[
		{"id":1,"type":"unit","name":"Peasant","tick":1,"x":-3,"z":1},
		{"id":2,"type":"unit","name":"Hero","tick":1,"x":3,"z":1},
		{"id":20,"type":"unit","name":"Knight","tick":1,"x":3,"z":-15,"team":2}] + walls,[],trees)
	var gates = []
	for builder in [1,2]:
		var x = 0 if builder == 1 else 8
		scene.select([scene.actors.get_node(str(builder))])
		scene.advance(50000)
		await command(scene,mouse,KEY_TAB)
		var slot = numbered(scene).find("Gate")
		assert(slot >= 0, str(numbered(scene)))
		await command(scene,mouse,KEY_F1+slot)
		assert(scene.economy.placing == "gate")
		# On free ground the ghost is four cells along x; R or its button turns it.
		scene.economy.preview(at(-10,-3,0))
		assert(scene.economy.ghost.scale.x == 8.0 and scene.economy.ghost.scale.z == 2.0, str(scene.economy.ghost.scale))
		await command(scene,mouse,KEY_R)
		scene.economy.preview(at(-10,-3,0))
		assert(scene.economy.ghost.scale.x == 2.0 and scene.economy.ghost.scale.z == 8.0, str(scene.economy.ghost.scale))
		# Over the own wall it turns back along the wall, and is green: the
		# gate replaces four sections.
		scene.economy.preview(at(x,-9,0))
		assert(scene.economy.ghost.scale.x == 8.0 and scene.economy.ghost.scale.z == 2.0, str(scene.economy.ghost.scale))
		var ghost = scene.economy.ghost.position
		assert(Vector2(ghost.x,ghost.z).is_equal_approx(Vector2(x,-9)), str(ghost))
		assert(scene.economy.ghost.material_override.albedo_color.g > 0.8, scene.economy.status.text)
		var known = scene.sim.sites().keys()
		click(MOUSE_BUTTON_LEFT,at(x,-9,0))
		assert(scene.economy.status.text == "Building gate", scene.economy.status.text)
		var fresh = scene.sim.sites().keys().filter(func(id): return id not in known)
		assert(fresh.size() == 1)
		gates.append(fresh[0])
		for i in 4:
			assert(not scene.sim.sites().has(10+i+(0 if builder == 1 else 4)))
		scene.advance(30000000)
		assert(scene.sim.sites()[fresh[0]][0] == 0)
		assert(scene.actors.get_node(str(fresh[0])).get_meta("kind") == "gate")
	assert(scene.sim.economy().gold == 2000-2*scene.economy.catalog.gate.price.gold)
	# Builders step back: a gate opens only while its own units are at it.
	assert(scene.sim.move_to(1,-300,100) and scene.sim.move_to(2,900,100))
	scene.advance(5000000)
	var gate = gates[0]
	var actor = scene.actors.get_node(str(gate))
	# In a wall along x the door spans x; it is shut while nobody passes.
	assert(scene.sim.gates()[gate][0] == "closed" and scene.sim.gates()[gate][1])
	assert(actor.get_node("Door").visible)
	# The enemy finds no way through.
	assert(not scene.sim.move_to(20,300,100))
	# Select the gate and lock it: F1 or its button.
	scene.select([])
	click(MOUSE_BUTTON_LEFT,at(0,-9))
	assert(scene.economy.focus == gate, str(scene.economy.focus))
	await command(scene,mouse,KEY_F1)
	assert(scene.sim.gates()[gate][0] == "locked" and scene.sim.gates()[gate][2])
	assert(scene.economy.status.text.begins_with("Gate locked"), scene.economy.status.text)
	assert(actor.get_node("Door").visible and actor.get_node("Bar").visible)
	# With the Hero's gate locked too, the Peasant has no way across.
	assert(scene.sim.move_to(1,300,-1300) and scene.sim.lock_gate(gates[1],true))
	assert(not scene.sim.move_to(1,300,-1300) and scene.sim.lock_gate(gates[1],false))
	await command(scene,mouse,KEY_F1)
	assert(scene.sim.gates()[gate][0] == "closed" and not scene.sim.gates()[gate][2])
	assert(not actor.get_node("Bar").visible)
	# Own units walk through; the door opens for them.
	assert(scene.sim.move_to(1,300,-1300))
	var opened = false
	for i in 300:
		scene.advance(100000)
		if scene.sim.gates()[gate][0] == "open":
			opened = opened or not actor.get_node("Door").visible
	assert(opened)
	assert(scene.sim.snapshot().filter(func(row): return row[0] == 1)[0][3] < -9)
	# A gate turned on free ground runs along z.
	scene.select([scene.actors.get_node("2")])
	scene.advance(50000)
	await command(scene,mouse,KEY_TAB)
	await command(scene,mouse,KEY_F1+numbered(scene).find("Gate"))
	await command(scene,mouse,KEY_R)
	var known = scene.sim.sites().keys()
	click(MOUSE_BUTTON_LEFT,at(4,4,0))
	assert(scene.economy.status.text == "Building gate", scene.economy.status.text)
	var turned = scene.sim.sites().keys().filter(func(id): return id not in known)
	assert(turned.size() == 1 and not scene.sim.gates()[turned[0]][1])
	scene.select([])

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
	assert(target.get_global_rect().end.x <= root.get_visible_rect().end.x, label + str(target.get_global_rect()))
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
