extends PanelContainer

# The selection panel of the Classic UI (T120), as in WBC2: one unit shows its
# picture and Combat, Hits, Speed, Damage, Range and View; a group shows a
# portrait per unit; a building its health, work, production queue (six
# slots, progress, Continuous Production) and tower crew; a mine its stock.
const Style = preload("res://classic_style.gd")
const STATS = ["Combat", "Hits", "Speed", "Damage", "Range", "View"]
const QUEUE_SHOWN = 6 # Slots shown; a counter stands for the rest (as in WBC2)
const PORTRAITS = 18  # Units shown in a group

var state := "none"   # none, unit, group, building, mine
var heading := Style.label("", 24, Style.GOLD)
var details := Style.label("", 18)
var life := Style.bar()
var picture := Style.picture("", Vector2(124, 124))
var destroy_button: Button
var stats_grid := GridContainer.new()
var stat_values = {}
var group_grid := GridContainer.new()
var portraits = []
var queue_box := VBoxContainer.new()
var queue_slots = []
var queue_more := Style.label("", 16)
var progress := Style.label("", 18, Style.GOLD)
var continuous := CheckBox.new()
var cycle_text := Style.label("", 15, Style.GOLD)
var seats_row := HBoxContainer.new()
var seats = []
var body := HBoxContainer.new()

func _init():
	name = "Selection"
	mouse_filter = Control.MOUSE_FILTER_STOP
	add_theme_stylebox_override("panel", Style.patch("panel", 10, 14))
	var column = VBoxContainer.new()
	column.add_theme_constant_override("separation", 6)
	column.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(column)
	var header = HBoxContainer.new()
	header.mouse_filter = Control.MOUSE_FILTER_IGNORE
	column.add_child(header)
	heading.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	heading.clip_text = true
	header.add_child(heading)
	destroy_button = Style.round_button("Destroy", "destroy", "^D", 44)
	destroy_button.get_node("Key").add_theme_font_size_override("font_size", 12)
	destroy_button.tooltip_text = "Destroy (Ctrl+D): your selected units or building, never the Hero"
	header.add_child(destroy_button)
	body.add_theme_constant_override("separation", 12)
	body.mouse_filter = Control.MOUSE_FILTER_IGNORE
	body.size_flags_vertical = Control.SIZE_EXPAND_FILL
	column.add_child(body)
	var left = VBoxContainer.new()
	left.mouse_filter = Control.MOUSE_FILTER_IGNORE
	body.add_child(left)
	left.add_child(picture)
	var face = TextureRect.new()
	face.name = "Face"
	face.texture = Style.texture("hero")
	face.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	face.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	face.mouse_filter = Control.MOUSE_FILTER_IGNORE
	picture.add_child(face)
	life.custom_minimum_size = Vector2(124, 10)
	left.add_child(life)
	var right = VBoxContainer.new()
	right.mouse_filter = Control.MOUSE_FILTER_IGNORE
	right.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	right.add_theme_constant_override("separation", 4)
	body.add_child(right)
	details.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	details.custom_minimum_size.x = 270 # Known width, so the wrapped height is right
	right.add_child(details)
	stats_grid.columns = 2
	stats_grid.add_theme_constant_override("h_separation", 18)
	stats_grid.add_theme_constant_override("v_separation", 0)
	stats_grid.mouse_filter = Control.MOUSE_FILTER_IGNORE
	right.add_child(stats_grid)
	for stat in STATS:
		stats_grid.add_child(Style.label(stat + ":", 18, Style.DIM))
		stat_values[stat] = Style.label("", 18)
		stat_values[stat].name = stat
		stats_grid.add_child(stat_values[stat])
	# Production: progress, Continuous Production, six slots and a counter.
	queue_box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	queue_box.add_theme_constant_override("separation", 4)
	right.add_child(queue_box)
	var line = HBoxContainer.new()
	line.mouse_filter = Control.MOUSE_FILTER_IGNORE
	line.add_theme_constant_override("separation", 12)
	queue_box.add_child(line)
	line.add_child(progress)
	continuous.name = "Continuous"
	continuous.text = "Continuous Production (O)"
	continuous.focus_mode = Control.FOCUS_NONE
	continuous.add_theme_font_size_override("font_size", 16)
	continuous.add_theme_color_override("font_color", Style.PALE)
	continuous.add_theme_color_override("font_hover_color", Style.GOLD)
	continuous.add_theme_color_override("font_pressed_color", Style.GOLD)
	continuous.add_theme_color_override("font_hover_pressed_color", Style.GOLD)
	continuous.tooltip_text = "The types in the queue are trained again and again, in order, each paid as it starts"
	line.add_child(continuous)
	var slots = HBoxContainer.new()
	slots.name = "Queue"
	slots.mouse_filter = Control.MOUSE_FILTER_IGNORE
	slots.add_theme_constant_override("separation", 4)
	queue_box.add_child(slots)
	for i in QUEUE_SHOWN:
		var slot = Button.new()
		slot.name = "Slot%d" % i
		slot.focus_mode = Control.FOCUS_NONE
		slot.custom_minimum_size = Vector2(40, 46)
		slot.add_theme_font_size_override("font_size", 15)
		slot.add_theme_stylebox_override("normal", Style.patch("card", 8, 2))
		slot.add_theme_stylebox_override("hover", Style.patch("card_hover", 8, 2))
		slot.add_theme_stylebox_override("pressed", Style.patch("card_hover", 8, 2))
		slot.add_theme_color_override("font_color", Color("8fc4ff"))
		slot.tooltip_text = "Right-click to remove it, price back  ·  Backspace removes the last"
		slots.add_child(slot)
		queue_slots.append(slot)
	slots.add_child(queue_more)
	cycle_text.clip_text = true
	cycle_text.custom_minimum_size.x = 260
	queue_box.add_child(cycle_text)
	seats_row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	seats_row.add_theme_constant_override("separation", 4)
	right.add_child(seats_row)
	for i in 4:
		var seat = Style.plain_button("", 14)
		seat.name = "Seat%d" % i
		seat.tooltip_text = "Send this unit out"
		seats_row.add_child(seat)
		seats.append(seat)
	group_grid.columns = 6
	group_grid.add_theme_constant_override("h_separation", 4)
	group_grid.add_theme_constant_override("v_separation", 4)
	group_grid.mouse_filter = Control.MOUSE_FILTER_IGNORE
	column.add_child(group_grid)
	for i in PORTRAITS:
		var portrait = Button.new()
		portrait.name = "Portrait%d" % i
		portrait.focus_mode = Control.FOCUS_NONE
		portrait.custom_minimum_size = Vector2(64, 62)
		portrait.add_theme_font_size_override("font_size", 18)
		portrait.add_theme_stylebox_override("normal", Style.patch("card", 8, 2))
		portrait.add_theme_stylebox_override("hover", Style.patch("card_hover", 8, 2))
		portrait.add_theme_stylebox_override("pressed", Style.patch("card_hover", 8, 2))
		portrait.add_theme_color_override("font_color", Color("8fc4ff"))
		var health = Style.bar(Color("4fd98f"), 5)
		health.name = "Health"
		portrait.add_child(health)
		health.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
		health.offset_left = 6
		health.offset_right = -6
		health.offset_top = -11
		health.offset_bottom = -6
		group_grid.add_child(portrait)
		portraits.append(portrait)
	show_nothing("Humans", "No selection")

func layout_state(kind: String):
	state = kind
	body.visible = kind != "group"
	group_grid.visible = kind == "group"
	picture.visible = kind in ["unit", "building"]
	stats_grid.visible = kind == "unit"
	if kind != "building":
		queue_box.visible = false
		for seat in seats:
			seat.visible = false
	if kind != "unit":
		life.visible = kind == "building"

func set_picture(text: String, team := 1):
	var initials = picture.get_node("Initials")
	initials.text = Style.initials_of(text)
	picture.get_node("Face").visible = text == "Hero"
	initials.visible = text != "Hero"
	initials.add_theme_color_override("font_color", Color("8fc4ff") if team == 1 else Style.RED if team == 2 else Style.DIM)

func show_nothing(title: String, text: String):
	layout_state("none")
	heading.text = title
	details.text = text
	life.visible = false

func show_unit(role: String, stats: Dictionary):
	layout_state("unit")
	heading.text = role
	details.text = ""
	set_picture(role)
	if stats.is_empty():
		return
	stat_values.Combat.text = str(stats.combat)
	stat_values.Hits.text = "%d / %d" % [stats.hits, stats.max_hits]
	stat_values.Speed.text = str(stats.speed)
	stat_values.Damage.text = str(stats.damage)
	stat_values.Range.text = "-" if stats.range == 0 else "%.1f" % stats.range
	stat_values.View.text = "%.0f" % stats.view
	life.visible = true
	life.max_value = maxi(1, stats.max_hits)
	life.value = stats.hits

# units: [{id, role, hp, max}]. Each portrait carries the unit id in its meta.
func show_group(units: Array):
	layout_state("group")
	var hp = 0
	var maximum = 0
	for unit in units:
		hp += unit.hp
		maximum += unit.max
	heading.text = "%d units  ·  %d / %d" % [units.size(), hp, maximum]
	for i in portraits.size():
		var portrait = portraits[i]
		portrait.visible = i < units.size()
		if portrait.visible:
			var unit = units[i]
			portrait.text = Style.initials_of(unit.role)
			portrait.tooltip_text = "%s  ·  %d / %d\nClick to select only this unit" % [unit.role, unit.hp, unit.max]
			portrait.set_meta("id", unit.id)
			var health = portrait.get_node("Health")
			health.max_value = maxi(1, unit.max)
			health.value = unit.hp

func show_building(title: String, text: String, hp: int, maximum: int, team := 1):
	layout_state("building")
	heading.text = title
	details.text = text
	set_picture(title.get_slice("  ", 0), team)
	life.visible = maximum > 0
	life.max_value = maxi(1, maximum)
	life.value = hp

# line: queued unit names; cycle: types on repeat. Hidden when the building trains nothing.
func show_queue(producing: bool, line: Array, cycle: Array, percent: int, on: bool):
	queue_box.visible = producing
	if not producing:
		return
	progress.text = "%d%%" % percent if not line.is_empty() else "--"
	continuous.set_pressed_no_signal(on)
	for i in QUEUE_SHOWN:
		var slot = queue_slots[i]
		slot.visible = i < line.size()
		if slot.visible:
			slot.text = Style.initials_of(line[i])
			slot.tooltip_text = line[i] + "\nRight-click to remove it, price back  ·  Backspace removes the last"
	queue_more.visible = line.size() > QUEUE_SHOWN
	queue_more.text = "+%d" % (line.size() - QUEUE_SHOWN)
	cycle_text.visible = not cycle.is_empty()
	cycle_text.text = "Repeat  " + " → ".join(cycle)
	cycle_text.tooltip_text = "Trained in this order when the queue runs empty, each paid as it starts"

# crew: snapshot rows of the units inside a tower.
func show_crew(crew: Array):
	for i in seats.size():
		seats[i].visible = state == "building" and i < crew.size()
		if seats[i].visible:
			seats[i].text = "%s  %d" % [crew[i][7], crew[i][5]]

func show_mine(title: String, text: String):
	layout_state("mine")
	heading.text = title
	details.text = text
