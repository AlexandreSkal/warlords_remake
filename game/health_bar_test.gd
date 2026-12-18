extends SceneTree

# T103: floating health bars show only while something is hurt, and a
# right-click on an enemy mine is an attack order.

var scene

func _initialize():
	root.content_scale_size = Vector2i(960,540)
	root.content_scale_mode = Window.CONTENT_SCALE_MODE_VIEWPORT
	scene = load("res://main.tscn").instantiate()
	root.add_child(scene)
	await process_frame
	scene.set_process(false)
	bars_follow_damage_and_healing()
	right_click_attacks_an_enemy_mine()
	quit()

func bar(id):
	return scene.actors.get_node(str(id) + "/Health")

func hp(id):
	return scene.sim.snapshot().filter(func(row): return row[0] == id)[0][5]

func bars_follow_damage_and_healing():
	scene.reset()
	var data = {"version":1,"deposits":[{"kind":"gold","x":-10,"z":0,"amount":1000,"team":2}],"entities":[
		{"id":1,"type":"unit","name":"White Mage","tick":1,"x":-1,"z":0},
		{"id":2,"type":"unit","name":"Knight","tick":1,"x":0,"z":0,"damage":1},
		{"id":3,"type":"unit","name":"Pikeman","tick":1,"x":3,"z":0,"team":2,"damage":40},
		{"id":4,"type":"palace","tick":1,"x":20,"z":0,"team":2},
		{"id":5,"type":"barracks","tick":1,"x":-6,"z":8,"team":1},
		{"id":6,"type":"celestial temple","tick":1,"x":-20,"z":-10,"team":0}]}
	var problem = scene.sim.reset(JSON.stringify(data))
	assert(problem == "", str(problem))
	scene.economy.restart()
	scene.advance(50000)
	# Full health: no bar over units, buildings, temples or mines.
	for id in [1,2,3,4,5,6]:
		assert(not bar(id).visible, "Bar shown at full health: %d" % id)
	var mine = scene.economy.deposits[0]
	assert(mine.visible and not mine.get_node("Health").visible)
	# The first hit shows the Knight's bar; the unhurt Mage's stays hidden.
	assert(scene.sim.attack(3,2))
	for i in 100:
		if hp(2) < bar(2).max_value:
			break
		scene.advance(50000)
	assert(bar(2).visible and not bar(1).visible)
	# The selection panel always shows health, also at full.
	scene.select([scene.actors.get_node("1")])
	scene.advance(50000)
	assert(scene.economy.panel.life.visible and scene.economy.panel.stat_values.Hits.text.contains(" / "))
	# The Pikeman leaves; the White Mage heals the Knight back to full.
	assert(scene.sim.move_to(3,6000,0))
	for i in 400:
		if hp(2) == bar(2).max_value:
			break
		scene.advance(50000)
	assert(hp(2) == bar(2).max_value and not bar(2).visible)

func right_click_attacks_an_enemy_mine():
	scene.reset()
	var data = {"version":1,"deposits":[
			{"kind":"gold","x":-6,"z":0,"amount":1000,"team":2},
			{"kind":"stone","x":6,"z":0,"amount":1000,"team":2}],"entities":[
		{"id":1,"type":"unit","name":"Hero","tick":1,"x":0,"z":3},
		{"id":2,"type":"unit","name":"Knight","tick":1,"x":0,"z":-3}]}
	var problem = scene.sim.reset(JSON.stringify(data))
	assert(problem == "", str(problem))
	scene.economy.restart()
	scene.advance(50000)
	var gold = scene.economy.deposits[0]
	var stone = scene.economy.deposits[1]
	assert(not gold.get_node("Health").visible)
	# The Hero attacks too: converting is the V command.
	scene.select([scene.actors.get_node("1"),scene.actors.get_node("2")])
	click(MOUSE_BUTTON_RIGHT,scene.camera.unproject_position(gold.position + Vector3.UP*0.4))
	assert(scene.economy.status.text == "Attacking the gold mine", scene.economy.status.text)
	for i in 60:
		if scene.sim.deposits()[0][7] < scene.sim.deposits()[0][9]:
			break
		scene.advance(50000)
	assert(scene.sim.deposits()[0][5] == 2 and scene.sim.deposits()[0][7] < scene.sim.deposits()[0][9])
	# A hurt mine shows its bar; its panel line keeps the health.
	assert(gold.get_node("Health").visible and gold.get_node("Health").value == scene.sim.deposits()[0][7])
	assert(scene.economy.mine_text(0).contains("HP"))
	# Shift queues the next mine after the current order.
	shift_click(MOUSE_BUTTON_RIGHT,scene.camera.unproject_position(stone.position + Vector3.UP*0.4))
	assert(scene.economy.status.text == "Attack the stone mine next")
	assert(scene.sim.deposits()[1][7] == scene.sim.deposits()[1][9])
	scene.advance(40000000)
	assert(scene.sim.deposits()[0][7] == 0 and scene.sim.deposits()[1][7] == 0)
	# Rebuilt mines come back whole, without a bar.
	scene.advance(241000000)
	assert(scene.sim.deposits()[0][7] == scene.sim.deposits()[0][9])
	assert(gold.visible and not gold.get_node("Health").visible)

func click(button, point):
	for down in [true,false]:
		var event = InputEventMouseButton.new()
		event.button_index = button
		event.position = point
		event.pressed = down
		root.push_input(event,true)

func shift_click(button, point):
	for down in [true,false]:
		var event = InputEventMouseButton.new()
		event.button_index = button
		event.position = point
		event.pressed = down
		event.shift_pressed = true
		root.push_input(event,true)
