extends HBoxContainer

var heading = Label.new()
var details = Label.new()
var life = ProgressBar.new()
var actions = HBoxContainer.new()
var tactics = HBoxContainer.new()
var crest = Control.new()
# T113: the queue of the selected building and its repeat cycle.
const QUEUE_SHOWN = 6 # Slots shown; a counter stands for the rest (as in WBC2)
var queue_row = HBoxContainer.new()
var queue_slots = []
var queue_more = Label.new()
var cycle_icon = TextureRect.new()
var cycle_text = Label.new()
var loop_texture: ImageTexture

# A loop arrow, the mark of a type on repeat.
static func loop_icon() -> ImageTexture:
	var image = Image.create(16,16,false,Image.FORMAT_RGBA8)
	var ink = Color("ffd27a")
	var centre = Vector2(7.5,7.5)
	for y in 16:
		for x in 16:
			var offset = Vector2(x,y) - centre
			var angle = rad_to_deg(offset.angle())
			if offset.length() >= 3.6 and offset.length() <= 5.6 and not (angle > -75 and angle < -15):
				image.set_pixel(x,y,ink)
	# The arrow head where the ring opens.
	for row in 4:
		for x in range(-row,row+1):
			image.set_pixel(clampi(12+x,0,15),clampi(1+row,0,15),ink)
	return ImageTexture.create_from_image(image)

static func surface(fill, edge):
	var box = StyleBoxFlat.new()
	box.bg_color = Color(fill)
	box.border_color = Color(edge)
	box.set_border_width_all(1)
	box.set_corner_radius_all(6)
	box.set_content_margin_all(6)
	return box

func setup(layer,status):
	var frame = PanelContainer.new()
	layer.add_child(frame)
	frame.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
	frame.offset_left = 12
	frame.offset_right = -12
	frame.offset_bottom = -10
	frame.offset_top = -122
	frame.grow_vertical = Control.GROW_DIRECTION_BEGIN
	var skin = surface("102331fb","b99856")
	skin.content_margin_left = 15
	skin.content_margin_right = 15
	skin.shadow_size = 5
	skin.shadow_color = Color("00000055")
	frame.add_theme_stylebox_override("panel",skin)
	frame.add_child(self)
	add_theme_constant_override("separation",14)
	crest.custom_minimum_size = Vector2(56,60)
	crest.draw.connect(draw_crest)
	add_child(crest)
	var info = VBoxContainer.new()
	info.alignment = BoxContainer.ALIGNMENT_CENTER
	info.custom_minimum_size.x = 170
	add_child(info)
	heading.add_theme_font_size_override("font_size",19)
	heading.modulate = Color("ffda91")
	info.add_child(heading)
	details.add_theme_font_size_override("font_size",13)
	details.modulate = Color("c4d8e0")
	info.add_child(details)
	life.show_percentage = false
	life.custom_minimum_size.y = 7
	for part in ["background","fill"]:
		var bar = StyleBoxFlat.new()
		bar.bg_color = Color("07151f" if part=="background" else "54dbad")
		bar.set_corner_radius_all(3)
		life.add_theme_stylebox_override(part,bar)
	info.add_child(life)
	add_child(VSeparator.new())
	var stack = VBoxContainer.new()
	stack.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	stack.alignment = BoxContainer.ALIGNMENT_CENTER
	add_child(stack)
	for row in [actions,queue_row,tactics]:
		row.add_theme_constant_override("separation",7)
		stack.add_child(row)
	loop_texture = loop_icon()
	queue_row.visible = false
	queue_more.add_theme_font_size_override("font_size",12)
	queue_more.modulate = Color("c4d8e0")
	queue_row.add_child(queue_more)
	cycle_icon.texture = loop_texture
	cycle_icon.stretch_mode = TextureRect.STRETCH_KEEP_CENTERED
	queue_row.add_child(cycle_icon)
	cycle_text.add_theme_font_size_override("font_size",12)
	cycle_text.modulate = Color("ffd27a")
	cycle_text.clip_text = true
	cycle_text.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	queue_row.add_child(cycle_text)
	status.add_theme_font_size_override("font_size",13)
	status.modulate = Color("bcd1dc")
	status.clip_text = true
	stack.add_child(status)

func draw_crest():
	var c = crest.size/2
	var outline = PackedVector2Array([Vector2(-25,-22),Vector2(0,-28),Vector2(25,-22),Vector2(21,10),Vector2(0,29),Vector2(-21,10)])
	for scale_factor in [1.0,0.89]:
		crest.draw_colored_polygon(Transform2D(0,Vector2.ONE*scale_factor,0,c)*outline,Color("f1c778" if scale_factor==1.0 else "235782"))
	for x in [-12,0,12]:
		var h = 24 if x==0 else 17
		crest.draw_rect(Rect2(c+Vector2(x-4,8-h),Vector2(8,h)),Color("ffdf99"))
	crest.draw_line(c+Vector2(-15,12),c+Vector2(15,12),Color("ffdf99"),2)

func describe(units,site,sites,tower := {},crew := 0):
	var hp = 0
	var maximum = 0
	for actor in ([site] if site else units):
		var bar = actor.get_node("Health")
		hp += int(bar.value)
		maximum += int(bar.max_value)
	if site:
		var data = sites[int(site.name)]
		heading.text = site.get_meta("kind").capitalize()
		if site.get_meta("kind")=="palace":
			heading.text += "  Lv %d" % data[3]
		details.text = "%d / %d HP" % [hp,maximum]
		if data[1]:
			details.text += "  ·  Queue %d" % data[1]
		if not tower.is_empty():
			details.text += "  ·  Crew %d/4\nCombat %d  ·  Damage %d" % [crew,tower.combat,tower.damage]
	elif units.size():
		heading.text = units[0].get_meta("role") if units.size()==1 else "%d units" % units.size()
		details.text = "%d / %d HP" % [hp,maximum]
	else:
		heading.text = "Humans"
		details.text = "No selection"
	life.visible = maximum>0
	life.max_value = maxi(1,maximum)
	life.value = hp
