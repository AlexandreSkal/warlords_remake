extends RefCounted

# Input helpers for tests of the start screen and the in-match menu (T119).

# Waits a frame first so that containers shown just now are laid out.
static func click(root: Window, control: Control):
	await root.get_tree().process_frame
	assert(control.is_visible_in_tree(), "%s is hidden" % control.name)
	var point = control.get_global_rect().get_center()
	for down in [true, false]:
		var event = InputEventMouseButton.new()
		event.button_index = MOUSE_BUTTON_LEFT
		event.position = point
		event.pressed = down
		root.push_input(event, true)

static func key(root: Window, code: Key):
	for down in [true, false]:
		var event = InputEventKey.new()
		event.keycode = code
		event.physical_keycode = code
		event.pressed = down
		root.push_input(event, true)

# Held keys go through Input so that Input.is_*_pressed sees them.
static func hold(code: Key, down: bool):
	var event = InputEventKey.new()
	event.keycode = code
	event.physical_keycode = code
	event.pressed = down
	Input.parse_input_event(event)
	Input.flush_buffered_events()

static func button(node: Node, name: String) -> Button:
	var found = node.find_child(name, true, false)
	assert(found is Button, "No button " + name)
	return found
