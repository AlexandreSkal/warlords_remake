extends CanvasLayer

# The Classic UI (T120) and the commands it gives: WBC2's layout on a
# 1920x1080 screen, scaled as a whole on smaller 16:9 screens. Top bar: army
# size, message bar, day/night and resources. Bottom left: hero portrait,
# selection panel, two gems and the 3x3 command buttons; the card dialog
# opens above them. Bottom right: the minimap. The middle stays open.
const Models = preload("res://visuals/models.gd")
const Layout = preload("res://classic_layout.gd")
const Style = preload("res://classic_style.gd")
const CardDialog = preload("res://card_dialog.gd")
const SelectionPanel = preload("res://selection_panel.gd")
const Messages = preload("res://messages.gd")
const COLORS = {"gold":"ffcc53", "metal":"ff9972", "stone":"c9d4df", "crystal":"c5a1ff"}
const MINIMAP_INSET = 22.0

# The command buttons: name, icon, key, Ctrl, tooltip. Each runs by click or key.
const COMMANDS = [
	["Attack", "attack", KEY_A, false, "Attack (A): click an enemy unit, building or mine  ·  Shift queues it"],
	["Guard", "guard", KEY_G, false, "Guard (G): click a place; the units go there and hold it"],
	["Patrol", "patrol", KEY_P, false, "Patrol (P): click a place; the units walk back and forth"],
	["Formation", "formation", KEY_F, false, "Formation (F): Line or Column for the next move"],
	["Build", "build", KEY_B, false, "Build buildings (B)"],
	["Walls", "walls", KEY_W, false, "Build walls, towers and gates (W)"],
	["Repair", "repair", KEY_E, false, "Repair (E): click a damaged building of yours  ·  Shift queues it"],
	["Convert", "convert", KEY_C, true, "Convert (Ctrl+C) the mines and buildings within reach  ·  Shift queues it"],
	["Spells", "spells", KEY_S, false, "Spells (S) of the selected mages"],
	["Mine", "mine", KEY_T, false, "Attack mine (T): click a visible mine, your own included"],
	["Produce", "produce", KEY_K, false, "Produce units and research (K)"],
	["Upgrade", "upgrade", KEY_U, false, "Upgrade (U)"],
	["Lock", "lock", KEY_L, false, "Lock or unlock the gate (L)  ·  A locked gate lets nobody through"],
	["Unload", "unload", KEY_X, false, "Unload all (X)"],
	["Pair", "pair", KEY_N, false, "Market (N): choose what to sell and what to get"],
	["Sell", "trade", KEY_M, false, "Sell 100 (M)  ·  Shift sells 500"],
	["Turn", "turn", KEY_R, false, "Turn the gate (R)  ·  Over your wall it follows the wall"],
	["Cancel", "cancel", KEY_ESCAPE, false, "Cancel (Esc)"],
]
# What a unit selection shows, in this order; nine fit.
const UNIT_COMMANDS = ["Attack", "Guard", "Patrol", "Formation", "Build", "Walls", "Repair", "Convert", "Spells", "Mine"]
const BUILD_ORDER = ["palace","barracks","smithy","archery range","stables","market","cathedral","library","eyrie"]
const WALL_ORDER = ["tower","wall","gate"]
const GRID_REACH = 8 # Cells shown on each side of the site being placed (T106)
const RESEARCH_SLOTS = 3
const TRADE_KINDS = ["gold","metal","stone","crystal"]
const UNLOCKS = {2:"Stables, Archery Range, Market",3:"Cathedral, Eyrie",4:"Library, White Mage",5:"Red Mage, Black Mage, Sirian"}
const ATTACK_NOTICE_TICKS = 300 # One "under attack" message per 15 seconds

var map
var ui := Control.new()
var regions = {}
var dialog_box := Rect2() # Where the card dialog may grow
var boxes = {} # Region rectangles for the screen, in reference pixels
var counters = {}
var deposits = []
var status := Style.label("", 20)
var army := Style.label("", 22)
var idle_button: Button
var next_button: Button
var message_button: Button
var message_text := Style.label("", 18)
var messages = Messages.new()
var panel = SelectionPanel.new()
var dialog = CardDialog.new()
var grid := GridContainer.new()
var commands = {} # Button by command name
var hero_button: Button
var hero_name := Style.label("Hero", 20, Style.GOLD)
var hero_life := Style.bar()
var aggressive_gem: Button
var defensive_gem: Button
var ghost
var grid_lines: MeshInstance3D
var wall_start = null
var sections = []
var placing = ""
var turned := false # The gate being placed runs along z (T118)
var focus := 0
var inspected_mine = -1
var targeting := "" # attack, guard, patrol, mine or repair: the next left click aims
var shift_held := false # Shift on the key that ran the current action
var ctrl_held := false  # Ctrl on the key that ran the current action
var recruits = {} # By kind of building, rows of {role, price}
var catalog = {}
var column = false
var studies = []
var trade_pay = "gold"
var trade_get = "metal"
var spell_book = []
var continuous = {} # Buildings with Continuous Production on
# What the message bar watches for.
var seen_units = {}
var site_work = {}
var levels = {}
var known_research = []
var mine_owners = []
var health_seen = {}
var last_attack_notice := -ATTACK_NOTICE_TICKS

func _ready():
	map = get_parent()
	catalog = map.sim.catalog()
	for entry in map.sim.recruits():
		if not recruits.has(entry.site):
			recruits[entry.site] = []
		recruits[entry.site].append(entry)
	studies = map.sim.researches()
	spell_book = map.sim.spells()
	ui.name = "Classic"
	ui.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(ui)
	move_child(ui, 0) # The minimap and the control groups draw over the frames
	build_top_bar()
	build_block()
	var minimap_frame = Style.framed("MinimapFrame")
	add_region("minimap", minimap_frame)
	dialog.on_pick = pick_card
	add_region("dialog", dialog)
	status.name = "Status"
	status.clip_text = true
	status.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	var shade = StyleBoxFlat.new()
	shade.bg_color = Color(0.06, 0.03, 0.01, 0.62)
	shade.set_corner_radius_all(6)
	shade.content_margin_left = 12
	status.add_theme_stylebox_override("normal", shade)
	add_region("status", status)
	setup_placement()
	get_viewport().size_changed.connect(fit)
	fit()

func add_region(id: String, control: Control):
	regions[id] = control
	ui.add_child(control)

func build_top_bar():
	var army_box = Style.framed("Army", "counter", 12, 6)
	var row = HBoxContainer.new()
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	army_box.add_child(row)
	row.add_child(icon_rect("army", 30))
	army.name = "Count"
	row.add_child(army)
	army_box.tooltip_text = "Army size: your units"
	add_region("army", army_box)
	idle_button = Style.plain_button("")
	idle_button.name = "Idle"
	idle_button.tooltip_text = "Press . to find the next idle Peasant"
	idle_button.pressed.connect(next_idle)
	add_region("idle", idle_button)
	next_button = Style.plain_button("Tab")
	next_button.name = "NextProduction"
	next_button.tooltip_text = "Next production building (Tab)"
	next_button.pressed.connect(next_production)
	add_region("next", next_button)
	message_button = Style.plain_button("")
	message_button.name = "Messages"
	message_button.tooltip_text = "Space: go to the last message; again for older ones"
	message_button.pressed.connect(next_message)
	message_button.add_child(message_text)
	message_text.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	message_text.offset_left = 16
	message_text.offset_right = -16
	message_text.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	message_text.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	message_text.clip_text = true
	add_region("message", message_button)
	add_region("daynight", Style.framed("Daylight", "counter", 12, 6))
	var resources = HBoxContainer.new()
	resources.name = "Resources"
	resources.add_theme_constant_override("separation", 4)
	resources.mouse_filter = Control.MOUSE_FILTER_IGNORE
	for kind in COLORS:
		var slot = Style.framed(kind.capitalize(), "counter", 12, 6)
		slot.tooltip_text = kind.capitalize()
		slot.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		var line = HBoxContainer.new()
		line.mouse_filter = Control.MOUSE_FILTER_IGNORE
		slot.add_child(line)
		line.add_child(icon_rect(kind, 28))
		counters[kind] = Style.label("", 22, Color(COLORS[kind]))
		line.add_child(counters[kind])
		resources.add_child(slot)
	add_region("resources", resources)
	var notice = Control.new()
	notice.name = "Notice"
	notice.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_region("notice", notice)

func icon_rect(art: String, size: float) -> TextureRect:
	var image = TextureRect.new()
	image.texture = Style.texture("icon_" + art)
	image.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	image.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	image.custom_minimum_size = Vector2(size, size)
	image.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return image

func build_block():
	add_region("block", Style.framed("Block"))
	# Hero portrait, always shown: click selects the Hero, again centres it (H).
	var portrait = Style.framed("Portrait", "panel", 10, 10)
	var column_box = VBoxContainer.new()
	column_box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	portrait.add_child(column_box)
	hero_button = Button.new()
	hero_button.name = "Hero"
	hero_button.focus_mode = Control.FOCUS_NONE
	hero_button.icon = Style.texture("hero")
	hero_button.expand_icon = true
	hero_button.size_flags_vertical = Control.SIZE_EXPAND_FILL
	hero_button.tooltip_text = "Your Hero (H): click selects it, again centres it"
	for state in ["normal", "hover", "pressed", "focus", "disabled"]:
		hero_button.add_theme_stylebox_override(state, StyleBoxEmpty.new())
	hero_button.pressed.connect(select_hero)
	column_box.add_child(hero_button)
	hero_name.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	column_box.add_child(hero_name)
	column_box.add_child(hero_life)
	add_region("portrait", portrait)
	add_region("selection", panel)
	panel.destroy_button.pressed.connect(destroy)
	panel.continuous.toggled.connect(func(_on): toggle_continuous())
	for i in panel.queue_slots.size():
		panel.queue_slots[i].pressed.connect(queue_hint)
		panel.queue_slots[i].gui_input.connect(queue_click.bind(i))
	for i in panel.seats.size():
		panel.seats[i].pressed.connect(leave_seat.bind(i))
	for portrait_button in panel.portraits:
		portrait_button.pressed.connect(func(): select_only(portrait_button.get_meta("id", 0)))
	# Two gems: red Aggressive (V), blue Defensive (D).
	var gems = VBoxContainer.new()
	gems.name = "Gems"
	gems.alignment = BoxContainer.ALIGNMENT_CENTER
	gems.add_theme_constant_override("separation", 70)
	gems.mouse_filter = Control.MOUSE_FILTER_IGNORE
	aggressive_gem = gem_button("Aggressive", "gem_red", "Aggressive (V): seek nearby enemies when idle", set_stance.bind(true))
	defensive_gem = gem_button("Defensive", "gem_blue", "Defensive (D): hold the place and retaliate in range", set_stance.bind(false))
	gems.add_child(aggressive_gem)
	gems.add_child(defensive_gem)
	add_region("gems", gems)
	grid.name = "Commands"
	grid.columns = 3
	grid.add_theme_constant_override("h_separation", 12)
	grid.add_theme_constant_override("v_separation", 12)
	grid.mouse_filter = Control.MOUSE_FILTER_IGNORE
	for spec in COMMANDS:
		var text = ("^" if spec[3] else "") + ("Esc" if spec[2] == KEY_ESCAPE else OS.get_keycode_string(spec[2]))
		var button = Style.round_button(spec[0], spec[1], text)
		button.tooltip_text = spec[4]
		button.set_meta("key", spec[2])
		button.set_meta("ctrl", spec[3])
		button.pressed.connect(run_command.bind(spec[0]))
		button.visible = false
		grid.add_child(button)
		commands[spec[0]] = button
	add_region("commands", grid)

func gem_button(id: String, art: String, tip: String, action: Callable) -> Button:
	var button = Button.new()
	button.name = id
	button.focus_mode = Control.FOCUS_NONE
	button.toggle_mode = true
	button.icon = Style.texture(art)
	button.expand_icon = true
	button.custom_minimum_size = Vector2(46, 46)
	button.tooltip_text = tip
	for state in ["normal", "hover", "pressed", "hover_pressed", "focus", "disabled"]:
		button.add_theme_stylebox_override(state, StyleBoxEmpty.new())
	button.add_theme_color_override("icon_normal_color", Color(0.55, 0.55, 0.6))
	button.add_theme_color_override("icon_hover_color", Color(0.9, 0.9, 0.9))
	button.add_theme_color_override("icon_pressed_color", Color(1.25, 1.25, 1.25))
	button.add_theme_color_override("icon_hover_pressed_color", Color(1.4, 1.4, 1.4))
	button.add_theme_color_override("icon_disabled_color", Color(0.3, 0.3, 0.3))
	# Pressing shows the stance chosen; refresh sets the state, not the click.
	button.pressed.connect(func():
		button.set_pressed_no_signal(not button.button_pressed)
		action.call())
	return button

func setup_placement():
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

# The day/night label and the match notice live in the top bar.
func attach_clock(match_ui):
	for pair in [[match_ui.daylight, regions.daynight], [match_ui.timer, regions.notice]]:
		var item: Label = pair[0]
		item.reparent(pair[1], false)
		item.position = Vector2.ZERO
		item.add_theme_font_size_override("font_size", 18)
		item.clip_text = true # Keeps its region whatever the text
		item.add_theme_stylebox_override("normal", StyleBoxEmpty.new())
		item.add_theme_color_override("font_outline_color", Style.INK)
		item.add_theme_constant_override("outline_size", 4)
		item.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER if pair[1] == regions.daynight else HORIZONTAL_ALIGNMENT_RIGHT
		if pair[1] == regions.notice:
			item.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)

# The whole UI scales with the screen height; 1920x1080 is the reference.
func fit():
	var screen = get_viewport().get_visible_rect().size
	var factor = Layout.scale_for(screen)
	scale = Vector2(factor, factor)
	var room = Layout.area(screen)
	ui.position = Vector2.ZERO
	ui.size = room
	for id in regions:
		var box = Layout.rect(id, room)
		boxes[id] = box
		regions[id].position = box.position
		regions[id].size = box.size
	dialog_box = Layout.rect("dialog", room)
	dialog.fit_to(dialog_box)
	var minimap = get_node_or_null("Minimap")
	if minimap:
		var box = Layout.rect("minimap", room).grow(-MINIMAP_INSET)
		minimap.position = box.position
		minimap.size = box.size
	var groups = get_node_or_null("Groups")
	if groups:
		var box = Layout.rect("groups", room)
		groups.position = box.position
		groups.size = box.size

# The control that fills a region of the layout (classic_layout.gd).
func region(id: String) -> Control:
	if id == "groups":
		return get_node("Groups")
	return regions[id]

func restart():
	column = false
	trade_pay = "gold"
	trade_get = "metal"
	focus = 0
	continuous.clear()
	close_dialog()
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
	messages.clear()
	seen_units.clear()
	site_work.clear()
	levels.clear()
	health_seen.clear()
	known_research = map.sim.learned()
	mine_owners = map.sim.mine_view().map(func(row): return row[5])
	last_attack_notice = -ATTACK_NOTICE_TICKS
	for row in map.sim.snapshot():
		if row[4] == 1 and row[1] == "unit":
			seen_units[row[0]] = true
	status.text = "Select your Hero and press Ctrl+C to convert the mines around you"
	refresh()

func refresh():
	watch()
	update_sites()
	var wallet = map.sim.economy()
	for kind in counters:
		counters[kind].text = str(wallet[kind])
	var idle = map.sim.idle_peasants().size()
	idle_button.visible = idle > 0
	idle_button.text = ".  Idle %d" % idle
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

# Events for the message bar: recruits ready, buildings done, upgrades and
# research complete, mines taken or lost, your side under attack.
func watch():
	var tick = map.sim.tick()
	var sites = map.sim.sites()
	for actor in map.actors.get_children():
		if actor.get_meta("team",0) != 1:
			continue
		var id = int(str(actor.name))
		var bar = actor.get_node_or_null("Health")
		if actor.has_node("Selected") and not seen_units.has(id):
			seen_units[id] = true
			messages.post("%s ready" % actor.get_meta("role",""), actor.position)
		if bar:
			if bar.value < health_seen.get(id, bar.value) and tick - last_attack_notice >= ATTACK_NOTICE_TICKS:
				last_attack_notice = tick
				messages.post("%s under attack" % (actor.get_meta("role") if actor.has_node("Selected") else actor.get_meta("kind","").capitalize()), actor.position)
			health_seen[id] = bar.value
		if sites.has(id):
			var kind = actor.get_meta("kind","").capitalize()
			if site_work.get(id, 0) > 0 and sites[id][0] == 0:
				messages.post("%s complete" % kind, actor.position)
			site_work[id] = sites[id][0]
			if levels.has(id) and sites[id][3] > levels[id]:
				messages.post("%s reaches level %d" % [kind, sites[id][3]], actor.position)
			levels[id] = sites[id][3]
	var learned = map.sim.learned()
	for code in learned:
		if code not in known_research:
			var rows = studies.filter(func(row): return row.code == code)
			var place = map.actors.get_node(str(focus)).position if focus and map.actors.has_node(str(focus)) else Vector3.ZERO
			messages.post("%s learned" % (rows[0].name if rows else code), place)
	known_research = learned
	var mines = map.sim.mine_view()
	for i in mines.size():
		var owner = mines[i][5]
		if i < mine_owners.size() and owner != mine_owners[i] and i < deposits.size():
			if owner == 1:
				messages.post("%s mine taken" % mines[i][0].capitalize(), deposits[i].position)
			elif mine_owners[i] == 1:
				messages.post("%s mine lost" % mines[i][0].capitalize(), deposits[i].position)
	mine_owners = mines.map(func(row): return row[5])
	show_message()

func show_message():
	var entry = messages.shown()
	message_text.text = entry.text if not entry.is_empty() else "No messages"
	if messages.cursor >= 0:
		# Counted back from the newest: 1 is the last message.
		message_text.text += "   (%d of %d)" % [messages.entries.size() - messages.cursor, messages.entries.size()]

# Space or a click on the bar: the camera goes to the last message, then older ones.
func next_message():
	var entry = messages.cycle()
	if entry.is_empty():
		status.text = "No messages yet"
		return
	map.look_at_ground(entry.place)
	show_message()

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
	status.text = memory + mine.get_meta("heading","") + "  ·  " + mine.get_meta("details","")
	if map.selected.is_empty() and not focus:
		panel.show_mine(mine.get_meta("heading",""), memory + mine.get_meta("details",""))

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
func use_mine(point, queued_order := false):
	var index = mine_at(point)
	if index < 0:
		return false
	var row = map.sim.mine_view()[index]
	if row[8]:
		display_mine_stock(deposits[index])
		return true
	var kind = row[0]
	# An enemy mine is attacked, like an enemy building.
	if deposits[index].get_meta("team",0) > 1:
		var raze = map.sim.queue_attack_mine if queued_order else map.sim.attack_mine_group
		if not raze.call(map.selected_ids(),index):
			return false
		status.text = ("Attack the %s mine next" if queued_order else "Attacking the %s mine") % kind
		return true
	if deposits[index].get_meta("team",0) != 1:
		if not hero():
			status.text = "Only a Hero or the Palace converts mines"
			return not queued_order and builder() != 0
		var accepted = map.sim.queue_convert(map.selected_ids(),index) if queued_order else map.sim.convert(hero(),index)
		status.text = ("Convert the %s mine next" if queued_order else "Converting the %s mine") % kind if accepted else "No route to the mine"
		return true
	if not builder():
		return false
	if queued_order:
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

func builder():
	for actor in map.selected:
		if actor.get_meta("role") == "Peasant":
			return int(actor.name)
	return 0

# Who raises buildings: a Peasant if one is selected, else the Hero (T102).
func constructor():
	return builder() if builder() else hero()

# The unit or building the Convert command applies to, or 0.
func converter():
	if hero():
		return hero()
	return focus if focus and focused_kind() == "palace" and map.sim.usable(focus) else 0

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

# A small button in the Classic style, for the control groups.
func action_button(row, title, action):
	var button = Style.plain_button(title, 18)
	button.pressed.connect(action)
	row.add_child(button)
	return button

# Whether the action under way should wait for the orders ahead (Shift).
func queued() -> bool:
	return shift_held or Input.is_key_pressed(KEY_SHIFT)

# Whether a recruit marks its type as repeating instead (Ctrl, T113).
func repeating() -> bool:
	return ctrl_held or Input.is_key_pressed(KEY_CTRL)

func run_command(id: String):
	match id:
		"Attack": begin_target("attack")
		"Guard": begin_target("guard")
		"Patrol": begin_target("patrol")
		"Formation": toggle_formation()
		"Build": open_build("build")
		"Walls": open_build("walls")
		"Repair": begin_repair()
		"Convert": convert_mines()
		"Spells": open_spells()
		"Mine": target_mine()
		"Produce": open_produce()
		"Upgrade": upgrade()
		"Lock": toggle_lock()
		"Unload": unload()
		"Pair": cycle_trade()
		"Sell": trade()
		"Turn": turn_gate()
		"Cancel":
			cancel()
			close_dialog()
			status.text = "Cancelled"

# The command a key runs, or "".
static func command_for(code: Key, ctrl: bool) -> String:
	for spec in COMMANDS:
		if spec[2] == code and spec[3] == ctrl and code != KEY_ESCAPE:
			return spec[0]
	return ""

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

# Tab: the next of your buildings that trains units, centred.
func next_production():
	var ids = map.sim.sites().keys().filter(func(id):
		var actor = map.actors.get_node_or_null(str(id))
		return actor and actor.get_meta("team") == 1 and recruits.has(actor.get_meta("kind")) and map.sim.usable(id) and map.sim.sites()[id][0] == 0)
	if ids.is_empty():
		status.text = "No production buildings"
		return
	ids.sort()
	var next = ids[(ids.find(focus) + 1) % ids.size()]
	map.select([])
	focus_site(next)
	map.look_at_ground(map.actors.get_node(str(next)).position)

func hero_actor():
	for actor in map.actors.get_children():
		if actor.get_meta("team",0) == 1 and actor.get_meta("role","") == "Hero" and actor.has_node("Selected"):
			return actor
	return null

# H or the portrait: select the Hero; if it already is, centre it.
func select_hero():
	var actor = hero_actor()
	if not actor:
		status.text = "Your Hero has fallen"
		return
	if map.selected == [actor]:
		map.look_at_ground(actor.position)
		return
	map.select([actor])

func select_only(id):
	var actor = map.actors.get_node_or_null(str(id))
	if actor:
		map.select([actor])

func set_stance(aggressive: bool):
	var units = map.selected
	if units.is_empty():
		status.text = "Select units to set their stance"
		return
	for actor in units:
		map.sim.stance(int(actor.name), aggressive)
	status.text = "Aggressive  ·  Seek nearby enemies when idle" if aggressive else "Defensive  ·  Hold the place and retaliate in range"
	update_sites()

func toggle_formation():
	if map.selected.is_empty():
		status.text = "Select units to choose their formation"
		return
	column = not column
	status.text = ("Column" if column else "Line") + "  ·  Right-click ground to move"
	update_sites()

# Ctrl+D: your selected units (never the Hero) or building fall at once.
func destroy():
	var ids = map.selected_ids() if not map.selected.is_empty() else ([focus] if focus and focused_team() == 1 else [])
	if ids.is_empty():
		status.text = "Select your units or a building of yours to destroy"
		return
	var count = map.sim.destroy(ids)
	status.text = "Destroyed %d" % count if count else "The Hero cannot be destroyed"
	update_sites()

func focused_team() -> int:
	var actor = map.actors.get_node_or_null(str(focus)) if focus else null
	return actor.get_meta("team",0) if actor else 0

func begin_target(mode: String):
	cancel()
	close_dialog()
	if map.selected.is_empty():
		status.text = "Select units first"
		return
	targeting = mode
	status.text = {"attack":"Attack  ·  Click an enemy unit, building or mine  ·  Right-click cancels",
		"guard":"Guard  ·  Click the place to hold",
		"patrol":"Patrol  ·  Click the far end of the round"}[mode]
	update_sites()

func target_mine():
	cancel()
	close_dialog()
	if not map.selected.is_empty():
		targeting = "mine"
		status.text = "Click a visible mine to attack it, including your own"
		update_sites()

# Repair: the command waits for a click on a damaged building of yours.
func begin_repair():
	cancel()
	close_dialog()
	if not constructor():
		status.text = "Select a Peasant or your Hero to repair"
		return
	targeting = "repair"
	status.text = "Click a damaged building of yours to repair it  ·  Shift queues it"
	update_sites()

# A left click while a command aims: attack, guard or patrol there.
func aim(mode: String, point: Vector2, queued_order: bool) -> bool:
	var ids = map.selected_ids()
	if mode == "attack":
		var enemy = map.pick_unit(point, true)
		if enemy:
			var attack = map.sim.queue_attack if queued_order else map.sim.attack_group
			status.text = "Attacking" if attack.call(ids, int(str(enemy.name))) else "Cannot reach that target"
			return true
		var index = mine_at(point)
		if index >= 0:
			var raze = map.sim.queue_attack_mine if queued_order else map.sim.attack_mine_group
			status.text = ("Attacking the %s mine" % map.sim.mine_view()[index][0]) if raze.call(ids, index) else "Cannot attack that mine"
			return true
	var spot = ground(point)
	if spot == null:
		return false
	match mode:
		"attack":
			for id in ids:
				map.sim.stance(id, true)
			map.march(spot, queued_order)
			status.text = "Advancing  ·  They attack the enemies they meet"
		"guard":
			for id in ids:
				map.sim.stance(id, false)
			map.march(spot, queued_order)
			status.text = "Guarding that place"
		"patrol":
			var ok = map.sim.patrol(ids, roundi(spot.x*100), roundi(spot.z*100), column)
			status.text = "Patrolling" if ok else "No way there"
			map.markers.refresh()
	return true

func begin(kind):
	if not constructor():
		status.text = "Select a Peasant or your Hero to build"
		return
	if map.sim.level() < catalog[kind].palace and catalog[kind].palace > 1:
		status.text = "%s requires Palace Lv %d" % [kind.capitalize(),catalog[kind].palace]
		return
	if not affordable(catalog[kind].price):
		return
	close_dialog()
	cancel()
	placing = kind
	turned = false
	shape_ghost(false)
	ghost.visible = true
	status.text = placement_hint()
	preview(map.get_viewport().get_mouse_position())
	update_sites()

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

# R or the Turn button: the gate runs the other way on free ground.
func turn_gate():
	if not long(placing):
		status.text = "Only a gate being placed turns"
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

# Ends placement and aiming; the dialog stays.
func cancel():
	inspected_mine = -1
	targeting = ""
	clear_sections()
	placing = ""
	if ghost:
		ghost.visible = false
		grid_lines.visible = false

# Placement, aiming or a dialog in progress: Esc ends it before the menu opens.
func busy() -> bool:
	return not placing.is_empty() or targeting != "" or dialog.visible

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

func handle(event):
	if event is InputEventKey and event.pressed and not event.echo:
		return key(event)
	if targeting != "" and event is InputEventMouseButton and event.pressed \
			and event.button_index in [MOUSE_BUTTON_LEFT, MOUSE_BUTTON_RIGHT]:
		var mode = targeting
		var left = event.button_index == MOUSE_BUTTON_LEFT
		match mode:
			"mine":
				cancel()
				var index = mine_at(event.position)
				var count = 0
				if left and index >= 0:
					for id in map.selected_ids():
						count += int(map.sim.attack_mine(id,index))
				status.text = "Attacking mine" if count else "Mine attack cancelled"
			"repair":
				var done = left and repair_site(event.position,event.shift_pressed)
				cancel()
				if not done:
					status.text = "Repair cancelled"
			_:
				cancel()
				if not (left and aim(mode, event.position, event.shift_pressed)):
					status.text = mode.capitalize() + " cancelled"
		update_sites()
		return true
	if placing.is_empty():
		return false
	if event is InputEventMouseMotion:
		preview(event.position)
	if event is InputEventMouseButton and (event.pressed or wall_start != null):
		if event.button_index == MOUSE_BUTTON_RIGHT:
			cancel()
			status.text = "Placement cancelled"
			update_sites()
		elif event.button_index == MOUSE_BUTTON_LEFT:
			place(event)
		else:
			return false
	return true

func place(event):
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
				return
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
		update_sites()
	else:
		status.text = reason

# Letter keys (T120). Inside an open dialog the letters pick its cards first.
# Shift and Ctrl on the key count as held while its action runs.
func key(event) -> bool:
	shift_held = event.shift_pressed
	ctrl_held = event.ctrl_pressed
	var handled = letter(event)
	shift_held = false
	ctrl_held = false
	return handled

func letter(event) -> bool:
	var code = event.keycode
	if code == KEY_ESCAPE:
		if dialog.visible:
			close_dialog()
			status.text = "Dialog closed"
		elif busy():
			cancel()
			status.text = "Placement cancelled"
			update_sites()
		else:
			return false
		return true
	if dialog.visible and code >= KEY_A and code <= KEY_Z and not event.alt_pressed \
			and not (code == KEY_O and dialog.mode == "produce") and dialog.press(code, event.ctrl_pressed):
		return true
	if event.ctrl_pressed and code == KEY_D:
		destroy()
		return true
	var id = command_for(code, event.ctrl_pressed)
	if id != "":
		run_command(id)
		return true
	if event.ctrl_pressed:
		return false
	match code:
		KEY_V: set_stance(true)
		KEY_D: set_stance(false)
		KEY_H: select_hero()
		KEY_O: toggle_continuous()
		KEY_TAB: next_production()
		KEY_SPACE: next_message()
		KEY_PERIOD: next_idle()
		KEY_BACKSPACE:
			if not focus:
				return false
			dequeue(map.sim.production(focus).size()-1)
		_:
			return false
	return true

func open_build(kind: String):
	cancel()
	if not constructor():
		close_dialog()
		status.text = "Select a Peasant or your Hero to build"
		return
	show_build_cards(kind)
	status.text = ("Buildings" if kind == "build" else "Walls, towers and gates") + "  ·  Press a card's letter or click it  ·  Esc closes"

func show_build_cards(kind: String):
	var order = BUILD_ORDER if kind == "build" else WALL_ORDER
	var keys = CardDialog.letters(order.map(func(item): return item.capitalize()))
	var rows = []
	for i in order.size():
		var building = order[i]
		var need = catalog[building].palace
		var locked = need > 1 and map.sim.level() < need
		var trains = recruits.get(building, []).map(func(row): return row.role)
		var research = studies.filter(func(row): return row.site == building).map(func(row): return row.name)
		var text = {"palace":"Founds your base: trains Peasants, converts what is in reach, levels unlock buildings",
			"tower":"Shoots enemies in range; up to four units garrison it",
			"wall":"Drag a line of sections; each section blocks the way",
			"gate":"Four cells over your wall: your units pass, enemies do not"}.get(building, "")
		if text == "":
			text = ("Trains " + ", ".join(trains) if trains else "") + ("  ·  " if trains and research else "") + \
				("Research: " + ", ".join(research) if research else "")
		rows.append({"name": building.capitalize(), "key": keys[i], "id": building, "kind": "build",
			"short": CardDialog.price_text(catalog[building].price), "cost": "Cost: " + CardDialog.price_text(catalog[building].price, true),
			"requires": "Palace level %d" % need if need > 1 else "", "disabled": locked, "description": text})
	dialog.present(kind, "Buildings" if kind == "build" else "Walls, towers and gates", rows)
	dialog.fit_to(dialog_box)

func open_spells():
	cancel()
	var rows = spell_rows()
	if rows.is_empty():
		close_dialog()
		status.text = "Select a mage to cast spells"
		return
	dialog.present("spells", "Spells", rows)
	dialog.fit_to(dialog_box)
	status.text = "Spells  ·  Press a card's letter or click it"

func spell_rows() -> Array:
	var castable = spell_book.filter(func(row): return map.selected.any(func(actor): return actor.get_meta("role","") == row.caster))
	var keys = CardDialog.letters(castable.map(func(row): return row.name))
	var rows = []
	for i in castable.size():
		var row = castable[i]
		var most = 0
		for actor in map.selected.filter(func(actor): return actor.get_meta("role","") == row.caster):
			most = maxi(most, map.sim.mana(int(str(actor.name))))
		rows.append({"name": row.name, "key": keys[i], "id": row.code, "kind": "spell",
			"short": "%d mana" % row.mana, "cost": "Mana %d  ·  best mage has %d" % [row.mana, most],
			"requires": "A " + row.caster, "disabled": false,
			"description": row.summary + "  ·  One %s casts it  ·  Shift queues it" % row.caster})
	return rows

func open_produce():
	cancel()
	var kind = focused_kind() if focus and map.sim.usable(focus) else ""
	if kind == "" or not (recruits.has(kind) or not offered(kind).is_empty()):
		close_dialog()
		status.text = "Select a building that trains units or researches"
		return
	show_produce_cards()
	status.text = "Produce  ·  Letter or click queues one  ·  Ctrl repeats it  ·  O: Continuous Production"

func show_produce_cards():
	var kind = focused_kind()
	var sites = map.sim.sites()
	var work = sites.get(focus,[0,0,0,1,0,0,0,""])
	var line = map.sim.production(focus)
	var cycle = map.sim.repeating(focus)
	var units = recruits.get(kind, [])
	var research = offered(kind)
	var names = units.map(func(row): return row.role) + research.map(func(row): return row.name)
	var keys = CardDialog.letters(names, ["o"])
	var rows = []
	for i in units.size():
		var row = units[i]
		var lack = map.sim.missing(row.role,focus)
		var count = line.count(row.role)
		rows.append({"name": row.role, "key": keys[i], "id": row.role, "kind": "recruit",
			"badge": ("  ×%d" % count if count else "") + ("  ∞" if row.role in cycle else ""),
			"short": CardDialog.price_text(row.price), "cost": "Cost: " + CardDialog.price_text(row.price, true),
			"requires": lack, "disabled": lack != "" or work[0] > 0 or work[4] > 0 or map.sim.converting(focus),
			"description": "Trained at the %s  ·  Ctrl+letter or Ctrl+click repeats it" % kind.capitalize()})
	for i in research.size():
		var row = research[i]
		var low = work[3] < row.level
		rows.append({"name": row.name, "key": keys[units.size()+i], "id": row.code, "kind": "research",
			"badge": "  %d%%" % percent(work[6],work[5]) if work[7] == row.code else "",
			"short": CardDialog.price_text(row.price), "cost": "Research: " + CardDialog.price_text(row.price, true),
			"requires": "%s level %d" % [kind.capitalize(), row.level] if low else "",
			"disabled": low or work[7] != "" or work[0] > 0 or work[1] > 0 or work[4] > 0 or map.sim.converting(focus),
			"description": row.effect})
	dialog.present("produce", kind.capitalize(), rows)
	dialog.fit_to(dialog_box)

func close_dialog():
	dialog.visible = false
	dialog.mode = ""

func pick_card(entry: Dictionary, ctrl: bool):
	match entry.kind:
		"build": begin(entry.id)
		"spell":
			cast(entry.id)
			close_dialog()
		"recruit":
			var held = ctrl_held
			ctrl_held = ctrl or held
			recruit(entry.id)
			ctrl_held = held
		"research": study(entry.id)

func update_sites():
	var sites = map.sim.sites()
	if not sites.has(focus):
		focus = 0
	map.groups.refresh()
	map.markers.refresh()
	var kind = focused_kind() if focus and map.sim.usable(focus) else ""
	describe(sites, kind)
	if inspected_mine >= 0 and deposits[inspected_mine].visible:
		display_mine_stock(deposits[inspected_mine])
	draw_gates(map.sim.gates())
	update_commands(kind)
	update_hero()
	army.text = "Army  %d" % map.actors.get_children().filter(func(actor): return actor.get_meta("team",0) == 1 and actor.has_node("Selected")).size()
	if dialog.visible:
		match dialog.mode:
			"produce":
				if recruits.has(kind) or not offered(kind).is_empty():
					show_produce_cards()
				else:
					close_dialog()
			"spells":
				var rows = spell_rows()
				if rows.is_empty():
					close_dialog()
				else:
					dialog.present("spells", "Spells", rows)
					dialog.fit_to(dialog_box)
			"build", "walls":
				if constructor():
					show_build_cards(dialog.mode)
				else:
					close_dialog()
	update_badges(sites, kind)

# The selection panel: one unit, a group, a building or a mine.
func describe(sites, kind):
	var units = map.selected
	if focus:
		var actor = map.actors.get_node(str(focus))
		var data = sites[focus]
		var bar = actor.get_node("Health")
		var title = actor.get_meta("kind").capitalize()
		if actor.get_meta("kind") in ["palace","eyrie"]:
			title += "  Lv %d" % data[3]
		var parts = []
		if data[0]:
			parts.append("Building  %d%%" % percent(data[0],data[5]))
		if data[4]:
			parts.append("Upgrading  %d%%" % percent(data[4],data[5]))
		if data[7] != "":
			parts.append("Studying  %d%%" % percent(data[6],data[5]))
		if data[1]:
			parts.append("Queue %d" % data[1])
		var tower = focused_tower()
		var crew = map.sim.crew(focus) if tower else []
		if tower:
			var arms = map.sim.tower(focus)
			parts.append("Crew %d/4\nCombat %d  ·  Damage %d" % [crew.size(), arms.combat, arms.damage])
		var gates = map.sim.gates()
		if gates.has(focus):
			parts.append("Locked" if gates[focus][2] else "Your units pass, enemies do not")
		panel.show_building(title, "  ·  ".join(parts), int(bar.value), int(bar.max_value), actor.get_meta("team"))
		var line = map.sim.production(focus) if kind else []
		var cycle = map.sim.repeating(focus) if kind else []
		panel.show_queue(recruits.has(kind), line, cycle, percent(data[2],data[5]) if data[2] else 0,
			continuous.has(focus) or not cycle.is_empty())
		panel.show_crew(crew)
		panel.destroy_button.visible = actor.get_meta("team") == 1
	elif units.size() == 1:
		panel.show_unit(units[0].get_meta("role"), map.sim.unit_stats(int(str(units[0].name))))
		panel.destroy_button.visible = units[0].get_meta("role") != "Hero"
	elif units.size() > 1:
		panel.show_group(units.map(func(actor):
			var bar = actor.get_node("Health")
			return {"id": int(str(actor.name)), "role": actor.get_meta("role"), "hp": int(bar.value), "max": int(bar.max_value)}))
		panel.destroy_button.visible = true
	else:
		panel.show_nothing("Humans", "No selection")
		panel.destroy_button.visible = false
	# Wrapped text may have grown the panel while it was laid out; it keeps its region.
	panel.size = boxes.selection.size

# The 3x3 buttons for the selection, in a fixed order; nine fit.
func update_commands(kind):
	var shown = []
	if not placing.is_empty() or targeting != "":
		if long(placing):
			shown.append("Turn")
		shown.append("Cancel")
	elif focus:
		if recruits.has(kind) or (kind != "" and not offered(kind).is_empty()):
			shown.append("Produce")
		if kind in ["palace","eyrie"]:
			shown.append("Upgrade")
		if kind == "palace":
			shown.append("Convert")
		if kind == "gate" and map.sim.gates().has(focus):
			shown.append("Lock")
		if focused_tower() and not map.sim.crew(focus).is_empty():
			shown.append("Unload")
		if kind == "market" and "PTRA" in map.sim.learned():
			shown.append_array(["Pair","Sell"])
	elif not map.selected.is_empty():
		var roles = map.selected.map(func(actor): return actor.get_meta("role",""))
		var labourers = roles.all(func(role): return role == "Peasant")
		var casters = spell_book.map(func(row): return row.caster)
		for id in UNIT_COMMANDS:
			var wanted = true
			match id:
				"Build", "Walls", "Repair": wanted = constructor() != 0
				"Convert": wanted = hero() != 0
				"Spells": wanted = roles.any(func(role): return role in casters)
				"Mine": wanted = not labourers
			if wanted and shown.size() < 9:
				shown.append(id)
	for id in commands:
		var button = commands[id]
		button.visible = id in shown
		button.disabled = false
	for i in shown.size():
		grid.move_child(commands[shown[i]], i)
	update_command_states(kind)

func update_command_states(kind):
	var sites = map.sim.sites()
	var claimer = converter()
	if claimer:
		var busy_now = map.sim.converting(claimer)
		var count = map.sim.convertible(claimer)
		# With Shift held the Hero may queue a conversion for where it will be.
		commands.Convert.disabled = (busy_now or count == 0) and not (hero() and Input.is_key_pressed(KEY_SHIFT))
		commands.Convert.tooltip_text = ("Converting  ·  %d%%" % map.sim.conversion(claimer)) if busy_now else "Convert (Ctrl+C): %d in reach" % count
	if commands.Upgrade.visible and focus:
		var data = sites[focus]
		var steps = map.sim.upgrades(kind)
		var maximum = data[3] > steps.size()
		var locked = not maximum and map.sim.level() < steps[data[3]-1].palace
		commands.Upgrade.disabled = maximum or map.sim.converting(focus) or locked or data[4] > 0 or data[1] > 0 or data[0] > 0
		if maximum:
			commands.Upgrade.tooltip_text = "%s Lv %d  ·  Maximum" % [kind.capitalize(), data[3]]
		else:
			var next = steps[data[3]-1]
			commands.Upgrade.tooltip_text = "Upgrade (U) to %s Lv %d  ·  %s" % [kind.capitalize(), data[3]+1,
				"Palace Lv %d" % next.palace if locked else CardDialog.price_text(next.price, true)]
	if commands.Lock.visible:
		commands.Lock.tooltip_text = "Unlock gate (L): let your units pass" if map.sim.gates()[focus][2] else "Lock gate (L): shut to everyone"
	commands.Pair.tooltip_text = "Market (N): %s → %s" % [trade_pay.capitalize(), trade_get.capitalize()]
	commands.Formation.tooltip_text = "Formation (F): %s now  ·  F switches to %s" % (["Column","Line"] if column else ["Line","Column"])
	var units = map.selected
	var attacking = 0
	for actor in units:
		attacking += int(map.sim.aggressive(int(actor.name)))
	for gem in [aggressive_gem, defensive_gem]:
		gem.disabled = units.is_empty()
	aggressive_gem.set_pressed_no_signal(not units.is_empty() and attacking == units.size())
	defensive_gem.set_pressed_no_signal(not units.is_empty() and attacking == 0)

func update_hero():
	var actor = hero_actor()
	hero_button.disabled = actor == null
	hero_button.modulate = Color.WHITE if actor else Color(0.4, 0.4, 0.4)
	if actor:
		var bar = actor.get_node("Health")
		hero_name.text = "Hero  ·  %d / %d" % [bar.value, bar.max_value]
		hero_life.max_value = bar.max_value
		hero_life.value = bar.value
	else:
		hero_name.text = "Hero  ·  Fallen"
		hero_life.value = 0

# Names above the buildings in the world, with their work in progress.
func update_badges(sites, kind):
	var cycle = map.sim.repeating(focus) if kind else []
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
		if focus == id and status.text == "Upgrade started" and not remaining and actor.get_meta("kind") in ["palace","eyrie"]:
			status.text = "Upgrade complete" + ("  ·  " + str(UNLOCKS.get(level,"")) if kind == "palace" else "")
		if sites[id][1] > 0:
			var progress = "%d%%" % percent(sites[id][2],sites[id][5]) if sites[id][2] else "Exit blocked"
			badge.text = "%d queued  ·  %s" % [sites[id][1],progress]
		elif focus == id and not cycle.is_empty() and not ticks and not remaining:
			badge.text += "  ·  Repeat waits for resources"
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

func shelter(point, queued_order := false):
	var site = site_at(point)
	if not site or map.actors.get_node(str(site)).get_meta("kind") != "tower":
		return false
	var order = map.sim.queue_garrison if queued_order else map.sim.garrison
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

# The research a building offers now: not learned, its need learned first.
func offered(kind) -> Array:
	var known = map.sim.learned()
	return studies.filter(func(row): return row.site == kind and row.code not in known and (row.needs == "" or row.needs in known)).slice(0, RESEARCH_SLOTS)

func study(code):
	var rows = offered(focused_kind()).filter(func(row): return row.code == code)
	if rows.is_empty():
		status.text = "Select a building with research"
		return
	var row = rows[0]
	var work = map.sim.sites()[focus]
	if work[3] < row.level or work[7] != "" or work[0] > 0 or work[1] > 0 or work[4] > 0 or map.sim.converting(focus):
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
	if focused_kind() != "market" or "PTRA" not in map.sim.learned():
		status.text = "Select your Market after Trade is learned"
		return
	var i = TRADE_KINDS.find(trade_get)
	while true:
		i += 1
		if i == TRADE_KINDS.size():
			i = 0
			trade_pay = TRADE_KINDS[(TRADE_KINDS.find(trade_pay)+1) % TRADE_KINDS.size()]
		if TRADE_KINDS[i] != trade_pay:
			break
	trade_get = TRADE_KINDS[i]
	status.text = "Market  ·  %s → %s" % [trade_pay.capitalize(), trade_get.capitalize()]
	update_sites()

# Sell 100 at the Market for half as much of another resource, or 500 with Shift.
func trade(many = null):
	if focused_kind() != "market" or "PTRA" not in map.sim.learned():
		status.text = "Select your Market after Trade is learned"
		return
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
	return CardDialog.price_text(price, true)

# Explains what is missing when the stock is too low.
func affordable(price) -> bool:
	var wallet = map.sim.economy()
	for kind in COLORS:
		if wallet[kind] < price.get(kind, 0):
			status.text = "Need " + cost(price).replace(" + "," and ")
			return false
	return true

func select_site(point):
	focus_site(site_at(point))
	if not focus:
		inspected_mine = mine_at(point)
		show_mine_status()

func focus_site(id):
	if id != focus:
		close_dialog()
	inspected_mine = -1
	focus = id
	status.text = "Select a unit or building" if not focus else ("K: produce  ·  Tab: next production building" if recruits.has(focused_kind()) else focused_kind().capitalize())
	if focused_tower():
		status.text = "Right-click an enemy to attack it  ·  Send units here to garrison"
	elif focused_kind() == "gate":
		status.text = "Gate  ·  Your units pass, enemies do not  ·  L locks it"
	update_sites()

func plant_flag(target):
	if focus and map.sim.rally(focus,roundi(target.x*100),roundi(target.z*100)):
		status.text = "Recruits will gather here  ·  Right-click the building to remove the flag"

func remove_flag():
	map.sim.clear_rally(focus)
	status.text = "Flag removed"

func resume_site(point, queued_order := false):
	var site = site_at(point)
	if not site or not map.sim.sites()[site][0]:
		return false
	if queued_order:
		if not map.sim.queue_resume(map.selected_ids(),site):
			return false
		status.text = "Build this site next"
		return true
	status.text = "Construction resumed" if map.sim.resume_build(constructor(),site) else "Select a Peasant or your Hero to resume"
	return true

# Peasants and the Hero mend a damaged building of their own. False when the
# point holds no such building, so a right-click can mean something else.
func repair_site(point, queued_order := false):
	var site = site_at(point)
	# A right-click repairs with Peasants; the Hero repairs by the command.
	var worker = constructor() if targeting == "repair" else builder()
	if not site or not worker or map.sim.sites()[site][0]:
		return false
	var bar = map.actors.get_node(str(site)).get_node_or_null("Health")
	if not bar or bar.value >= bar.max_value:
		if targeting != "repair":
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
	if not focus or focused_kind() not in ["palace","eyrie"]:
		status.text = "Select your Palace or Eyrie"
		return
	update_sites()
	if commands.Upgrade.disabled:
		status.text = "Upgrade unavailable for " + focused_kind().capitalize()
	else:
		status.text = "Upgrade started" if map.sim.upgrade(focus) else "Insufficient resources"
	refresh()

# O or the check box: the types in the queue go on repeat, in order, and each
# one queued while it is on joins them. Off clears the repeat.
func toggle_continuous():
	if not focus or not recruits.has(focused_kind()):
		status.text = "Select a building that trains units"
		return
	var cycle = map.sim.repeating(focus)
	if continuous.has(focus) or not cycle.is_empty():
		continuous.erase(focus)
		for role in cycle:
			map.sim.toggle_repeat(focus, role)
		status.text = "Continuous Production off"
	else:
		continuous[focus] = true
		for role in map.sim.production(focus):
			if role not in map.sim.repeating(focus):
				map.sim.toggle_repeat(focus, role)
		status.text = "Continuous Production on"
	refresh()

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
		if continuous.has(focus) and role not in map.sim.repeating(focus):
			map.sim.toggle_repeat(focus, role)
	refresh()
