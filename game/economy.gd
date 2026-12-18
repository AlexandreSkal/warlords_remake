extends CanvasLayer

const Models = preload("res://visuals/models.gd")
const COLORS = {"gold":"ffcc53", "stone":"c9d4df", "metal":"ff9972", "crystal":"c5a1ff"}
var counters = {}
var deposits = []
var status := Label.new()
var map
var ghost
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
# P builds a Palace with a Peasant or Hero selected, and trains a Peasant at a Palace.
const BUILD_KEYS = {"palace":KEY_P,"barracks":KEY_B,"smithy":KEY_K,"archery range":KEY_E,"stables":KEY_H,
	"market":KEY_M,"cathedral":KEY_X,"library":KEY_I,"tower":KEY_R,"eyrie":KEY_Y,"wall":KEY_J}
var recruits = {} # By kind of building, rows of {role, price, button}
var catalog = {}
var unload_button: Button
var seats = [] # One button for each unit inside the selected tower
var modes = {}
var column = false
const MODES = {KEY_G:"Aggressive",KEY_F:"Defensive",KEY_L:"Line",KEY_C:"Column"}
const RESEARCH_KEYS = [KEY_Q,KEY_Z,KEY_O] # One per research a building offers at a time
const TRADE_KINDS = ["gold","metal","stone","crystal"]
var studies = []         # Every research, from the simulation
var study_buttons = []
var study_codes = []     # The research behind each visible button
var trade_pay = "gold"
var trade_get = "metal"
var pair_button: Button
var trade_button: Button
var spell_buttons = [] # Q, then Z: each selected mage casts its spell in that slot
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
	# The Palace founds the base, so it leads the command row (T102).
	for kind in BUILD_KEYS:
		build_actions[kind] = action_button(footer if kind == "palace" else palette,"",begin.bind(kind))
		build_actions[kind].add_theme_font_size_override("font_size",11)
	unload_button = action_button(footer," N  Unload all ",unload)
	for i in 4:
		seats.append(action_button(footer,"",leave_seat.bind(i)))
		seats[i].tooltip_text = "Send this unit out"
	for entry in map.sim.recruits():
		if not recruits.has(entry.site):
			recruits[entry.site] = []
		var shortcut = "P" if entry.site == "palace" else str(recruits[entry.site].size()+1)
		entry.label = " %s  %s\n" % [shortcut,entry.role]
		entry.button = action_button(footer,"",recruit.bind(entry.role))
		recruits[entry.site].append(entry)
	studies = map.sim.researches()
	for i in RESEARCH_KEYS.size():
		study_buttons.append(action_button(footer,"",study.bind(i)))
		study_codes.append("")
	pair_button = action_button(footer,"",cycle_trade)
	pair_button.tooltip_text = "Choose what to sell and what to get"
	trade_button = action_button(footer,"",trade)
	trade_button.tooltip_text = "Hold Shift to sell 500"
	spell_book = map.sim.spells()
	for slot in 2:
		spell_buttons.append(action_button(footer,"",cast.bind(slot)))
	upgrade_button = action_button(footer,"Upgrade",upgrade)
	convert_button = action_button(footer,"V  Convert",convert_mines)
	raze_button = action_button(footer," T  Attack mine ",target_mine)
	convert_button.tooltip_text = "Take the mines within reach"
	for code in MODES:
		var button = action_button(dock.tactics,OS.get_keycode_string(code)+"  "+MODES[code],tactical.bind(code))
		button.name = MODES[code]
		button.toggle_mode = true
		modes[code] = button
	modes[KEY_G].tooltip_text = "Seek nearby enemies when idle"
	modes[KEY_F].tooltip_text = "End pursuit and retaliate in range"
	modes[KEY_L].tooltip_text = "Move side by side"
	modes[KEY_C].tooltip_text = "Move in single file"
	ghost = Models.ring(map,2,2,0.05,Vector3.ZERO,"ffffff",32)
	ghost.material_override.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	ghost.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF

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
		node.position = Vector3(row[1],0,row[2])
		Models.mine(node,COLORS[row[0]],row[4])
		node.add_child(Models.health_bar(false,row[9]))
		node.visible = false
		deposits.append(node)
	status.text = "Select your Hero and press V to convert the mines around you"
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
		var radius = center.distance_to(map.camera.unproject_position(node.position + Vector3.UP*0.4 + map.camera.basis.x))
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
	row.add_child(button)
	return button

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
	var size = catalog[kind].radius / 2.0
	ghost.scale = Vector3(size,1,size)
	clear_sections()
	placing = kind
	ghost.visible = true
	status.text = "Place " + kind + "  ·  Left click to build  ·  Esc to cancel"
	preview(map.get_viewport().get_mouse_position())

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
	clear_sections()
	placing = ""
	ghost.visible = false

func ground(point):
	return Plane(Vector3.UP,0).intersects_ray(map.camera.project_ray_origin(point),map.camera.project_ray_normal(point))

func preview(point):
	var p = ground(point)
	if p == null:
		return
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
			sections[i].position = Vector3(pos.x,12,pos.y)/100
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
	ghost.position = p + Vector3.UP * 0.12
	var allowed = map.sim.can_build(constructor(),placing,roundi(p.x*100),roundi(p.z*100))
	ghost.material_override.albedo_color = Color("34f7ae99" if allowed else "ff435d99")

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
	if event is InputEventKey and event.pressed and not event.echo:
		if event.keycode in MODES:
			tactical(event.keycode)
			return true
		match event.keycode:
			KEY_U: upgrade()
			KEY_V: convert_mines()
			KEY_T: target_mine()
			KEY_PERIOD: next_idle()
			KEY_1, KEY_2, KEY_3, KEY_4:
				if recruiting(event.keycode-KEY_0):
					recruit(recruits[focused_kind()][event.keycode-KEY_1].role)
				return true
			KEY_P:
				if not palette.visible:
					recruit("Peasant")
			KEY_Z, KEY_O:
				if event.keycode == KEY_Z and spell_buttons[1].visible:
					cast(1)
				elif not trade_button.visible:
					study(RESEARCH_KEYS.find(event.keycode))
				elif event.keycode == KEY_O:
					cycle_trade()
				else:
					trade(event.shift_pressed)
				return true
			KEY_Q:
				if spell_buttons[0].visible:
					cast(0)
				else:
					study(0)
			KEY_N: unload()
			KEY_ESCAPE:
				cancel()
				status.text = "Placement cancelled"
		if event.keycode in BUILD_KEYS.values() and (event.keycode != KEY_P or palette.visible):
			begin(BUILD_KEYS.find_key(event.keycode))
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
			if p != null:
				var x = roundi(p.x*100)
				var z = roundi(p.z*100)
				if placing == "wall":
					if event.pressed:
						wall_start = Vector2i(x,z)
						preview(event.position)
						return true
					placed = map.sim.build_wall(map.selected_ids(),wall_start.x,wall_start.y,x,z,event.shift_pressed) > 0
					clear_sections()
					ghost.show()
				else:
					placed = map.sim.queue_build(map.selected_ids(),placing,x,z) if event.shift_pressed else map.sim.build(constructor(),placing,x,z)
			if placed:
				status.text = ("Build %s next" if event.shift_pressed else "Building %s") % placing
				cancel()
				map.markers.refresh()
			else:
				status.text = "Site blocked  ·  Choose open ground"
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
	for i in seats.size():
		seats[i].visible = i < crew.size()
		if seats[i].visible:
			seats[i].text = " %s\n%d HP " % [crew[i][7],crew[i][5]]
	# Peasants and the Hero build (T102). The Hero alone gets the building menu
	# and keeps Convert and Attack mine; its stance keys still work.
	var labourers = builder()!=0 and units.all(func(actor): return actor.get_meta("role") == "Peasant")
	palette.visible = labourers or (units.size() == 1 and hero()!=0)
	for build in build_actions:
		var locked = catalog[build].palace > 1 and map.sim.level() < catalog[build].palace
		build_actions[build].disabled = locked
		build_actions[build].text = " %s  %s\n%s " % [OS.get_keycode_string(BUILD_KEYS[build]),build.capitalize(),
			"Palace Lv %d" % catalog[build].palace if locked else cost(catalog[build].price)]
	for slot in spell_buttons.size():
		var rows = slot_spells(units,slot)
		var button = spell_buttons[slot]
		button.visible = not focus and not rows.is_empty()
		if button.visible:
			var most = 0
			for actor in units:
				most = maxi(most,map.sim.mana(int(str(actor.name))))
			button.text = " %s  %s\n%d mana " % ["Q" if slot == 0 else "Z",
				"  ·  ".join(rows.map(func(row): return "%s %d" % [row.name,row.mana])),most]
			button.tooltip_text = "\n".join(rows.map(func(row): return "%s: %s" % [row.name,row.summary]))
	var claimer = converter()
	raze_button.visible = not units.is_empty() and not labourers
	build_actions.palace.visible = palette.visible
	dock.actions.visible = focus!=0 or claimer!=0 or raze_button.visible or palette.visible
	dock.tactics.visible = not units.is_empty() and not palette.visible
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
	if claimer:
		var busy = map.sim.converting(claimer)
		var count = map.sim.convertible(claimer)
		convert_button.disabled = busy or count == 0
		convert_button.text = " V  Converting  ·  %d%% " % map.sim.conversion(claimer) if busy else " V  Convert  ·  %d in reach " % count
	for site in recruits:
		for row in recruits[site]:
			row.button.visible = kind == site
			if kind == site:
				var lack = map.sim.missing(row.role,focus)
				var work = sites[focus]
				row.button.text = row.label + (lack if lack else cost(row.price)) + " "
				row.button.tooltip_text = "Requires " + lack if lack else ""
				row.button.disabled = lack != "" or work[0] > 0 or work[1] >= 5 or work[4] > 0 or map.sim.converting(focus)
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
				upgrade_button.text = " %s Lv %d  ·  Maximum " % [kind.capitalize(),level]
				if not maximum:
					var next = levels[level-1]
					upgrade_button.text = " U  %s Lv %d\n%s " % [kind.capitalize(),level+1,"Palace Lv %d" % next.palace if locked else cost(next.price)]
				if remaining:
					upgrade_button.text = " Upgrading  ·  %d%% " % percent(remaining,sites[id][5])
		if sites[id][1] > 0:
			var progress = "%d%%" % percent(sites[id][2],sites[id][5]) if sites[id][2] else "Exit blocked"
			badge.text = "%d queued  ·  %s" % [sites[id][1],progress]
		if ticks:
			badge.text += "  %d%%" % percent(ticks,sites[id][5])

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
		var key = OS.get_keycode_string(RESEARCH_KEYS[i])
		var low = work[3] < row.level
		button.tooltip_text = row.effect
		if work[7] == row.code:
			button.text = " %s\nStudying  ·  %d%% " % [row.name,percent(work[6],work[5])]
		else:
			button.text = " %s  %s\n%s " % [key,row.name,"%s Lv %d" % [kind.capitalize(),row.level] if low else cost(row.price)]
		button.disabled = low or work[7] != "" or work[0] > 0 or work[1] > 0 or work[4] > 0 or map.sim.converting(focus)
	var market = kind == "market" and "PTRA" in map.sim.learned()
	for button in [pair_button,trade_button]:
		button.visible = market
	if market:
		pair_button.text = " O  %s → %s " % [trade_pay.capitalize(),trade_get.capitalize()]
		trade_button.text = " Z  Sell 100\nShift 500 "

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

# The spells the selected units cast with one key slot.
func slot_spells(units, slot) -> Array:
	var roles = units.map(func(actor): return actor.get_meta("role",""))
	return spell_book.filter(func(row): return row.slot == slot and row.caster in roles)

func cast(slot):
	if not spell_buttons[slot].visible:
		status.text = "Select a mage"
		return
	var names = map.sim.cast(map.selected_ids(),slot)
	if names.is_empty():
		var healing = slot_spells(map.selected,slot).all(func(row): return row.code == "HEAL")
		status.text = "No one hurt nearby, or not enough mana" if healing else "No one in reach, or not enough mana"
	else:
		status.text = "Healing the group" if names == ["Heal Group"] else "  ·  ".join(names) + " cast"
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
		many = Input.is_key_pressed(KEY_SHIFT)
	var amount = 500 if many else 100
	var before = map.sim.economy()[trade_get]
	if map.sim.trade(trade_pay,trade_get,amount):
		status.text = "Sold %d %s for %d %s" % [amount,trade_pay,map.sim.economy()[trade_get]-before,trade_get]
	else:
		status.text = "Need %d %s" % [amount,trade_pay]
	refresh()

func recruiting(digit: int) -> bool:
	return focused_kind() != "palace" and digit >= 1 and digit <= recruits.get(focused_kind(),[]).size()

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
	focus = id
	status.text = "Select a unit or building" if not focus else "Choose what to train" if recruits.has(focused_kind()) else focused_kind().capitalize()
	if focused_tower():
		status.text = "Right-click an enemy to attack it  ·  Send units here to garrison"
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

func upgrade():
	if not upgrade_button.visible or not focus:
		status.text = "Select your Palace or Eyrie"
	elif upgrade_button.disabled:
		status.text = "Upgrade unavailable for " + focused_kind().capitalize()
	else:
		status.text = "Upgrade started" if map.sim.upgrade(focus) else "Insufficient resources"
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
	var work = map.sim.sites()[focus]
	var lack = map.sim.missing(role,focus)
	if work[4]:
		status.text = site.capitalize() + " upgrading"
	elif work[0]:
		status.text = "Construction in progress"
	elif work[1] >= 5:
		status.text = "Queue full"
	elif lack:
		status.text = lack if lack.begins_with("Only") else "%s requires %s" % [role,lack]
	elif affordable(price) and map.sim.recruit(focus,role):
		status.text = role + " queued"
	refresh()
