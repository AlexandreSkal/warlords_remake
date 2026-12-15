extends Node3D

const Models = preload("res://visuals/models.gd")
const TICK_US = 50000
var sim = WarlordsSimulation.new()
var actors = Node3D.new()
var remainder_us := 0

func _ready():
	Models.landscape(self)
	add_child(actors)
	reset()

func reset():
	var error = sim.reset(FileAccess.get_file_as_string("res://bin/scene.json"))
	if error != "":
		push_error(error)
		get_tree().quit(1)
		return
	remainder_us = 0
	for actor in actors.get_children():
		actor.free()

func _unhandled_key_input(event):
	if event.is_action_pressed("ui_accept"):
		reset()

func _process(delta):
	advance(roundi(delta * 1000000))

func advance(elapsed_us: int):
	remainder_us += elapsed_us
	if remainder_us < TICK_US:
		return
	while remainder_us >= TICK_US:
		remainder_us -= TICK_US
		sim.step()
	for row in sim.snapshot():
		var actor = actors.get_node_or_null(str(row[0]))
		if not actor:
			actor = Models.create(row[1])
			actor.name = str(row[0])
			actors.add_child(actor)
		actor.position = Vector3(row[2], 0, row[3])
