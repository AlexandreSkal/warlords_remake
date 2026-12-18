extends RefCounted

# Placeholder shapes for the creatures of the Common temples (T094). A ring in
# the owner's colour sits under each one.
const Models = preload("res://visuals/models.gd")
const ROLES = ["Archon","Daemon","Air Elemental","Fire Elemental","Earth Elemental","Water Elemental"]

static func creature(root, enemy, role):
	Models.ring(root,0.6,0.6,0.08,Vector3.ZERO,"b42739" if enemy else "156499",12)
	if role == "Archon":
		Models.ring(root,0.45,0.3,1.3,Vector3.UP*0.08,"fff6dc",10)
		Models.ring(root,0.24,0.24,0.38,Vector3.UP*1.38,"f6d7a8",10)
		Models.ring(root,0.32,0.32,0.05,Vector3.UP*1.95,"ffe36e",16)
		for x in [-1,1]:
			var wing = Models.block(root,Vector3(0.95,1.2,0.06),Vector3(x*0.62,1.35,-0.3),"fffdf2")
			wing.rotation.z = x*0.45
		Models.block(root,Vector3(0.1,1.6,0.1),Vector3(0.5,1.1,0.3),"ff9a3c")
		root.set_meta("tall",2.3)
	elif role == "Daemon":
		Models.ring(root,0.55,0.4,1.4,Vector3.UP*0.08,"7d1f1a",8)
		Models.ring(root,0.32,0.3,0.45,Vector3.UP*1.48,"a3281f",8)
		for x in [-1,1]:
			var horn = Models.ring(root,0.08,0.0,0.5,Vector3(x*0.22,1.85,0),"e8dcc0",6)
			horn.rotation.z = -x*0.5
			Models.block(root,Vector3(0.22,0.9,0.22),Vector3(x*0.62,1.0,0.1),"5e1612")
		root.set_meta("tall",2.5)
	else:
		var color = {"Air Elemental":"d8f0ff","Fire Elemental":"ff7a26",
			"Earth Elemental":"7a5a3a","Water Elemental":"3d8fd6"}[role]
		for i in 3:
			var blob = Models.part(root,SphereMesh.new(),Vector3.UP*(0.45+0.55*i),color)
			blob.scale = Vector3.ONE*(0.95-0.18*i)
			if role != "Earth Elemental":
				blob.material_override.emission_enabled = true
				blob.material_override.emission = Color(color)*0.5
		root.set_meta("tall",2.1)
