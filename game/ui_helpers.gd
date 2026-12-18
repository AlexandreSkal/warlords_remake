extends RefCounted

# Input helpers for tests of the start screen and the in-match menu (T119).

# Waits a frame first so that containers shown just now are laid out.
static func click(root: Window, control: Control):
	await root.get_tree().process_frame
	assert(control.is_visible_in_tree(), "%s is hidden" % control.name)
	var point = (control.get_global_transform_with_canvas() * Rect2(Vector2.ZERO, control.size)).get_center()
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

# Classic UI (T120): the control a key stands for, to press it by mouse instead.
const Style = preload("res://classic_style.gd")

static func control_for(economy, code: Key, ctrl := false) -> Control:
	if economy.dialog.visible and economy.dialog.card(code) and not (ctrl and code == KEY_D):
		return economy.dialog.card(code)
	for button in economy.commands.values():
		if button.visible and button.get_meta("key") == code and button.get_meta("ctrl") == ctrl:
			return button
	if ctrl and code == KEY_D:
		return economy.panel.destroy_button
	match code:
		KEY_V: return economy.aggressive_gem
		KEY_D: return economy.defensive_gem
		KEY_H: return economy.hero_button
		KEY_O: return economy.panel.continuous
		KEY_TAB: return economy.next_button
		KEY_SPACE: return economy.message_button
		KEY_PERIOD: return economy.idle_button
		KEY_ESCAPE: return economy.dialog.close_button
	return null

# The viewport point at the middle of a control, with its layer's scale.
static func centre(control: Control) -> Vector2:
	return Style.screen_rect(control).get_center()

static func key_with(root: Window, code: Key, ctrl := false, shift := false):
	for down in [true, false]:
		var event = InputEventKey.new()
		event.keycode = code
		event.physical_keycode = code
		event.ctrl_pressed = ctrl
		event.shift_pressed = shift
		event.pressed = down
		root.push_input(event, true)
