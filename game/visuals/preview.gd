extends Node3D

const Models = preload("res://visuals/models.gd")

func _ready():
	Models.landscape(self)
	for kind in ["Unit", "Building"]:
		var model = Models.create(kind.to_lower())
		model.name = kind
		add_child(model)
		model.position.x = -2 if kind == "Unit" else 2
