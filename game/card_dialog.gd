extends PanelContainer

# The WBC2 card dialog (T120): B opens the buildings, W walls, towers and
# gates, K what the selected building makes, S the spells. Each card shows a
# picture, the price and its letter; the box below gives the name, what it
# does and what it requires. Inside the dialog the letters pick the cards.
const Style = preload("res://classic_style.gd")
const COLUMNS = 4
const CARD = Vector2(170, 78)
const COLORS = {"gold":"ffcc53", "metal":"ff9972", "stone":"c9d4df", "crystal":"c5a1ff"}

var mode := ""         # build, walls, produce or spells
var entries = []       # What each card stands for, in order
var cards = []         # One button per entry
var on_pick: Callable  # Called with (entry, ctrl)
var title := Style.label("", 26, Style.GOLD)
var grid := GridContainer.new()
var close_button := Button.new()
var info_name := Style.label("", 20, Style.GOLD)
var info_text := Style.label("", 16)
var info_requires := Style.label("", 16, Style.DIM)
var info_cost := Style.label("", 16)
var described := -1

func _init():
	name = "CardDialog"
	visible = false
	mouse_filter = Control.MOUSE_FILTER_STOP
	add_theme_stylebox_override("panel", Style.patch("frame", 32, 20))
	var column = VBoxContainer.new()
	column.add_theme_constant_override("separation", 8)
	column.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(column)
	var header = HBoxContainer.new()
	header.mouse_filter = Control.MOUSE_FILTER_IGNORE
	column.add_child(header)
	title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	header.add_child(title)
	close_button.name = "Close"
	close_button.focus_mode = Control.FOCUS_NONE
	close_button.tooltip_text = "Close (Esc)"
	close_button.custom_minimum_size = Vector2(36, 36)
	close_button.icon = Style.texture("close")
	close_button.expand_icon = true
	for state in ["normal", "hover", "pressed", "focus"]:
		close_button.add_theme_stylebox_override(state, StyleBoxEmpty.new())
	close_button.pressed.connect(func(): hide())
	header.add_child(close_button)
	grid.columns = COLUMNS
	grid.add_theme_constant_override("h_separation", 6)
	grid.add_theme_constant_override("v_separation", 6)
	grid.mouse_filter = Control.MOUSE_FILTER_IGNORE
	column.add_child(grid)
	var info = PanelContainer.new()
	info.name = "Description"
	info.mouse_filter = Control.MOUSE_FILTER_IGNORE
	info.add_theme_stylebox_override("panel", Style.patch("panel", 10, 12))
	info.custom_minimum_size.y = 110
	column.add_child(info)
	var lines = VBoxContainer.new()
	lines.add_theme_constant_override("separation", 2)
	info.add_child(lines)
	for line in [info_name, info_text, info_requires, info_cost]:
		# A fixed width, so the wrapped text knows its height before layout.
		line.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		line.custom_minimum_size.x = 660
		lines.add_child(line)

# Opens the dialog, or refreshes it when it shows the same cards.
func present(kind: String, heading: String, rows: Array):
	var same = kind == mode and rows.map(func(row): return row.name) == entries.map(func(row): return row.name)
	mode = kind
	title.text = heading
	entries = rows
	if not same:
		for card in cards:
			card.free()
		cards.clear()
		described = -1
		for i in rows.size():
			cards.append(make_card(i))
	for i in rows.size():
		fill(cards[i], rows[i])
	describe(clampi(described, 0, rows.size() - 1) if rows.size() else -1)
	visible = true

# Grows up from the bottom of its region, as tall as its cards need.
func fit_to(box: Rect2):
	size = Vector2(box.size.x, 0)
	var height = minf(get_combined_minimum_size().y, box.size.y)
	position = Vector2(box.position.x, box.end.y - height)
	size = Vector2(box.size.x, height)

func make_card(index: int) -> Button:
	var card = Button.new()
	card.focus_mode = Control.FOCUS_NONE
	card.custom_minimum_size = CARD
	card.add_theme_stylebox_override("normal", Style.patch("card", 14, 8))
	for state in ["hover", "pressed", "hover_pressed"]:
		card.add_theme_stylebox_override(state, Style.patch("card_hover", 14, 8))
	var dim = Style.patch("card", 14, 8)
	dim.modulate_color = Color(0.55, 0.55, 0.55)
	card.add_theme_stylebox_override("disabled", dim)
	card.add_theme_stylebox_override("focus", StyleBoxEmpty.new())
	var row = HBoxContainer.new()
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	row.add_theme_constant_override("separation", 8)
	card.add_child(row)
	row.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	row.offset_left = 10
	row.offset_top = 10
	row.offset_right = -8
	row.offset_bottom = -8
	var plate = Style.picture(entries[index].name, Vector2(52, 56))
	plate.name = "Picture"
	row.add_child(plate)
	var text = VBoxContainer.new()
	text.mouse_filter = Control.MOUSE_FILTER_IGNORE
	text.add_theme_constant_override("separation", 0)
	text.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	row.add_child(text)
	var label = Style.label("", 15, Style.PALE)
	label.name = "Name"
	label.clip_text = true
	label.custom_minimum_size.x = 90
	text.add_child(label)
	var price = Style.label("", 13, Style.GOLD)
	price.name = "Price"
	text.add_child(price)
	card.pressed.connect(func(): pick(index, Input.is_key_pressed(KEY_CTRL)))
	card.mouse_entered.connect(describe.bind(index))
	grid.add_child(card)
	return card

func fill(card: Button, entry: Dictionary):
	card.name = entry.name.replace(" ", "")
	card.set_meta("key", entry.key)
	card.disabled = entry.get("disabled", false)
	card.tooltip_text = "%s (%s)" % [entry.name, OS.get_keycode_string(entry.key).to_lower()]
	card.find_child("Name", true, false).text = "%s (%s)" % [entry.name, OS.get_keycode_string(entry.key).to_lower()]
	card.find_child("Price", true, false).text = entry.get("short", "") + entry.get("badge", "")

func describe(index: int):
	described = index
	if index < 0 or index >= entries.size():
		for line in [info_name, info_text, info_requires, info_cost]:
			line.text = ""
		return
	var entry = entries[index]
	info_name.text = "%s  (%s)" % [entry.name, OS.get_keycode_string(entry.key).to_lower()]
	info_text.text = entry.get("description", "")
	info_requires.text = "Requires: " + (entry.requires if entry.get("requires", "") != "" else "Nothing")
	info_cost.text = entry.get("cost", "")

func pick(index: int, ctrl := false):
	if index < entries.size():
		describe(index)
		on_pick.call(entries[index], ctrl)

# A letter picks the card that carries it. False when no card does.
func press(code: Key, ctrl := false) -> bool:
	for i in entries.size():
		if entries[i].key == code:
			pick(i, ctrl)
			return true
	return false

func card(code: Key) -> Button:
	for i in entries.size():
		if entries[i].key == code:
			return cards[i]
	return null

# Letters for names: a word's first letter, then the other letters, never one
# taken or reserved. "Stables" after "Smithy" gets t.
static func letters(names: Array, reserved := []) -> Array:
	var taken = reserved.duplicate()
	var result = []
	for item in names:
		var choices = []
		for word in item.to_lower().split(" ", false):
			if word.length() > 2:
				choices.append(word[0])
		for character in item.to_lower():
			choices.append(character)
		var chosen = ""
		for character in choices:
			if character >= "a" and character <= "z" and character not in taken:
				chosen = character
				break
		if chosen == "":
			for code in range(26):
				var character = char(97 + code)
				if character not in taken:
					chosen = character
					break
		taken.append(chosen)
		result.append(OS.find_keycode_from_string(chosen.to_upper()))
	return result

static func price_text(price: Dictionary, long := false) -> String:
	var parts = []
	for kind in COLORS:
		if price.get(kind, 0):
			parts.append("%d %s" % [price[kind], kind])
	if parts.is_empty():
		return "Free"
	return (" + " if long else "\n").join(parts)
