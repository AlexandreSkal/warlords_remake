extends CanvasLayer

const Models = preload("res://visuals/models.gd")
const COLORS = {"gold":"ffcc53", "stone":"c9d4df", "metal":"ff9972", "crystal":"c5a1ff"}
var counters = {}
var deposits = []
var status := Label.new()
var map
var ghost
var grid_lines: MeshInstance3D # The map cells around the site being placed (T106)
const GRID_REACH = 8 # Cells shown on each side of the site
var wall_start = null
var sections = []
var placing = ""
var focus := 0
var inspected_mine = -1
var upgrade_button: Button
var convert_button: Button
var raze_button: Button
var targeting_mine = false
var idle_button: Button
var dock = preload("res://command_panel.gd").new()
var palette = GridContainer.new()
var build_actions = {} # Button by kind of building
# The building menu in F-key order. The Palace founds the base, so it leads (T102).
const BUILD_ORDER = ["palace","barracks","smithy","archery range","stables","market","cathedral","library","tower","eyrie","wall","gate"]
# Types whose actions the panel lists, in this order, for a mixed selection (T104).
const ACTING_ROLES = ["Hero","Peasant","White Mage","Red Mage","Black Mage"]
const PAGE_SIZE = 9 # F1 to F9; Tab shows the next page
var hotkeys = []    # The action buttons on F1, F2... of the page shown
var page := 0
var pages := 1
var page_button: Button
var repair_button: Button
var targeting_repair = false
var shift_held := false # Shift on the key that ran the current action
var ctrl_held := false  # Ctrl on the key that ran the current action (repeat, T113)
var recruits = {} # By kind of building, rows of {role, price, button}
var catalog = {}
var unload_button: Button
var lock_button: Button # Locks or unlocks the selected gate (T114)
var turned := false # The gate being placed runs along z (T118)
var turn_button: Button # Turns it, like R
var seats = [] # One button for each unit inside the selected tower
var modes = {}
var column = false
const MODES = {KEY_G:"Aggressive",KEY_F:"Defensive",KEY_L:"Line",KEY_C:"Column"}
const RESEARCH_SLOTS = 3 # Research a building offers at a time
const TRADE_KINDS = ["gold","metal","stone","crystal"]
var studies = []         # Every research, from the simulation
var study_buttons = []
var study_codes = []     # The research behind each visible button
var trade_pay = "gold"
var trade_get = "metal"
var pair_button: Button
var trade_button: Button
var spell_buttons = [] # One per spell; one mage of its type casts it
var spell_book = []
const UNLOCKS = {2:"Stables, Archery Range, Market",3:"Cathedral, Eyrie",4:"Library, White Mage",5:"Red Mage, Black Mage, Sirian"}

func panel():
	var row = HBoxContainer.new()
	row.add_theme_constant_override("separation", 18)
	var background = StyleBoxFlat.new()
	background.bg_color = Color("102435ed")
	background.set_corner_radius_all(10)
	background.content_margin_left = 16
	background.content_margin_right = 16
	background.content_margin_top = 9
	background.content_margin_bottom = 9
	var frame = PanelContainer.new()
	frame.add_theme_stylebox_override("panel", background)
	frame.mouse_filter = Control.MOUSE_FILTER_IGNORE
	frame.add_child(row)
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(frame)
	return row

func _ready():
	map = get_parent()
	var row = panel()
	var race = Label.new()
	race.text = "HUMANS"
	row.add_child(race)
	row.get_parent().position = Vector2(14,14)
	for kind in COLORS:
		var label = Label.new()
		label.modulate = Color(COLORS[kind])
		label.add_theme_font_size_override("font_size",16)
		row.add_child(label)
		counters[kind] = label
	idle_button = action_button(row,"",next_idle)
	idle_button.tooltip_text = "Press . to find the next idle Peasant"
	dock.setup(self,status)
	var footer = dock.actions
	catalog = map.sim.catalog()
	palette.columns = 5
	palette.add_theme_constant_override("h_separation",2)
	palette.add_theme_constant_override("v_separation",4)
	footer.add_sibling(palette)
	# Unit actions fill the grid; generic letter orders share the tactics row.
	convert_button = action_button(palette,"",convert_mines)
	for kind in BUILD_ORDER:
		build_actions[kind] = action_button(palette,"",begin.bind(kind))
		build_actions[kind].add_theme_font_size_override("font_size",11)
	repair_button = action_button(palette,"",begin_repair)
	repair_button.tooltip_text = "Click a damaged building of yours. Right-click one with Peasants also repairs"
	unload_button = action_button(footer,"",unload)
	lock_button = action_button(footer,"",toggle_lock)
	lock_button.tooltip_text = "A locked gate lets nobody through, your units included"
	for i in 4:
		seats.append(action_button(footer,"",leave_seat.bind(i)))
		seats[i].tooltip_text = "Send this unit out"
	for entry in map.sim.recruits():
		if not recruits.has(entry.site):
			recruits[entry.site] = []
		entry.button = action_button(footer,"",recruit.bind(entry.role))
		entry.button.add_theme_constant_override("icon_max_width",16)
		recruits[entry.site].append(entry)
	for i in dock.QUEUE_SHOWN:
		var slot = action_button(dock.queue_row,"",queue_hint)
		slot.add_theme_font_size_override("font_size",11)
		slot.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
		slot.tooltip_text = "Right-click to remove it, price back  ·  Backspace removes the last"
		slot.gui_input.connect(queue_click.bind(i))
		dock.queue_row.move_child(slot,i)
		dock.queue_slots.append(slot)
	studies = map.sim.researches()
	for i in RESEARCH_SLOTS:
		study_buttons.append(action_button(footer,"",study.bind(i)))
		study_codes.append("")
	pair_button = action_button(footer,"",cycle_trade)
	pair_button.tooltip_text = "Choose what to sell and what to get"
	trade_button = action_button(footer,"",trade)
	trade_button.tooltip_text = "Hold Shift to sell 500"
	spell_book = map.sim.spells()
	for spell in spell_book:
		spell_buttons.append(action_button(palette,"",cast.bind(spell.code)))
	upgrade_button = action_button(footer,"",upgrade)
	convert_button.tooltip_text = "Take the mines within reach  ·  Shift queues it where the orders ahead end"
	page_button = action_button(palette,"",next_page)
	page_button.add_theme_font_size_override("font_size",11)
	page_button.tooltip_text = "Show the other actions"
	raze_button = action_button(dock.tactics," T  Attack mine ",target_mine)
	turn_button = action_button(dock.tactics," R  Turn gate ",turn_gate)
	turn_button.tooltip_text = "On free ground; over your wall the gate follows the wall"
	turn_button.visible = false
	for code in MODES:
		var button = action_button(dock.tactics,OS.get_keycode_string(code)+"  "+MODES[code],tactical.bind(code))
		button.name = MODES[code]
		button.toggle_mode = true
		modes[code] = button
	modes[KEY_G].tooltip_text = "Seek nearby enemies when idle"
	modes[KEY_F].tooltip_text = "End pursuit and retaliate in range"
	modes[KEY_L].tooltip_text = "Move side by side"
	modes[KEY_C].tooltip_text = "Move in single file"
	# A square of one world unit, scaled to the footprint of what is placed.
	ghost = Models.block(map,Vector3(1,0.05,1),Vector3.ZERO,"ffffff")
	ghost.material_override.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	ghost.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	grid_lines = MeshInstance3D.new()
	grid_lines.name = "Grid"
	grid_lines.mesh = ImmediateMesh.new()
	var ink = StandardMaterial3D.new()
	ink.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	ink.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	ink.albedo_color = Color(1,1,1,0.28)
	grid_lines.material_override = ink
	grid_lines.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	grid_lines.visible = false
	map.add_child(grid_lines)

func restart():
	column = false
	trade_pay = "gold"
	trade_get = "metal"
	focus = 0
	cancel()
	for node in deposits:
		node.free()
	deposits.clear()
	for row in map.sim.mine_view():
		var node = Node3D.new()
		map.add_child(node)
		node.position = Vector3(row[1],map.terrain.height(row[1],row[2]),row[2])
		Models.mine(node,COLORS[row[0]],row[4])
		node.add_child(Models.health_bar(false,row[9]))
		node.visible = false
		deposits.append(node)
	status.text = "Select your Hero and press F1 to convert the mines around you"
	refresh()

func refresh():
	update_sites()
	var wallet = map.sim.economy()
	for kind in counters:
		counters[kind].text = "%s  %d" % [kind.capitalize(),wallet[kind]]
	var idle = map.sim.idle_peasants().size()
	idle_button.visible = idle > 0
	idle_button.text = " .  Idle  %d " % idle
	var rows = map.sim.mine_view()
	for i in rows.size():
		var sight = map.fog.state_at(deposits[i].position)
		if sight == map.fog.UNSEEN:
			deposits[i].visible = false
			continue
		var row = rows[i]
		deposits[i].visible = row[7] > 0 or row[8] > 0
		var parts = ["Stock %d" % row[3],["Neutral","Yours","Enemy"][clampi(row[5],0,2)]]
		if row[8]:
			parts.append("Rebuilding")
		elif not row[3]:
			parts.append("Run dry")
		elif row[5] == 1:
			parts.append("%d/8 Peasants" % row[6])
		if row[7]:
			parts.append("%d / %d HP" % [row[7],row[9]])
		var bar = deposits[i].get_node("Health")
		bar.max_value = row[9]
		bar.value = row[7]
		Models.tint_health(bar,["c9c1ae","53edaa","ff5361"][clampi(row[5],0,2)])
		deposits[i].set_meta("heading","%s mine  Lv %d" % [row[0].capitalize(),row[4]])
		deposits[i].set_meta("details","  ·  ".join(parts))
		deposits[i].set_meta("team",row[5])
		Models.claim(deposits[i],row[5])

	show_mine_status()

func show_mine_status():
	if inspected_mine < 0:
		return
	var mine = deposits[inspected_mine]
	if not mine.visible:
		inspected_mine = -1
		status.text = "Mine destroyed"
		return
	display_mine_stock(mine)

# What the player knows of a mine: a heading line, then the details.
func mine_text(index):
	return "%s\n%s" % [deposits[index].get_meta("heading",""),deposits[index].get_meta("details","")]

# Mines have no text in the world. Their details go to the status line and,
# while one is inspected with nothing else selected, the selection panel.
func display_mine_stock(mine):
	var memory = "Last seen  ·  " if map.fog.state_at(mine.position) != map.fog.VISIBLE else ""
	var details = memory + mine.get_meta("details","")
	status.text = memory + mine.get_meta("heading","") + "  ·  " + mine.get_meta("details","")
	if map.selected.is_empty() and not focus:
		dock.heading.text = mine.get_meta("heading","")
		dock.details.text = details
		dock.life.visible = false

func mine_at(point):
	for i in deposits.size():
		var node = deposits[i]
		var center = map.camera.unproject_position(node.position + Vector3.UP*0.4)
		# The whole footprint picks the mine, not just its middle.
		var half = map.sim.cells("mine") * map.sim.cell() / 200.0
		var radius = center.distance_to(map.camera.unproject_position(node.position + Vector3.UP*0.4 + map.camera.basis.x*half))
		if node.visible and center.distance_to(point) <= radius:
			return i
	return -1

# A Hero takes the mine under the cursor. Peasants go inside one that is ours.
func use_mine(point, queued := false):
	var index = mine_at(point)
	if index < 0:
		return false
	var row = map.sim.mine_view()[index]
	if row[8]:
		display_mine_stock(deposits[index])
		return true
	var kind = row[0]
	# An enemy mine is attacked, like an enemy building. V converts it.
	if deposits[index].get_meta("team",0) > 1:
		var raze = map.sim.queue_attack_mine if queued else map.sim.attack_mine_group
		if not raze.call(map.selected_ids(),index):
			return false
		status.text = ("Attack the %s mine next" if queued else "Attacking the %s mine") % kind
		return true
	if deposits[index].get_meta("team",0) != 1:
		if not hero():
			status.text = "Only a Hero or the Palace converts mines"
			return not queued and builder() != 0
		var accepted = map.sim.queue_convert(map.selected_ids(),index) if queued else map.sim.convert(hero(),index)
		status.text = ("Convert the %s mine next" if queued else "Converting the %s mine") % kind if accepted else "No route to the mine"
		return true
	if not builder():
		return false
	if queued:
		if map.sim.queue_gather(map.selected_ids(),index):
			status.text = "Work in the %s mine next" % kind
		else:
			status.text = "The %s mine is full" % kind
		return true
	var count := 0
	for actor in map.selected:
		if map.sim.gather(int(actor.name),index):
			count += 1
	status.text = "%d sent to the %s mine  ·  They stay inside" % [count,kind] if count else "The %s mine is full or out of reach" % kind
	return true

func hero():
	for actor in map.selected:
		if actor.get_meta("role") == "Hero":
			return int(actor.name)
	return 0

# The unit or building the Convert command applies to, or 0.
func converter():
	if hero():
		return hero()
	return focus if focus and map.actors.get_node(str(focus)).get_meta("kind") == "palace" and map.sim.usable(focus) else 0

func convert_mines():
	var id = converter()
	if id and id == hero() and queued():
		var accepted = map.sim.queue_convert_here(map.selected_ids())
		status.text = "Convert there next" if accepted else "Nothing to convert"
		map.markers.refresh()
		return
	if not id:
		status.text = "Select a Hero or the Palace to convert mines"
	elif map.sim.converting(id):
		status.text = "Already converting"
	elif map.sim.convert(id):
		status.text = "Converting the mines and buildings within reach"
	else:
		status.text = "Nothing to convert here" if not map.sim.convertible(id) else "Palace busy"
	update_sites()

func action_button(row, title, action):
	var button = Button.new()
	button.text = title
	button.focus_mode = Control.FOCUS_NONE
	button.add_theme_font_size_override("font_size",13)
	button.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	button.add_theme_stylebox_override("normal",dock.surface("203d51","42627a"))
	button.add_theme_stylebox_override("hover",dock.surface("305774","edc87d"))
	button.add_theme_stylebox_override("pressed",dock.surface("725225","f9cc7c"))
	button.add_theme_stylebox_override("hover_pressed",dock.surface("85622e","ffe4a5"))
	button.add_theme_stylebox_override("disabled",dock.surface("172c3d","314657"))
	button.pressed.connect(action)
	button.set_meta("action",action)
	row.add_child(button)
	return button

# Whether the action under way should wait for the orders ahead (Shift).
func queued() -> bool:
	return shift_held or Input.is_key_pressed(KEY_SHIFT)

# Whether a recruit action marks its type as repeating instead (Ctrl, T113).
func repeating() -> bool:
	return ctrl_held or Input.is_key_pressed(KEY_CTRL)

# F1 to F9 run the actions shown on the current page, as a click would.
func hotkey(index: int, shift := false, ctrl := false):
	if index >= hotkeys.size():
		status.text = "No action on F%d" % (index+1)
		return
	shift_held = shift
	ctrl_held = ctrl
	hotkeys[index].get_meta("action").call()
	shift_held = false
	ctrl_held = false

func next_page():
	page = (page+1) % maxi(1,pages)
	update_sites()

func builder():
	for actor in map.selected:
		if actor.get_meta("role") == "Peasant":
			return int(actor.name)
	return 0

# Who raises buildings: a Peasant if one is selected, else the Hero (T102).
func constructor():
	return builder() if builder() else hero()

func next_idle():
	var ids = map.sim.idle_peasants()
	if ids.is_empty():
		status.text = "No idle Peasants"
		return
	var current = ids.find(builder())
	var actor = map.actors.get_node_or_null(str(ids[(current+1) % ids.size()]))
	if actor:
		map.select([actor])
		map.look_at_ground(actor.position)

func begin(kind):
	if not constructor():
		status.text = "Select a Peasant or your Hero to build"
		return
	if map.sim.level() < catalog[kind].palace and catalog[kind].palace > 1:
		status.text = "%s requires Palace Lv %d" % [kind.capitalize(),catalog[kind].palace]
		return
	if not affordable(catalog[kind].price):
		return
	clear_sections()
	placing = kind
	turned = false
	shape_ghost(false)
	turn_button.visible = long(kind)
	ghost.visible = true
	status.text = placement_hint()
	preview(map.get_viewport().get_mouse_position())

func placement_hint():
	return "Place " + placing + "  ·  Left click to build  ·  " + ("R turns it  ·  " if long(placing) else "") + "Esc to cancel"

# A building longer than deep (the gate, T118) turns.
func long(kind) -> bool:
	return catalog.has(kind) and catalog[kind].length != catalog[kind].cells

# The ghost covers the footprint: length along x, or along z when facing z.
func shape_ghost(facing):
	var depth = catalog[placing].radius * 2.0
	var length = catalog[placing].length * map.sim.cell() / 100.0
	ghost.scale = Vector3(depth if facing else length,1,length if facing else depth)

# R or the Turn button: the gate runs the other way on free ground. Over your
# wall it keeps following the wall.
func turn_gate():
	if not long(placing):
		return
	turned = not turned
	status.text = placement_hint()
	preview(map.get_viewport().get_mouse_position())

# Why the simulation refuses this site, for the status line (T112).
func refusal(kind, x, z):
	var reason = map.sim.build_refusal(constructor(),kind,x,z,turned)
	return (reason if reason else "Site blocked") + "  ·  Choose another spot"

func clear_sections():
	for section in sections:
		section.free()
	sections.clear()
	wall_start = null

func target_mine():
	cancel()
	if not map.selected.is_empty():
		targeting_mine = true
		status.text = "Click a visible mine to attack it, including your own"

func cancel():
	inspected_mine = -1
	targeting_mine = false
	targeting_repair = false
	clear_sections()
	placing = ""
	turn_button.visible = false
	ghost.visible = false
	grid_lines.visible = false

func ground(point):
	return map.terrain.pick(map.camera,point)

# Lines between the map cells around a site, in world units.
func draw_grid(center: Vector2):
	var cell = map.sim.cell() / 100.0
	var mesh: ImmediateMesh = grid_lines.mesh
	mesh.clear_surfaces()
	var x0 = (floor(center.x / cell) - GRID_REACH) * cell
	var z0 = (floor(center.y / cell) - GRID_REACH) * cell
	var length = (2 * GRID_REACH + 1) * cell
	var y = 0.08 + map.terrain.height(center.x,center.y)
	mesh.surface_begin(Mesh.PRIMITIVE_LINES)
	for i in 2 * GRID_REACH + 2:
		mesh.surface_add_vertex(Vector3(x0 + i * cell, y, z0))
		mesh.surface_add_vertex(Vector3(x0 + i * cell, y, z0 + length))
		mesh.surface_add_vertex(Vector3(x0, y, z0 + i * cell))
		mesh.surface_add_vertex(Vector3(x0 + length, y, z0 + i * cell))
	mesh.surface_end()
	grid_lines.visible = true

func preview(point):
	var p = ground(point)
	if p == null:
		return
	draw_grid(Vector2(p.x,p.z))
	if wall_start != null:
		ghost.hide()
		var line = map.sim.wall_line(wall_start.x,wall_start.y,roundi(p.x*100),roundi(p.z*100))
		while sections.size() > line.size():
			sections.pop_back().free()
		var remaining = map.sim.economy()
		var price = catalog.wall.price
		for i in line.size():
			if i == sections.size():
				var section = ghost.duplicate()
				section.material_override = ghost.material_override.duplicate()
				map.add_child(section)
				section.show()
				sections.append(section)
			var pos = line[i]
			sections[i].position = Vector3(pos.x,12,pos.y)/100 + Vector3.UP*map.terrain.height(pos.x/100.0,pos.y/100.0)
			var valid = map.sim.can_build(constructor(),"wall",pos.x,pos.y)
			if valid:
				for kind in price:
					if remaining[kind] < price[kind]:
						valid = false
						break
			if valid:
				for kind in price:
					remaining[kind] -= price[kind]
			sections[i].material_override.albedo_color = Color("34f7ae99" if valid else "ff435d99")
		return
	# The site snaps to the cells, as the simulation will place it; over
	# your wall a gate turns with the wall (T118).
	var x = roundi(p.x*100)
	var z = roundi(p.z*100)
	var facing = map.sim.facing(placing,x,z,turned)
	shape_ghost(facing)
	var site = map.sim.site(placing,x,z,facing)
	ghost.position = Vector3(site.x,12,site.y) / 100 + Vector3.UP*map.terrain.height(site.x/100.0,site.y/100.0)
	var reason = map.sim.build_refusal(constructor(),placing,x,z,turned)
	ghost.material_override.albedo_color = Color("ff435d99" if reason else "34f7ae99")
	# The status line says why a red site is refused, and the hint on a green one.
	status.text = refusal(placing,x,z) if reason else placement_hint()

func tactical(code):
	if not modes[code].visible:
		return
	cancel()
	if code in [KEY_G,KEY_F]:
		for actor in map.selected:
			map.sim.stance(int(actor.name),code==KEY_G)
		status.text = "Seek nearby enemies when idle" if code==KEY_G else "Defend in place and retaliate"
	else:
		column = code==KEY_C
		status.text = MODES[code]+"  ·  Right-click ground to move"
	update_sites()

func handle(event):
	if targeting_mine and event is InputEventMouseButton and event.pressed:
		cancel()
		var index = mine_at(event.position)
		var count = 0
		if event.button_index == MOUSE_BUTTON_LEFT and index >= 0:
			for id in map.selected_ids():
				count += int(map.sim.attack_mine(id,index))
		status.text = "Attacking mine" if count else "Mine attack cancelled"
		return true
	if targeting_repair and event is InputEventMouseButton and event.pressed:
		var done = event.button_index == MOUSE_BUTTON_LEFT and repair_site(event.position,event.shift_pressed)
		cancel()
		if not done:
			status.text = "Repair cancelled"
		return true
	if event is InputEventKey and event.pressed and not event.echo:
		if event.keycode in MODES:
			tactical(event.keycode)
			return true
		if event.keycode >= KEY_F1 and event.keycode <= KEY_F9:
			hotkey(event.keycode-KEY_F1,event.shift_pressed,event.ctrl_pressed)
			return true
		match event.keycode:
			KEY_TAB:
				next_page()
				return true
			KEY_BACKSPACE:
				if focus:
					dequeue(map.sim.production(focus).size()-1)
					return true
			KEY_T: target_mine()
			KEY_R:
				if long(placing):
					turn_gate()
					return true
			KEY_PERIOD: next_idle()
			KEY_ESCAPE:
				cancel()
				status.text = "Placement cancelled"
	if placing.is_empty():
		return false
	if event is InputEventMouseMotion:
		preview(event.position)
	if event is InputEventMouseButton and (event.pressed or wall_start != null):
		if event.button_index == MOUSE_BUTTON_RIGHT:
			cancel()
			status.text = "Placement cancelled"
		elif event.button_index == MOUSE_BUTTON_LEFT:
			var p = ground(event.position)
			var placed = false
			var reason = "Site blocked  ·  Choose another spot"
			if p != null:
				var x = roundi(p.x*100)
				var z = roundi(p.z*100)
				if placing == "wall":
					if event.pressed:
						wall_start = Vector2i(x,z)
						preview(event.position)
						return true
					# A line with no section placed gives the first section's reason.
					reason = refusal("wall",wall_start.x,wall_start.y)
					placed = map.sim.build_wall(map.selected_ids(),wall_start.x,wall_start.y,x,z,event.shift_pressed) > 0
					clear_sections()
					ghost.show()
				else:
					reason = refusal(placing,x,z)
					placed = map.sim.queue_build(map.selected_ids(),placing,x,z,turned) if event.shift_pressed else map.sim.build(constructor(),placing,x,z,turned)
			if placed:
				status.text = ("Build %s next" if event.shift_pressed else "Building %s") % placing
				cancel()
				map.markers.refresh()
			else:
				status.text = reason
		else:
			return false
	return true

func update_sites():
	var sites = map.sim.sites()
	if not sites.has(focus):
		focus = 0
	map.groups.refresh()
	map.markers.refresh()
	# Hiding a pressed Button cancels its pending release.
	# A building of another race is owned but offers nothing.
	var kind = map.actors.get_node(str(focus)).get_meta("kind") if focus and map.sim.usable(focus) else ""
	var units = map.selected
	var tower = focused_tower()
	var crew = map.sim.crew(focus) if tower else []
	dock.describe(units,map.actors.get_node(str(focus)) if focus else null,sites,map.sim.tower(focus) if tower else {},crew.size())
	if inspected_mine >= 0 and deposits[inspected_mine].visible:
		display_mine_stock(deposits[inspected_mine])
	unload_button.visible = not crew.is_empty()
	label(unload_button,"Unload all")
	var gates = map.sim.gates()
	lock_button.visible = kind == "gate" and gates.has(focus)
	if lock_button.visible:
		label(lock_button,"Unlock gate\nLet your units pass" if gates[focus][2] else "Lock gate\nShut to everyone")
	draw_gates(gates)
	for i in seats.size():
		seats[i].visible = i < crew.size()
		if seats[i].visible:
			label(seats[i],"%s\n%d HP" % [crew[i][7],crew[i][5]])
	# Peasants and the Hero build (T102) and repair (T104).
	var labourers = builder()!=0 and units.all(func(actor): return actor.get_meta("role") == "Peasant")
	var building = constructor() != 0
	for build in build_actions:
		var locked = catalog[build].palace > 1 and map.sim.level() < catalog[build].palace
		build_actions[build].visible = building
		build_actions[build].disabled = locked
		label(build_actions[build],"%s\n%s" % [build.capitalize(),"Palace Lv %d" % catalog[build].palace if locked else cost(catalog[build].price)])
	repair_button.visible = building
	label(repair_button,"Repair\nFree")
	for i in spell_buttons.size():
		var row = spell_book[i]
		var casters = units.filter(func(actor): return actor.get_meta("role","") == row.caster)
		var button = spell_buttons[i]
		button.visible = not focus and not casters.is_empty()
		if button.visible:
			var most = 0
			for actor in casters:
				most = maxi(most,map.sim.mana(int(str(actor.name))))
			label(button,"%s %d\n%d mana" % [row.name,row.mana,most])
			button.tooltip_text = "%s: %s\nOne %s casts it  ·  Shift queues it" % [row.name,row.summary,row.caster]
	var claimer = converter()
	raze_button.visible = not units.is_empty() and not labourers
	dock.tactics.visible = not units.is_empty()
	var attacking = 0
	for actor in units:
		attacking += int(map.sim.aggressive(int(actor.name)))
	for code in MODES:
		modes[code].visible = units.size() >= (2 if code in [KEY_L,KEY_C] else 1)
	modes[KEY_G].set_pressed_no_signal(attacking==units.size())
	modes[KEY_F].set_pressed_no_signal(attacking==0)
	modes[KEY_C].set_pressed_no_signal(column)
	modes[KEY_L].set_pressed_no_signal(not column)
	upgrade_button.visible = kind in ["palace","eyrie"]
	convert_button.visible = claimer != 0
	var home = dock.actions if focus else palette
	if convert_button.get_parent() != home:
		convert_button.reparent(home)
	if claimer:
		var busy = map.sim.converting(claimer)
		var count = map.sim.convertible(claimer)
		# With Shift held the Hero may queue a conversion for where it will be.
		convert_button.disabled = (busy or count == 0) and not (hero() and Input.is_key_pressed(KEY_SHIFT))
		label(convert_button,"Converting  ·  %d%%" % map.sim.conversion(claimer) if busy else "Convert\n%d in reach" % count)
	var line = map.sim.production(focus) if kind else []
	var cycle = map.sim.repeating(focus) if kind else []
	for site in recruits:
		for row in recruits[site]:
			row.button.visible = kind == site
			if kind == site:
				var lack = map.sim.missing(row.role,focus)
				var work = sites[focus]
				var count = line.count(row.role)
				label(row.button,"%s%s\n%s" % [row.role,"  ×%d" % count if count else "",lack if lack else cost(row.price)])
				row.button.icon = dock.loop_texture if row.role in cycle else null
				row.button.tooltip_text = ("Requires %s\n" % lack if lack else "") + "Ctrl+click or Ctrl+its key: repeat it"
				row.button.disabled = lack != "" or work[0] > 0 or work[1] >= map.sim.max_queue() or work[4] > 0 or map.sim.converting(focus)
	update_queue(line,cycle,sites)
	update_studies(kind,sites)
	for id in sites:
		var actor = map.actors.get_node_or_null(str(id))
		if not actor or actor.get_meta("remembered"):
			continue
		var ticks = sites[id][0]
		actor.scale.y = 1.0 - (0.85 * ticks / catalog[actor.get_meta("kind")].ticks if ticks else 0.0)
		var badge = actor.get_node("Badge")
		badge.text = actor.get_meta("kind").capitalize()
		var level = sites[id][3]
		var remaining = sites[id][4]
		if actor.get_meta("kind") in ["palace","eyrie"]:
			badge.text += "  Lv %d" % level
			if remaining:
				badge.text += "  ·  %d%%" % percent(remaining,sites[id][5])
		# Neutral temples carry a stone-grey name.
		badge.modulate = Color("ff9185") if actor.get_meta("team") == 2 else Color("cfc6b2") if actor.get_meta("team") == 0 else (Color("ffe891") if focus == id else Color.WHITE)
		if focus == id:
			if upgrade_button.visible:
				if status.text == "Upgrade started" and not remaining:
					status.text = "Upgrade complete" + ("  ·  " + str(UNLOCKS.get(level,"")) if kind == "palace" else "")
				var levels = map.sim.upgrades(kind)
				var maximum = level > levels.size()
				var locked = not maximum and map.sim.level() < levels[level-1].palace
				upgrade_button.disabled = maximum or map.sim.converting(id) or locked or remaining > 0 or sites[id][1] > 0 or ticks > 0
				label(upgrade_button,"%s Lv %d  ·  Maximum" % [kind.capitalize(),level])
				if not maximum:
					var next = levels[level-1]
					label(upgrade_button,"%s Lv %d\n%s" % [kind.capitalize(),level+1,"Palace Lv %d" % next.palace if locked else cost(next.price)])
				if remaining:
					label(upgrade_button,"Upgrading  ·  %d%%" % percent(remaining,sites[id][5]))
		if sites[id][1] > 0:
			var progress = "%d%%" % percent(sites[id][2],sites[id][5]) if sites[id][2] else "Exit blocked"
			badge.text = "%d queued  ·  %s" % [sites[id][1],progress]
		elif focus == id and not cycle.is_empty() and not ticks and not remaining:
			badge.text += "  ·  Repeat waits for resources"
		if ticks:
			badge.text += "  %d%%" % percent(ticks,sites[id][5])
	number_actions()

# The action buttons for the selection in F-key order: a building's own, or
# every acting type's in ACTING_ROLES order, each action listed once.
func command_order() -> Array:
	var list = []
	if focus:
		for kind in recruits:
			for row in recruits[kind]:
				list.append(row.button)
		list.append_array([lock_button,upgrade_button,convert_button])
		list.append_array(study_buttons)
		list.append_array([pair_button,trade_button,unload_button])
		list.append_array(seats)
		return list.filter(func(button): return button.visible)
	var roles = map.selected.map(func(actor): return actor.get_meta("role",""))
	for role in ACTING_ROLES:
		if role not in roles:
			continue
		var group = []
		if role == "Hero":
			group.append(convert_button)
		if role in ["Hero","Peasant"]:
			for kind in BUILD_ORDER:
				group.append(build_actions[kind])
			group.append(repair_button)
		for i in spell_book.size():
			if spell_book[i].caster == role:
				group.append(spell_buttons[i])
		for button in group:
			if button.visible and button not in list:
				list.append(button)
	return list

# Number the actions F1 to F9, page by page. Tab or the page button turns the page.
func number_actions():
	var order = command_order()
	pages = maxi(1,ceili(order.size() / float(PAGE_SIZE)))
	page = mini(page,pages-1)
	hotkeys = order.slice(page*PAGE_SIZE,(page+1)*PAGE_SIZE)
	for i in order.size():
		var button = order[i]
		var shown = i >= page*PAGE_SIZE and i < (page+1)*PAGE_SIZE
		button.visible = shown
		if shown:
			button.text = " F%d  %s " % [i-page*PAGE_SIZE+1,button.get_meta("body","")]
			if button.get_parent() == palette:
				palette.move_child(button,i-page*PAGE_SIZE)
	page_button.visible = pages > 1
	page_button.text = " Tab  Page %d/%d " % [page+1,pages]
	if page_button.visible:
		palette.move_child(page_button,-1)
	palette.visible = not focus and not hotkeys.is_empty()
	dock.actions.visible = focus != 0 and not hotkeys.is_empty()

# The text of an action button without its key, which number_actions adds.
static func label(button, body):
	button.set_meta("body",body)

func site_at(point):
	var picked = 0
	var best = INF
	for id in map.sim.sites():
		var actor = map.actors.get_node_or_null(str(id))
		if not actor or actor.get_meta("team") != 1:
			continue
		var base = map.camera.unproject_position(actor.position)
		var top = map.camera.unproject_position(actor.position + Vector3.UP * actor.scale.y * Models.bounds(actor.get_meta("kind")).y)
		var radius = base.distance_to(map.camera.unproject_position(actor.position + map.camera.basis.x * Models.bounds(actor.get_meta("kind")).x))
		var distance = point.distance_to(Geometry2D.get_closest_point_to_segment(point,base,top))
		if distance < radius and distance < best:
			picked = id
			best = distance
	return picked

func focused_tower():
	var actor = map.actors.get_node_or_null(str(focus)) if focus else null
	return actor if actor and actor.get_meta("kind") == "tower" else null

func shelter(point, queued := false):
	var site = site_at(point)
	if not site or map.actors.get_node(str(site)).get_meta("kind") != "tower":
		return false
	var order = map.sim.queue_garrison if queued else map.sim.garrison
	status.text = "Entering the tower" if order.call(map.selected_ids(),site) else "The tower is full"
	return true

func unload():
	if not focused_tower() or map.sim.crew(focus).is_empty():
		status.text = "Select a tower with units inside"
		return
	status.text = "Units leave the tower" if map.sim.unload(focus) else "No room to leave"
	update_sites()

func leave_seat(index):
	var crew = map.sim.crew(focus)
	if index < crew.size():
		status.text = "%s leaves the tower" % crew[index][7] if map.sim.unload(focus,crew[index][0]) else "No room to leave"
	update_sites()

# Gates turn with their wall, hide the door while open and show a bar when locked.
func draw_gates(gates):
	for id in gates:
		var actor = map.actors.get_node_or_null(str(id))
		if not actor or not actor.has_node("Door"):
			continue
		actor.rotation.y = 0.0 if gates[id][1] else PI/2
		actor.get_node("Door").visible = gates[id][0] != "open"
		actor.get_node("Bar").visible = gates[id][0] == "locked"

func toggle_lock():
	if focused_kind() != "gate" or not map.sim.gates().has(focus):
		status.text = "Select one of your gates"
		return
	var lock = not map.sim.gates()[focus][2]
	if map.sim.lock_gate(focus,lock):
		status.text = "Gate locked  ·  Nobody passes" if lock else "Gate unlocked  ·  Your units pass, enemies do not"
	update_sites()

func focused_kind() -> String:
	return map.actors.get_node(str(focus)).get_meta("kind") if focus else ""

# Whether a digit trains a unit in the selected building.
# The research a building offers now: not learned, its need learned first.
func offered(kind) -> Array:
	var known = map.sim.learned()
	return studies.filter(func(row): return row.site == kind and row.code not in known and (row.needs == "" or row.needs in known))

func update_studies(kind, sites):
	var rows = offered(kind) if focus else []
	var work = sites.get(focus,[0,0,0,1,0,0,0,""])
	for i in study_buttons.size():
		var button = study_buttons[i]
		button.visible = i < rows.size()
		study_codes[i] = rows[i].code if button.visible else ""
		if not button.visible:
			continue
		var row = rows[i]
		var low = work[3] < row.level
		button.tooltip_text = row.effect
		if work[7] == row.code:
			label(button,"%s\nStudying  ·  %d%%" % [row.name,percent(work[6],work[5])])
		else:
			label(button,"%s\n%s" % [row.name,"%s Lv %d" % [kind.capitalize(),row.level] if low else cost(row.price)])
		button.disabled = low or work[7] != "" or work[0] > 0 or work[1] > 0 or work[4] > 0 or map.sim.converting(focus)
	var market = kind == "market" and "PTRA" in map.sim.learned()
	for button in [pair_button,trade_button]:
		button.visible = market
	if market:
		label(pair_button,"%s → %s" % [trade_pay.capitalize(),trade_get.capitalize()])
		label(trade_button,"Sell 100\nShift 500")

func study(slot):
	if slot >= study_buttons.size() or not study_buttons[slot].visible:
		status.text = "Select a building with research"
		return
	var row = studies.filter(func(entry): return entry.code == study_codes[slot])[0]
	if study_buttons[slot].disabled:
		status.text = row.name + " unavailable now"
	elif affordable(row.price):
		status.text = "Studying " + row.name if map.sim.study(focus,row.code) else row.name + " unavailable now"
	refresh()

# One mage of the spell's type casts it: the one closest to the cursor with the
# mana. With Shift it casts where the orders ahead of the selection end.
func cast(code):
	var row = spell_book.filter(func(entry): return entry.code == code)[0]
	if not map.selected.any(func(actor): return actor.get_meta("role","") == row.caster):
		status.text = "Select a " + row.caster
		return
	var p = ground(map.get_viewport().get_mouse_position())
	var x = roundi(p.x*100) if p != null else 0
	var z = roundi(p.z*100) if p != null else 0
	if queued():
		status.text = (row.name + " next") if map.sim.queue_cast(map.selected_ids(),code,x,z) else "Nobody can cast " + row.name
		map.markers.refresh()
	elif map.sim.cast_one(map.selected_ids(),code,x,z):
		status.text = "Healing the group" if code == "HEAL" else row.name + " cast"
	else:
		status.text = "No one hurt nearby, or not enough mana" if code == "HEAL" else "No one in reach, or not enough mana"
	refresh()

# Steps through the twelve pairs: Gold → Metal, Gold → Stone, ... Crystal → Stone.
func cycle_trade():
	var i = TRADE_KINDS.find(trade_get)
	while true:
		i += 1
		if i == TRADE_KINDS.size():
			i = 0
			trade_pay = TRADE_KINDS[(TRADE_KINDS.find(trade_pay)+1) % TRADE_KINDS.size()]
		if TRADE_KINDS[i] != trade_pay:
			break
	trade_get = TRADE_KINDS[i]
	update_sites()

# Sell 100 at the Market for half as much of another resource, or 500 with Shift.
func trade(many = null):
	if many == null:
		many = queued()
	var amount = 500 if many else 100
	var before = map.sim.economy()[trade_get]
	if map.sim.trade(trade_pay,trade_get,amount):
		status.text = "Sold %d %s for %d %s" % [amount,trade_pay,map.sim.economy()[trade_get]-before,trade_get]
	else:
		status.text = "Need %d %s" % [amount,trade_pay]
	refresh()

static func percent(left, total) -> int:
	return 100 - ceili(left * 100.0 / maxi(1,total))

static func cost(price) -> String:
	var parts = []
	for kind in COLORS:
		if price[kind]:
			parts.append("%d %s" % [price[kind],kind])
	return " + ".join(parts)

# Explains what is missing when the stock is too low.
func affordable(price) -> bool:
	var wallet = map.sim.economy()
	for kind in price:
		if wallet[kind] < price[kind]:
			status.text = "Need " + cost(price).replace(" + "," and ")
			return false
	return true

func select_site(point):
	focus_site(site_at(point))
	if not focus:
		inspected_mine = mine_at(point)
		show_mine_status()

func focus_site(id):
	inspected_mine = -1
	page = 0
	focus = id
	status.text = "Select a unit or building" if not focus else "Choose what to train" if recruits.has(focused_kind()) else focused_kind().capitalize()
	if focused_tower():
		status.text = "Right-click an enemy to attack it  ·  Send units here to garrison"
	elif focused_kind() == "gate":
		status.text = "Gate  ·  Your units pass, enemies do not  ·  F1 locks it"
	update_sites()

func plant_flag(target):
	if focus and map.sim.rally(focus,roundi(target.x*100),roundi(target.z*100)):
		status.text = "Recruits will gather here  ·  Right-click the building to remove the flag"

func remove_flag():
	map.sim.clear_rally(focus)
	status.text = "Flag removed"

func resume_site(point, queued := false):
	var site = site_at(point)
	if not site or not map.sim.sites()[site][0]:
		return false
	if queued:
		if not map.sim.queue_resume(map.selected_ids(),site):
			return false
		status.text = "Build this site next"
		return true
	status.text = "Construction resumed" if map.sim.resume_build(constructor(),site) else "Select a Peasant or your Hero to resume"
	return true

# Repair: the F-key waits for a click on a damaged building of yours.
func begin_repair():
	cancel()
	if not constructor():
		status.text = "Select a Peasant or your Hero to repair"
		return
	targeting_repair = true
	status.text = "Click a damaged building of yours to repair it  ·  Shift queues it"

# Peasants and the Hero mend a damaged building of their own. False when the
# point holds no such building, so a right-click can mean something else.
func repair_site(point, queued_order := false):
	var site = site_at(point)
	# A right-click repairs with Peasants; the Hero repairs by the command.
	var worker = constructor() if targeting_repair else builder()
	if not site or not worker or map.sim.sites()[site][0]:
		return false
	var bar = map.actors.get_node(str(site)).get_node_or_null("Health")
	if not bar or bar.value >= bar.max_value:
		if not targeting_repair:
			return false
		status.text = "Nothing to repair"
		return true
	var order = map.sim.queue_repair if queued_order else map.sim.repair_group
	if not order.call(map.selected_ids(),site):
		status.text = "Cannot reach it"
		return true
	status.text = "Repair it next" if queued_order else "Repairing  ·  Free"
	map.markers.refresh()
	return true

func upgrade():
	if not upgrade_button.visible or not focus:
		status.text = "Select your Palace or Eyrie"
	elif upgrade_button.disabled:
		status.text = "Upgrade unavailable for " + focused_kind().capitalize()
	else:
		status.text = "Upgrade started" if map.sim.upgrade(focus) else "Insufficient resources"
	refresh()

# The queue of the selected building, first six, and its repeat cycle (T113).
func update_queue(line, cycle, sites):
	dock.queue_row.visible = focus != 0 and not (line.is_empty() and cycle.is_empty())
	for i in dock.QUEUE_SHOWN:
		var slot = dock.queue_slots[i]
		slot.visible = i < line.size()
		if slot.visible:
			var work = sites[focus]
			slot.text = " %s%s " % [line[i],"  %d%%" % percent(work[2],work[5]) if i == 0 and work[2] else ""]
	dock.queue_more.visible = line.size() > dock.QUEUE_SHOWN
	dock.queue_more.text = "+%d" % (line.size()-dock.QUEUE_SHOWN)
	dock.cycle_icon.visible = not cycle.is_empty()
	dock.cycle_text.visible = not cycle.is_empty()
	dock.cycle_text.text = "Repeat  " + " → ".join(cycle)
	dock.cycle_text.tooltip_text = "Trained in this order when the queue runs empty, each paid as it starts"

func queue_hint():
	status.text = "Right-click a queued unit to remove it  ·  Backspace removes the last"

func queue_click(event, index):
	if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_RIGHT:
		dequeue(index)

# Takes a queued unit out of the selected building; its price comes back.
func dequeue(index):
	var line = map.sim.production(focus) if focus else []
	if index < 0 or index >= line.size():
		status.text = "Nothing queued"
	elif map.sim.unqueue(focus,index):
		status.text = "%s removed from the queue  ·  Price returned" % line[index]
	refresh()

func recruit(role):
	var site = ""
	var price = {}
	# A Dragon comes from an Eyrie or a Dragon Temple: prefer the one selected.
	for kind in recruits:
		for row in recruits[kind]:
			if row.role == role and site != focused_kind():
				site = kind
				price = row.price
	if focused_kind() != site:
		status.text = "Select your " + site.capitalize()
		return
	if repeating():
		if map.sim.toggle_repeat(focus,role):
			var on = role in map.sim.repeating(focus)
			status.text = ("%s on repeat" if on else "%s off repeat  ·  Stops after the unit under way") % role
		else:
			status.text = "Cannot repeat " + role
		refresh()
		return
	var work = map.sim.sites()[focus]
	var lack = map.sim.missing(role,focus)
	if work[4]:
		status.text = site.capitalize() + " upgrading"
	elif work[0]:
		status.text = "Construction in progress"
	elif work[1] >= map.sim.max_queue():
		status.text = "Queue full  ·  %d units" % work[1]
	elif lack:
		status.text = lack if lack.begins_with("Only") else "%s requires %s" % [role,lack]
	elif affordable(price) and map.sim.recruit(focus,role):
		status.text = role + " queued"
	refresh()
