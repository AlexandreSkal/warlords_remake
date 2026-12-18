extends SceneTree

const Scenes = preload("res://test_scenes.gd")
const UI = preload("res://ui_helpers.gd")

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
		await exercise_orders(scene,mouse)
		await exercise_selection(scene,mouse)
		load_rich(scene,{"stone":120})
		click(MOUSE_BUTTON_LEFT,at(-3,1))
		await choose(scene,mouse,KEY_W,"Wall")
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
	assert(not scene.economy.commands.Convert.is_visible_in_tree())
	click(MOUSE_BUTTON_LEFT, camera.unproject_position(Vector3(0,1,3)))
	assert(scene.economy.commands.Convert.tooltip_text.contains("4 in reach"))
	await command(scene,mouse,KEY_C,true) # Ctrl+C converts
	scene.advance(3000000)
	assert(scene.economy.commands.Convert.disabled and scene.economy.commands.Convert.tooltip_text.contains("%"))
	scene.advance(7000000)
	for i in 4:
		assert(scene.sim.deposits()[i][5] == 1)
		assert(scene.economy.deposits[i].get_node("Banner").visible)
	assert(scene.economy.commands.Convert.disabled)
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
	assert(scene.economy.commands.Build.is_visible_in_tree())
	await command(scene,mouse,KEY_B)
	assert(scene.economy.dialog.visible and entry_named(scene,"Palace").cost == "Cost: 100 gold + 100 stone")
	await command(scene,mouse,KEY_P)
	assert(scene.economy.placing == "palace" and not scene.economy.dialog.visible)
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
	await command(scene,mouse,KEY_C,true)
	scene.advance(1000000)
	key(KEY_K)
	key(KEY_P)
	assert(scene.sim.sites()[6][1] == 0 and scene.economy.dialog.card(KEY_P).disabled)
	key(KEY_ESCAPE)
	assert(not scene.economy.dialog.visible and not scene.menu.visible)
	scene.advance(20000000)
	for i in 4:
		assert(scene.sim.deposits()[i][5] == 1)
	load_rich(scene,{"gold":99},true)
	click(MOUSE_BUTTON_LEFT,at(-3,1))
	key(KEY_B)
	key(KEY_B)
	assert(scene.economy.placing.is_empty() and scene.economy.status.text == "Need 100 gold and 100 stone")
	key(KEY_ESCAPE)
	load_rich(scene,{"gold":130,"stone":100,"metal":40,"crystal":0},true)
	click(MOUSE_BUTTON_LEFT, at(-3,1))
	await choose(scene,mouse,KEY_B,"Barracks")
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
	key(KEY_K)
	assert(entry_named(scene,"Squire").requires == "Archery Range" and scene.economy.dialog.card(KEY_S).disabled)
	key(KEY_S)
	assert(scene.sim.sites()[8][1] == 0 and scene.economy.status.text == "Squire requires Archery Range")
	await choose(scene,mouse,KEY_K,"Pikeman")
	assert(scene.sim.sites()[8][1] == 1 and scene.sim.economy().metal == 0)
	key(KEY_P)
	assert(scene.sim.sites()[8][1] == 1 and scene.economy.status.text == "Need 40 metal")
	key(KEY_ESCAPE)
	click(MOUSE_BUTTON_LEFT, at(-6,-4))
	assert(scene.economy.focus == 6)
	await choose(scene,mouse,KEY_K,"Peasant")
	assert(scene.economy.dialog.entries.map(func(row): return row.name) == ["Peasant","Palace Guard"])
	assert(scene.sim.sites()[6][1] == 1)
	key(KEY_ESCAPE)
	scene.advance(3500000)
	assert(blue(scene,"Pikeman").size() == 1 and blue(scene,"Peasant").size() == 2)
	# Soldiers cannot build.
	var recruit = scene.actors.get_node(str(blue(scene,"Pikeman")[0][0]))
	click(MOUSE_BUTTON_LEFT, root.get_camera_3d().unproject_position(recruit.position + Vector3.UP))
	assert(scene.selected == [recruit] and not scene.economy.commands.Build.visible)
	key(KEY_B)
	assert(scene.economy.placing.is_empty() and not scene.economy.dialog.visible)
	scene.reset()
	scene.advance(50000)
	assert(scene.sim.sites().size() == 4 and scene.sim.economy().gold == 300) # Temples only
	assert(not scene.actors.has_node("6") and not scene.actors.has_node("9"))

# Every building, Palace level and recruit of the Human base, in tier order.
func exercise_base(scene,mouse):
	load_rich(scene)
	click(MOUSE_BUTTON_LEFT, at(-3,1))
	key(KEY_B)
	# B: Palace p, Barracks b, Smithy s, Archery Range a, Stables t, Market m,
	# Cathedral c, Library l, Eyrie e. W: Tower t, Wall w, Gate g.
	assert(scene.economy.dialog.entries.map(func(row): return OS.get_keycode_string(row.key)) == ["P","B","S","A","T","M","C","L","E"])
	for letter in [KEY_A,KEY_T,KEY_M,KEY_C,KEY_L]:
		assert(scene.economy.dialog.card(letter).disabled)
	key(KEY_T)
	assert(scene.economy.placing.is_empty() and scene.economy.status.text == "Stables requires Palace Lv 2")
	key(KEY_ESCAPE)
	var sites = {}
	# The Palace comes first: the match starts without one (T102); U upgrades it.
	# Sites lie on the grid (T106) clear of the mines, trees and each other.
	var plan = [["palace",KEY_B,-6,-4],["barracks",KEY_B,8,-2],["smithy",KEY_B,14,-2],["",KEY_U],
		["archery range",KEY_B,-12,-2],["stables",KEY_B,-2,-8],["market",KEY_B,14,-8],["",KEY_U],
		["cathedral",KEY_B,9,1],["",KEY_U],["library",KEY_B,-6,4],["",KEY_U],["tower",KEY_W,11,-9],["eyrie",KEY_B,-8,8]]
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
		await choose(scene,mouse,step[1],step[0].capitalize())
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
		await command(scene,mouse,KEY_U)
		scene.advance(16500000)
		assert(scene.sim.sites()[sites.eyrie][3] == target_level)
	# K, then the unit's letter, as WBC2's Armory: Pikeman (p).
	for row in [["barracks",KEY_P,"Pikeman"],["barracks",KEY_S,"Squire"],["smithy",KEY_C,"Catapult"],
			["stables",KEY_M,"Mercenary"],["stables",KEY_K,"Knight"],["stables",KEY_L,"Knight Lord"],
			["library",KEY_W,"White Mage"],["library",KEY_R,"Red Mage"],["library",KEY_B,"Black Mage"],
			["eyrie",KEY_E,"Eagle"],["eyrie",KEY_P,"Pegasus"],["eyrie",KEY_D,"Dragon"],["cathedral",KEY_S,"Sirian"]]:
		var place = scene.actors.get_node(str(sites[row[0]])).position
		click(MOUSE_BUTTON_LEFT, at(place.x,place.z))
		assert(scene.economy.focus == sites[row[0]], "Cannot select " + row[0])
		var before = blue(scene,row[2]).size()
		await command(scene,mouse,KEY_K)
		assert(entry_named(scene,row[2]).key == row[1], row[2])
		await command(scene,mouse,row[1])
		key(KEY_ESCAPE)
		assert(scene.sim.sites()[sites[row[0]]][1] == 1)
		scene.advance(82000000 if row[2] in ["Sirian","Dragon"] else 28000000)
		assert(blue(scene,row[2]).size() == before+1, "No " + row[2])
		var unit = blue(scene,row[2]).back()
		assert(scene.actors.get_node(str(unit[0])).get_meta("role") == row[2])
		if row[0] == "eyrie":
			assert(scene.actors.get_node(str(unit[0])).position.y > 2)
		assert(scene.sim.move_to(unit[0],-1500,roundi(100*unit[3])) or true)
	click(MOUSE_BUTTON_LEFT, at(9,1))
	key(KEY_K)
	key(KEY_S)
	assert(scene.economy.status.text == "Only one Sirian")
	key(KEY_ESCAPE)
	await exercise_research(scene,mouse,sites)

# Every research by its button or key. Slots shift as research is learned.
func exercise_research(scene,mouse,sites):
	# Research cards follow the units in the K dialog, each with its own letter.
	var plan = [["palace","PPGU"],["palace","PRGU"],
		["smithy","PAR0"],["smithy","PWE0"],["smithy","PWE1"],["smithy","PAR1"],
		["stables","PWAR"],
		["archery range","PFLA"],["archery range","PBOW"],["archery range","PFLE"],
		["market","PIB0"],["market","PTRA"],["market","PIB1"],["market","PIB2"],
		["cathedral","PKNI"],["cathedral","PHOC"],["cathedral","PPAL"]]
	for step in plan:
		step = [step[0],0,step[1]]
		var place = scene.actors.get_node(str(sites[step[0]])).position
		click(MOUSE_BUTTON_LEFT, at(place.x,place.z))
		assert(scene.economy.focus == sites[step[0]], "Cannot select " + step[0])
		await choose(scene,mouse,KEY_K,step[2])
		key(KEY_ESCAPE)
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
		key(KEY_K)
		assert(scene.economy.dialog.entries.all(func(row): return row.kind == "recruit"))
		key(KEY_ESCAPE)

func exercise_trade(scene,mouse):
	scene.advance(50000)
	# N chooses the pair, M sells.
	assert(scene.economy.commands.Pair.is_visible_in_tree() and scene.economy.commands.Pair.tooltip_text.contains("Gold → Metal"))
	for pair in ["Gold → Stone","Gold → Crystal","Metal → Gold"]:
		await command(scene,mouse,KEY_N)
		assert(scene.economy.commands.Pair.tooltip_text.contains(pair))
	var metal = scene.sim.economy().metal
	await command(scene,mouse,KEY_M)
	assert(metal - scene.sim.economy().metal == 100)
	assert(scene.economy.status.text.begins_with("Sold 100 metal"))
	if not mouse:
		for down in [true,false]:
			var event = InputEventKey.new()
			event.keycode = KEY_M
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
	await choose(scene,mouse,KEY_S,"Heal Group")
	assert(scene.economy.status.text.begins_with("No one hurt"))
	assert(scene.sim.move_group([1,2],0,-3000))
	assert(scene.sim.attack(3,2))
	for i in 100:
		if scene.sim.snapshot().any(func(row): return row[0] == 2 and row[5] < row[6]):
			break
		scene.advance(50000)
	assert(scene.sim.snapshot().any(func(row): return row[0] == 2 and row[5] < row[6]))
	await choose(scene,mouse,KEY_S,"Heal Group")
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
	# S opens the spells: Ring of Fire (r), Resist Fire (f), Hand of Ice (h), Drain Mana (d).
	for row in [[1,KEY_R,"Ring of Fire"],[1,KEY_F,"Resist Fire"],[2,KEY_H,"Hand of Ice"],[2,KEY_D,"Drain Mana"]]:
		scene.select([scene.actors.get_node(str(row[0]))])
		scene.advance(50000)
		var mana = scene.sim.mana(row[0])
		await command(scene,mouse,KEY_S)
		assert(entry_named(scene,row[2]).key == row[1], row[2])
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
	assert(scene.economy.commands.Convert.tooltip_text.contains("1 in reach"))
	await command(scene,mouse,KEY_C,true)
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
	assert(scene.economy.commands.Convert.tooltip_text.contains("4 in reach"))
	await command(scene,mouse,KEY_C,true)
	scene.advance(11000000)
	for id in [2,3,4,5]:
		assert(scene.actors.get_node(str(id)).get_meta("team") == 1, "Temple %d not taken" % id)
	for row in [[2,KEY_A,"Archon"],[3,KEY_D,"Dragon"],[4,KEY_A,"Air Elemental"],[4,KEY_F,"Fire Elemental"],
			[4,KEY_E,"Earth Elemental"],[4,KEY_W,"Water Elemental"],[5,KEY_D,"Daemon"]]:
		var place = scene.actors.get_node(str(row[0])).position
		click(MOUSE_BUTTON_LEFT, at(place.x,place.z))
		assert(scene.economy.focus == row[0], "Cannot select temple %d" % row[0])
		var before = blue(scene,row[2]).size()
		await command(scene,mouse,KEY_K)
		assert(entry_named(scene,row[2]).key == row[1], row[2])
		await command(scene,mouse,row[1])
		key(KEY_ESCAPE)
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
	key(KEY_W)
	key(KEY_T)
	assert(scene.economy.placing.is_empty() and scene.economy.status.text == "Need 350 gold and 250 stone")
	key(KEY_ESCAPE)
	data.resources.stone = 250
	assert(scene.sim.reset(JSON.stringify(data)) == "")
	scene.advance(50000)
	await choose(scene,mouse,KEY_W,"Tower")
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
	assert(scene.economy.panel.details.text.contains("Combat 22"))
	assert(scene.economy.panel.details.text.contains("2/4"))
	assert(not scene.economy.commands.Produce.visible and scene.economy.commands.Unload.visible)
	# A single unit leaves from its own button, the rest with the command.
	var seat = scene.economy.panel.seats[0]
	assert(seat.visible and seat.text.contains("Hero") and not scene.economy.panel.seats[2].visible)
	if mouse:
		await process_frame
		await process_frame
		click(MOUSE_BUTTON_LEFT,UI.centre(seat))
	else:
		seat.pressed.emit()
	scene.advance(50000)
	assert(scene.sim.crew(6).size() == 1 and scene.actors.has_node("2"))
	await command(scene,mouse,KEY_X) # Unload all
	scene.advance(50000)
	assert(scene.sim.crew(6).is_empty() and scene.actors.has_node("1"))
	assert(not scene.economy.commands.Unload.visible)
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

# The command buttons shown, in grid order.
func shown(scene):
	return scene.economy.grid.get_children().filter(func(button): return button.visible).map(func(button): return str(button.name))

# T104, T120: a mixed group shows every type's commands; S lists the spells of
# every mage type. One mage of the type casts: the closest to the cursor with the mana.
func exercise_mixed(scene,mouse):
	custom(scene,[
		{"id":1,"type":"unit","name":"Peasant","tick":1,"x":-6,"z":0},
		{"id":2,"type":"unit","name":"White Mage","tick":1,"x":-3,"z":0},
		{"id":3,"type":"unit","name":"Red Mage","tick":1,"x":0,"z":0},
		{"id":4,"type":"unit","name":"Red Mage","tick":1,"x":3,"z":0},
		{"id":5,"type":"unit","name":"Knight","tick":1,"x":6,"z":0,"team":2}])
	scene.select([1,2,3,4].map(func(id): return scene.actors.get_node(str(id))))
	scene.advance(50000)
	assert(shown(scene) == ["Attack","Guard","Patrol","Formation","Build","Walls","Repair","Spells","Mine"], str(shown(scene)))
	await command(scene,mouse,KEY_S)
	assert(scene.economy.dialog.entries.map(func(row): return row.name) == ["Heal Group","Ring of Fire","Resist Fire"])
	key(KEY_ESCAPE)
	scene.select([2,3,4].map(func(id): return scene.actors.get_node(str(id))))
	scene.advance(50000)
	assert(shown(scene) == ["Attack","Guard","Patrol","Formation","Spells","Mine"], str(shown(scene)))
	Input.warp_mouse(at(6,0,0))
	await choose(scene,mouse,KEY_S,"Ring of Fire")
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
	await command(scene,mouse,KEY_S)
	await shifted(scene,mouse,KEY_R)
	assert(scene.economy.status.text == "Ring of Fire next", scene.economy.status.text)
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
	await shifted(scene,mouse,KEY_C,true)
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
	await command(scene,mouse,KEY_E)
	assert(scene.economy.targeting == "repair")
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
	await command(scene,mouse,KEY_K)
	for i in 12:
		await command(scene,mouse,KEY_P)
	assert(scene.sim.sites()[sites.barracks][1] == 12)
	assert(entry_named(scene,"Pikeman").badge.contains("×12"), str(entry_named(scene,"Pikeman")))
	var panel = scene.economy.panel
	assert(panel.queue_box.is_visible_in_tree())
	assert(panel.queue_slots.all(func(slot): return slot.visible))
	assert(panel.queue_more.text == "+6")
	await process_frame
	var frame = UI.Style.screen_rect(panel).grow(1)
	for part in panel.queue_slots + [panel.queue_more,panel.continuous]:
		assert(frame.encloses(UI.Style.screen_rect(part)), "Outside the panel: " + str(UI.Style.screen_rect(part)))
	var metal = scene.sim.economy().metal
	if mouse:
		var slot = panel.queue_slots[2]
		await process_frame
		click(MOUSE_BUTTON_RIGHT,UI.centre(slot))
	else:
		key(KEY_BACKSPACE)
	scene.advance(50000)
	assert(scene.sim.sites()[sites.barracks][1] == 11)
	assert(scene.sim.economy().metal == metal+40)
	assert(scene.economy.status.text.begins_with("Pikeman removed"), scene.economy.status.text)
	scene.advance(31000000)
	assert(blue(scene,"Pikeman").size() == 11)
	assert(not panel.queue_slots[0].is_visible_in_tree() and panel.progress.text == "--")
	# Continuous Production (O or the box): the types in the queue go on
	# repeat, and so does each type queued while it is on.
	await command(scene,mouse,KEY_P)
	await command(scene,mouse,KEY_O)
	assert(scene.sim.repeating(sites.barracks) == ["Pikeman"] and panel.continuous.button_pressed)
	assert(scene.economy.status.text == "Continuous Production on")
	scene.advance(20000000)
	assert(blue(scene,"Pikeman").size() >= 13, str(blue(scene,"Pikeman").size()))
	await command(scene,mouse,KEY_O)
	assert(scene.sim.repeating(sites.barracks).is_empty() and not panel.continuous.button_pressed)
	scene.advance(40000000)
	var pikemen = blue(scene,"Pikeman").size()
	scene.advance(20000000)
	assert(blue(scene,"Pikeman").size() == pikemen)
	key(KEY_ESCAPE)
	# White, Red and Black on repeat, in the order marked: Ctrl with the letter or the click.
	click(MOUSE_BUTTON_LEFT,at(-2,8))
	assert(scene.economy.focus == sites.library)
	await command(scene,mouse,KEY_K)
	for code in [KEY_W,KEY_R,KEY_B]:
		await with_ctrl(scene,mouse,code)
	assert(scene.economy.status.text == "Black Mage on repeat", scene.economy.status.text)
	assert(scene.sim.repeating(sites.library) == ["White Mage","Red Mage","Black Mage"])
	assert(scene.economy.dialog.entries.all(func(row): return row.badge.contains("∞")))
	assert(panel.cycle_text.is_visible_in_tree() and panel.continuous.button_pressed)
	assert(panel.cycle_text.text.contains("White Mage → Red Mage → Black Mage"))
	scene.advance(97000000)
	assert(mages(scene) == ["White Mage","Red Mage","Black Mage","White Mage","Red Mage","Black Mage"], str(mages(scene)))
	# Repeat off for all three: the White Mage under way is the last.
	await command(scene,mouse,KEY_K)
	for code in [KEY_W,KEY_R,KEY_B]:
		await with_ctrl(scene,mouse,code)
	assert(scene.economy.status.text.begins_with("Black Mage off repeat"), scene.economy.status.text)
	assert(scene.sim.repeating(sites.library).is_empty() and scene.sim.sites()[sites.library][1] == 1)
	assert(scene.economy.dialog.entries.all(func(row): return not row.badge.contains("∞")))
	key(KEY_ESCAPE)
	scene.advance(34000000)
	assert(mages(scene).size() == 7 and mages(scene).back() == "White Mage")
	assert(scene.sim.sites()[sites.library][1] == 0)

# Blue mages in the order they were trained.
func mages(scene):
	var rows = scene.sim.snapshot().filter(func(row): return row[4] == 1 and row[7].ends_with("Mage"))
	rows.sort_custom(func(a, b): return a[0] < b[0])
	return rows.map(func(row): return row[7])

# A card with Ctrl held: its letter with Ctrl, or a click on it.
func with_ctrl(scene,mouse,code):
	if not mouse:
		key(code,true)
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
func shifted(scene,mouse,code,ctrl := false):
	if not mouse:
		key(code,ctrl,true)
		return
	hold_shift(true)
	scene.advance(50000) # The panel follows Shift at its next refresh
	await command(scene,mouse,code,ctrl)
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
		await choose(scene,mouse,KEY_W,"Tower")
		assert(scene.economy.placing == "tower")
		click(MOUSE_BUTTON_LEFT,camera.unproject_position(Vector3(x,0,-2)))
		assert(scene.economy.status.text == "Building tower", scene.economy.status.text)
		for i in 20:
			scene.advance(1000000)
	var towers = scene.sim.snapshot().filter(func(row): return row[1] == "tower" and row[4] == 1)
	assert(towers.size() == 4 and towers.all(func(row): return scene.sim.sites()[row[0]][0] == 0))
	# Refused: on a tower, on a mine, then for want of gold. Placement stays on.
	await choose(scene,mouse,KEY_W,"Tower")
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
	await choose(scene,mouse,KEY_B,"Barracks")
	click(MOUSE_BUTTON_LEFT,camera.unproject_position(Vector3(-6,0,0)))
	assert(scene.economy.status.text == "A mine is in the way  ·  Choose another spot", scene.economy.status.text)
	key(KEY_ESCAPE)
	await choose(scene,mouse,KEY_W,"Wall")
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
		await choose(scene,mouse,KEY_W,"Gate")
		assert(scene.economy.placing == "gate")
		assert(shown(scene) == ["Turn","Cancel"])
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
	# Select the gate and lock it: L or its button.
	scene.select([])
	click(MOUSE_BUTTON_LEFT,at(0,-9))
	assert(scene.economy.focus == gate, str(scene.economy.focus))
	await command(scene,mouse,KEY_L)
	assert(scene.sim.gates()[gate][0] == "locked" and scene.sim.gates()[gate][2])
	assert(scene.economy.status.text.begins_with("Gate locked"), scene.economy.status.text)
	assert(actor.get_node("Door").visible and actor.get_node("Bar").visible)
	# With the Hero's gate locked too, the Peasant has no way across.
	assert(scene.sim.move_to(1,300,-1300) and scene.sim.lock_gate(gates[1],true))
	assert(not scene.sim.move_to(1,300,-1300) and scene.sim.lock_gate(gates[1],false))
	await command(scene,mouse,KEY_L)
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
	await choose(scene,mouse,KEY_W,"Gate")
	await command(scene,mouse,KEY_R)
	var known = scene.sim.sites().keys()
	click(MOUSE_BUTTON_LEFT,at(4,4,0))
	assert(scene.economy.status.text == "Building gate", scene.economy.status.text)
	var turned = scene.sim.sites().keys().filter(func(id): return id not in known)
	assert(turned.size() == 1 and not scene.sim.gates()[turned[0]][1])
	scene.select([])

# Opens a dialog by its key or button, then picks the card named so by its
# letter or a click on it.
func choose(scene,mouse,opener,name):
	await command(scene,mouse,opener)
	assert(scene.economy.dialog.visible, "No dialog: " + scene.economy.status.text)
	await command(scene,mouse,entry_named(scene,name).key)

func entry_named(scene,name):
	var rows = scene.economy.dialog.entries.filter(func(row): return row.name == name or row.id == name)
	assert(rows.size() == 1, "No card %s in %s" % [name, scene.economy.dialog.entries.map(func(row): return row.name)])
	return rows[0]

# A key, or a click on the button, card or control that stands for it.
func command(scene,mouse,code,ctrl := false):
	if not mouse:
		key(code,ctrl)
		return
	# Wait for the buttons and cards to finish layout.
	await process_frame
	await process_frame
	var label = ("Ctrl+" if ctrl else "") + OS.get_keycode_string(code)
	var target = UI.control_for(scene.economy,code,ctrl)
	assert(target != null and target.is_visible_in_tree(), "No visible control for " + label)
	assert(not (target is BaseButton and target.disabled), "Disabled: " + label)
	var point = UI.centre(target)
	assert(root.get_visible_rect().has_point(point), label + str(point))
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

func key(code, ctrl := false, shift := false):
	UI.key_with(root,code,ctrl,shift)

# T120: A attack, G guard, P patrol, F formation, V and D stances (the gems)
# and Ctrl+D destroy, each by its key and by its button.
func exercise_orders(scene,mouse):
	custom(scene,[
		{"id":1,"type":"unit","name":"Knight","tick":1,"x":0,"z":0},
		{"id":2,"type":"unit","name":"Knight","tick":1,"x":0,"z":2},
		{"id":3,"type":"unit","name":"Hero","tick":1,"x":-4,"z":4},
		{"id":4,"type":"barracks","tick":1,"x":-10,"z":-6,"team":1},
		{"id":5,"type":"unit","name":"Pikeman","tick":1,"x":6,"z":0,"team":2,"hp":9000,"damage":1}])
	var economy = scene.economy
	scene.select([1,2].map(func(id): return scene.actors.get_node(str(id))))
	scene.advance(50000)
	assert(shown(scene) == ["Attack","Guard","Patrol","Formation","Mine"], str(shown(scene)))
	# Formation: Line, then Column, then Line.
	await command(scene,mouse,KEY_F)
	assert(economy.column and economy.status.text.begins_with("Column"))
	await command(scene,mouse,KEY_F)
	assert(not economy.column)
	# Stances: the red gem (V) and the blue gem (D).
	await command(scene,mouse,KEY_V)
	assert(scene.sim.aggressive(1) and scene.sim.aggressive(2) and economy.aggressive_gem.button_pressed)
	await command(scene,mouse,KEY_D)
	assert(not scene.sim.aggressive(1) and economy.defensive_gem.button_pressed and not economy.aggressive_gem.button_pressed)
	# Attack: the next left click on an enemy.
	await command(scene,mouse,KEY_A)
	assert(economy.targeting == "attack" and shown(scene) == ["Cancel"])
	var hp = scene.actors.get_node("5/Health").value
	click(MOUSE_BUTTON_LEFT,root.get_camera_3d().unproject_position(scene.actors.get_node("5").position + Vector3.UP))
	assert(economy.status.text == "Attacking" and economy.targeting == "", economy.status.text)
	scene.advance(4000000)
	assert(scene.actors.get_node("5/Health").value < hp)
	# Guard: go to the place and hold it, Defensive.
	scene.sim.stance(1,true)
	scene.select([scene.actors.get_node("1")])
	scene.advance(50000)
	await command(scene,mouse,KEY_G)
	click(MOUSE_BUTTON_LEFT,at(-4,-2,0))
	assert(economy.status.text == "Guarding that place" and not scene.sim.aggressive(1), economy.status.text)
	scene.advance(6000000)
	var knight = scene.actors.get_node("1").position
	assert(Vector2(knight.x,knight.z).distance_to(Vector2(-4,-2)) < 1.0, str(knight))
	# Patrol: back and forth between here and the place clicked.
	await command(scene,mouse,KEY_P)
	click(MOUSE_BUTTON_LEFT,at(-4,6,0))
	assert(economy.status.text == "Patrolling", economy.status.text)
	assert(scene.sim.waypoints(1).size() == 2)
	scene.advance(8000000)
	assert(scene.sim.waypoints(1).size() == 2) # Still on its round
	# Right-click while aiming cancels.
	await command(scene,mouse,KEY_A)
	click(MOUSE_BUTTON_RIGHT,at(0,0,0))
	assert(economy.targeting == "" and economy.status.text == "Attack cancelled")
	# Destroy: never the Hero; a unit; a building of yours.
	scene.select([scene.actors.get_node("3")])
	scene.advance(50000)
	assert(not economy.panel.destroy_button.visible)
	key(KEY_D,true)
	assert(economy.status.text == "The Hero cannot be destroyed" and scene.actors.has_node("3"))
	scene.select([scene.actors.get_node("2")])
	scene.advance(50000)
	await command(scene,mouse,KEY_D,true)
	scene.advance(50000)
	assert(not scene.actors.has_node("2") and economy.status.text == "Destroyed 1")
	scene.select([])
	economy.focus_site(4)
	scene.advance(50000)
	await command(scene,mouse,KEY_D,true)
	scene.advance(50000)
	assert(not scene.sim.sites().has(4) and not scene.actors.has_node("4"))

func looking_at(scene):
	return scene.economy.ground(root.get_visible_rect().size / 2)

# T120: the hero portrait (H), the selection panel's states, Tab to the next
# production building and Space through the messages.
func exercise_selection(scene,mouse):
	load_rich(scene,{},true)
	var economy = scene.economy
	var panel = economy.panel
	# H or the portrait selects the Hero; again centres it.
	scene.select([scene.actors.get_node("1")])
	scene.camera.position = scene.home + Vector3(20,0,10)
	await command(scene,mouse,KEY_H)
	assert(scene.selected == [scene.actors.get_node("2")])
	assert(panel.state == "unit" and panel.heading.text == "Hero")
	assert(panel.stat_values.Combat.text == "10" and panel.stat_values.Hits.text == "300 / 300")
	assert(panel.stat_values.Range.text == "-" and panel.stat_values.Speed.text == "13")
	await command(scene,mouse,KEY_H)
	assert(looking_at(scene).distance_to(Vector3(0,0,3)) < 0.1, str(looking_at(scene)))
	# A group shows a portrait per unit; one click keeps only that unit.
	scene.select([1,2].map(func(id): return scene.actors.get_node(str(id))))
	scene.advance(50000)
	await process_frame
	assert(panel.state == "group" and panel.portraits[1].visible and not panel.portraits[2].visible)
	var only = panel.portraits[0].get_meta("id")
	click(MOUSE_BUTTON_LEFT,UI.centre(panel.portraits[0]))
	assert(scene.selected.size() == 1 and int(str(scene.selected[0].name)) == only)
	# Tab: the next of your buildings that trains units, centred.
	assert(scene.sim.build(1,"barracks",800,-200))
	for i in 90: # Frame by frame, so the message bar sees it finish
		scene.advance(100000)
	var barracks = scene.sim.sites().keys().filter(func(id): return scene.actors.has_node(str(id)) and scene.actors.get_node(str(id)).get_meta("kind") == "barracks")[0]
	scene.select([])
	await command(scene,mouse,KEY_TAB)
	assert(economy.focus == 6 and looking_at(scene).distance_to(Vector3(-6,0,-6)) < 0.5, str(looking_at(scene)))
	assert(panel.state == "building" and panel.heading.text.begins_with("Palace"))
	await command(scene,mouse,KEY_TAB)
	assert(economy.focus == barracks)
	await command(scene,mouse,KEY_TAB)
	assert(economy.focus == 6)
	# Messages: the Hero takes the four mines; Space goes to the newest, then older ones.
	scene.select([scene.actors.get_node("2")])
	key(KEY_C,true)
	scene.advance(12000000)
	var taken = economy.messages.entries.filter(func(entry): return entry.text.ends_with("mine taken"))
	assert(taken.size() == 4, str(economy.messages.entries))
	assert(economy.messages.entries.any(func(entry): return entry.text == "Barracks complete"))
	var newest = economy.messages.entries.back()
	await command(scene,mouse,KEY_SPACE)
	assert(looking_at(scene).distance_to(Vector3(newest.place.x,0,newest.place.z)) < 0.5)
	var count = economy.messages.entries.size()
	assert(economy.message_text.text.contains("(1 of %d)" % count), economy.message_text.text)
	await command(scene,mouse,KEY_SPACE)
	assert(economy.message_text.text.contains("(2 of %d)" % count), economy.message_text.text)
	var older = economy.messages.entries[count-2]
	assert(looking_at(scene).distance_to(Vector3(older.place.x,0,older.place.z)) < 0.5)
