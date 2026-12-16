extends HBoxContainer

# Saved selections. Members are actor ids, so the dead simply drop out.
var battlefield
var members = {}
const DOUBLE_PRESS_MS = 350
var last_slot := -1
var last_press := 0

func _ready():
	name = "Groups"
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_theme_constant_override("separation",5)
	set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_LEFT)
	offset_left = 14
	offset_bottom = -128
	grow_vertical = Control.GROW_DIRECTION_BEGIN
	for index in 10:
		var slot = (index+1) % 10
		var button = battlefield.economy.action_button(self,"",recall.bind(slot))
		button.toggle_mode = true
		button.visible = false
		button.tooltip_text = "Press %d to select, twice to centre" % slot

func refresh():
	offset_bottom = -battlefield.economy.dock.get_parent().size.y - 16
	var current = battlefield.selected.map(func(actor): return int(str(actor.name)))
	if battlefield.economy.focus:
		current = [battlefield.economy.focus]
	current.sort()
	for button in get_children():
		var slot = (button.get_index()+1) % 10
		var ids = living(slot)
		ids.sort()
		button.visible = not ids.is_empty()
		button.text = "%d  ×%d" % [slot,ids.size()]
		button.set_pressed_no_signal(ids == current)

func clear():
	last_slot = -1
	members.clear()

func living(slot: int) -> Array:
	return members.get(slot,[]).filter(func(id): return battlefield.actors.has_node(str(id)))

func handle(event) -> bool:
	if not event is InputEventKey or not event.pressed or event.echo:
		return false
	if event.keycode < KEY_0 or event.keycode > KEY_9:
		return false
	var slot = event.keycode - KEY_0
	if event.ctrl_pressed:
		save(slot,[])
	elif event.shift_pressed:
		save(slot,living(slot))
	elif battlefield.economy.recruiting(slot):
		return false # Digits recruit in a selected building
	else:
		recall(slot)
	return true

func save(slot: int, kept: Array):
	var ids = kept.duplicate()
	for actor in battlefield.selected:
		var id = int(str(actor.name))
		if id not in ids:
			ids.append(id)
	var site = battlefield.economy.focus
	if site and site not in ids:
		ids.append(site)
	if not ids.is_empty():
		members[slot] = ids
	refresh()

func recall(slot: int):
	var actors = living(slot).map(func(id): return battlefield.actors.get_node(str(id)))
	if actors.is_empty():
		return
	# Units and a building cannot be commanded together, so units win.
	var units = actors.filter(func(actor): return actor.has_node("Selected"))
	battlefield.select(units)
	if units.is_empty():
		battlefield.economy.focus_site(int(str(actors[0].name)))
	var now = Time.get_ticks_msec()
	if slot == last_slot and now - last_press < DOUBLE_PRESS_MS:
		var centre = Vector3.ZERO
		for actor in actors:
			centre += actor.position / actors.size()
		battlefield.look_at_ground(centre)
	last_slot = slot
	last_press = now
