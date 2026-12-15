extends CanvasLayer

const Models = preload("res://visuals/models.gd")
const COLORS = {"gold":"ffcc53", "stone":"c9d4df", "metal":"ff9972", "crystal":"c5a1ff"}
var counters = {}
var deposits = []
var status := Label.new()
var map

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
	row.get_parent().position = Vector2(14,14)
	for kind in COLORS:
		var label = Label.new()
		label.modulate = Color(COLORS[kind])
		label.add_theme_font_size_override("font_size",16)
		row.add_child(label)
		counters[kind] = label
	var footer = panel()
	footer.get_parent().set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_LEFT)
	footer.get_parent().grow_vertical = Control.GROW_DIRECTION_BEGIN
	footer.get_parent().position += Vector2(14,-14)
	status.add_theme_font_size_override("font_size",14)
	footer.add_child(status)

func restart():
	for node in deposits:
		node.free()
	deposits.clear()
	for row in map.sim.deposits():
		var node = Node3D.new()
		map.add_child(node)
		node.position = Vector3(row[1],0,row[2])
		Models.ring(node,0.86,0.75,0.14,Vector3.ZERO,"594736",8)
		for i in 5:
			var offset = Vector3(0.36,0.12,0).rotated(Vector3.UP, i*TAU/5)
			var gem = Models.ring(node,0.29,0.14,0.42 + 0.15*(i%3),offset,COLORS[row[0]],5)
			gem.rotation.z = 0.15 * (i-2)
		var label = Label3D.new()
		label.name = "Stock"
		label.position.y = 1.12
		label.billboard = BaseMaterial3D.BILLBOARD_ENABLED
		label.fixed_size = true
		label.pixel_size = 0.0018
		label.font_size = 22
		label.outline_size = 8
		label.modulate = Color(COLORS[row[0]])
		node.add_child(label)
		deposits.append(node)
	status.text = "Select a blue unit and right-click a deposit to gather"
	refresh()

func refresh():
	var wallet = map.sim.economy()
	for kind in counters:
		counters[kind].text = "%s  %d" % [kind.capitalize(),wallet[kind]]
	var rows = map.sim.deposits()
	for i in rows.size():
		deposits[i].visible = rows[i][3] > 0
		deposits[i].get_node("Stock").text = "%s  %d" % [rows[i][0].capitalize(), rows[i][3]]

func gather(point):
	for i in deposits.size():
		var node = deposits[i]
		var center = map.camera.unproject_position(node.position + Vector3.UP*0.4)
		var radius = center.distance_to(map.camera.unproject_position(node.position + Vector3.UP*0.4 + map.camera.basis.x))
		if not node.visible or center.distance_to(point) > radius:
			continue
		if map.selected.is_empty():
			status.text = "Select a blue unit first"
		elif map.sim.gather(int(map.selected[0].name),i):
			status.text = "Gather order  ·  " + map.sim.deposits()[i][0].capitalize()
		else:
			status.text = "No route to deposit"
		return true
	return false
