extends RefCounted

# Human buildings and troops beyond the first prototype, as original low-poly shapes.
const Models = preload("res://visuals/models.gd")
const STONE = "d9ccb0"
const WALL = "eec283"
const WOOD = "654537"
const DARK = "493443"
const GOLD = "ffbe42"

static func cloth(enemy) -> String:
	return "af374b" if enemy else "255b9b"

# Two sloped planes over a box of the given width (x) and depth (z).
static func roof(root, width, depth, height, centre, color):
	for side in [-1,1]:
		var plane = Models.block(root,Vector3(width,0.16,depth*0.64),centre+Vector3(0,height,side*depth*0.25),color)
		plane.rotation.x = side*0.6

static func raise(root, enemy, kind):
	match kind:
		"smithy": smithy(root,enemy)
		"archery range": archery_range(root,enemy)
		"stables": stables(root,enemy)
		"market": market(root,enemy)
		"cathedral": cathedral(root,enemy)
		"library": library(root,enemy)

static func smithy(root, enemy):
	Models.ring(root,1.85,1.7,0.2,Vector3.ZERO,"6b5a4d")
	Models.block(root,Vector3(1.9,1.3,1.7),Vector3(-0.4,0.82,-0.2),"b9ab98")
	roof(root,2.2,1.9,1.75,Vector3(-0.4,0,-0.2),cloth(enemy))
	Models.ring(root,0.36,0.28,2.7,Vector3(-0.95,0.2,-0.7),"7d6f66",6)
	Models.ring(root,0.2,0.2,0.12,Vector3(-0.95,2.9,-0.7),"ff7b2e",6)
	Models.block(root,Vector3(0.6,0.75,0.12),Vector3(-0.4,0.58,0.67),"ff8a35")
	# Anvil and a stack of blades outside
	Models.ring(root,0.22,0.26,0.4,Vector3(1.05,0.2,0.6),WOOD,8)
	Models.block(root,Vector3(0.75,0.2,0.28),Vector3(1.05,0.7,0.6),"596470")
	for i in 3:
		var blade = Models.block(root,Vector3(0.08,0.95,0.14),Vector3(0.85+0.25*i,0.65,-0.6),"c3cfd8")
		blade.rotation.x = -0.3

static func archery_range(root, enemy):
	Models.ring(root,1.35,1.28,0.12,Vector3.ZERO,"87795a",8)
	Models.block(root,Vector3(1.3,0.95,0.8),Vector3(-0.25,0.6,-0.65),WALL)
	roof(root,1.55,1.0,1.28,Vector3(-0.25,0,-0.65),cloth(enemy))
	for x in [-0.6,0.5]:
		for z in [0.5]:
			Models.block(root,Vector3(0.08,0.8,0.08),Vector3(x,0.5,z-0.1),WOOD)
			for layer in [[0.42,"f5efe0"],[0.29,"cf3f3f"],[0.14,GOLD]]:
				var target = Models.ring(root,layer[0],layer[0],0.06,Vector3(x,0.95,z+0.2*(0.5-layer[0])),layer[1],16)
				target.rotation.x = PI/2 - 0.2

static func stables(root, enemy):
	Models.ring(root,1.85,1.75,0.16,Vector3.ZERO,"8a7350")
	Models.block(root,Vector3(2.7,1.15,1.3),Vector3(0,0.73,-0.45),"c98f58")
	roof(root,3.0,1.6,1.55,Vector3(0,0,-0.45),cloth(enemy))
	for x in [-0.9,0,0.9]:
		Models.block(root,Vector3(0.62,0.85,0.1),Vector3(x,0.58,0.22),DARK)
	for x in [-1.3,-0.45,0.45,1.3]:
		Models.block(root,Vector3(0.1,0.6,0.1),Vector3(x,0.4,1.15),WOOD)
	for y in [0.35,0.6]:
		Models.block(root,Vector3(2.7,0.07,0.07),Vector3(0,y,1.15),WOOD)
	Models.ring(root,0.32,0.32,0.42,Vector3(1.15,0.15,0.65),"e3c15a",10)

static func market(root, enemy):
	Models.ring(root,1.85,1.75,0.14,Vector3.ZERO,"b69c74")
	for stall in [[-0.85,-0.55,cloth(enemy)],[0.85,-0.45,"d9822b"],[0,0.75,"4d8a55"]]:
		var at = Vector3(stall[0],0,stall[1])
		Models.block(root,Vector3(1.15,0.45,0.6),at+Vector3.UP*0.36,WOOD)
		for x in [-0.52,0.52]:
			Models.block(root,Vector3(0.07,1.25,0.07),at+Vector3(x,0.75,0.35),WOOD)
		for i in 5:
			var strip = Models.block(root,Vector3(0.25,0.07,1.0),at+Vector3(-0.5+0.25*i,1.4,0.08),stall[2] if i%2==0 else "fff3d6")
			strip.rotation.x = 0.28
		for i in 3:
			Models.ring(root,0.13,0.05,0.16,at+Vector3(-0.3+0.3*i,0.58,0),[GOLD,"cf4a3c","8fbf4d"][i],6)

static func cathedral(root, enemy):
	Models.ring(root,1.75,1.65,0.22,Vector3.ZERO,"9b9080",8)
	Models.block(root,Vector3(1.25,1.9,2.3),Vector3(0.25,1.15,0),STONE)
	for side in [-1,1]:
		var plane = Models.block(root,Vector3(1.0,0.16,2.5),Vector3(0.25+side*0.36,2.4,0),cloth(enemy))
		plane.rotation.z = -side*0.75
	Models.block(root,Vector3(0.8,2.9,0.8),Vector3(-0.75,1.65,0.6),"e8dcc2")
	Models.ring(root,0.62,0.03,1.35,Vector3(-0.75,3.1,0.6),cloth(enemy),4)
	Models.block(root,Vector3(0.07,0.55,0.07),Vector3(-0.75,4.65,0.6),GOLD)
	Models.block(root,Vector3(0.32,0.07,0.07),Vector3(-0.75,4.72,0.6),GOLD)
	Models.block(root,Vector3(0.5,0.9,0.1),Vector3(0.3,0.67,1.17),DARK)
	var rose = Models.ring(root,0.3,0.3,0.08,Vector3(0.3,1.72,1.14),"7fc4ff",12)
	rose.rotation.x = PI/2

static func library(root, enemy):
	Models.ring(root,1.45,1.35,0.3,Vector3.ZERO,"b7ab98",8)
	Models.ring(root,0.95,0.95,1.5,Vector3.UP*0.3,STONE,8)
	for i in 8:
		Models.ring(root,0.13,0.11,1.5,Vector3(1.15,0.3,0).rotated(Vector3.UP,i*TAU/8),"fff4dc",6)
	Models.ring(root,1.35,1.3,0.2,Vector3.UP*1.8,"b7ab98",8)
	Models.ring(root,1.1,0.75,0.5,Vector3.UP*2.0,cloth(enemy),8)
	Models.ring(root,0.75,0.1,0.45,Vector3.UP*2.5,cloth(enemy),8)
	Models.ring(root,0.16,0.02,0.4,Vector3.UP*2.95,GOLD,6)
	Models.block(root,Vector3(0.5,1.0,0.1),Vector3(0,0.85,0.95),DARK)

# Horse, pike or bow on top of the common soldier.
static func equip(root, enemy, role):
	if role in ["Mercenary","Knight","Knight Lord"]:
		for part in root.get_children().slice(1):
			part.position.y += 0.62
		var coat = {"Mercenary":"8a5a36","Knight":"d8cdbb","Knight Lord":"3c3a44"}[role]
		Models.block(root,Vector3(0.5,0.5,1.25),Vector3(0,0.78,0),coat)
		Models.block(root,Vector3(0.6,0.42,0.75),Vector3(0,0.72,-0.05),cloth(enemy))
		var neck = Models.block(root,Vector3(0.28,0.7,0.34),Vector3(0,1.2,0.66),coat)
		neck.rotation.x = 0.45
		Models.block(root,Vector3(0.26,0.28,0.55),Vector3(0,1.5,0.95),coat)
		for x in [-0.17,0.17]:
			for z in [-0.48,0.48]:
				Models.block(root,Vector3(0.14,0.5,0.14),Vector3(x,0.3,z),coat)
		Models.block(root,Vector3(0.12,0.5,0.12),Vector3(0,0.85,-0.7),WOOD)
		root.set_meta("tall",2.75)
	elif role == "Pikeman":
		Models.ring(root,0.035,0.035,2.5,Vector3(0.42,0.1,0.15),WOOD,6)
		Models.ring(root,0.1,0,0.35,Vector3(0.42,2.6,0.15),"dfe8ee",4)
		Models.ring(root,0.42,0.3,0.16,Vector3.UP*1.48,"919ba9",8)
		root.set_meta("tall",2.4)
	elif role == "Squire":
		for i in 5:
			var angle = (i-2)*0.42
			var limb = Models.block(root,Vector3(0.06,0.3,0.06),Vector3(0.42,0.95+sin(angle)*0.55,0.1+cos(angle)*0.35),"8a5a2e")
			limb.rotation.x = -angle
		Models.ring(root,0.13,0.15,0.55,Vector3(-0.12,0.75,-0.4),WOOD,6)
		Models.ring(root,0.4,0.05,0.5,Vector3.UP*1.36,"4d7a42",8)

static func giant(root, enemy, role):
	if role == "Catapult":
		Models.block(root,Vector3(0.95,0.2,1.6),Vector3(0,0.5,0),"87613d")
		for x in [-0.55,0.55]:
			for z in [-0.55,0.55]:
				var wheel = Models.ring(root,0.32,0.32,0.12,Vector3(x,0.32,z),WOOD,12)
				wheel.rotation.z = PI/2
			Models.block(root,Vector3(0.12,0.95,0.12),Vector3(x*0.7,1.0,0.2),WOOD)
		var arm = Models.block(root,Vector3(0.13,0.13,1.75),Vector3(0,1.2,-0.2),"a37a4c")
		arm.rotation.x = 0.5
		Models.ring(root,0.26,0.3,0.14,Vector3(0,1.6,-0.95),WOOD,8)
		Models.ring(root,0.2,0.14,0.28,Vector3(0,1.68,-0.95),"8d9299",6)
		Models.block(root,Vector3(0.5,0.32,0.05),Vector3(0,0.85,0.82),cloth(enemy))
		root.set_meta("tall",2.2)
		return
	for part in [[0.75,0.62,0.12,0.0,"edba60"],[0.62,0.45,1.2,0.75,"f4e3b0"],[0.5,0.56,0.16,1.9,GOLD],[0.36,0.36,0.5,2.05,"efae74"],[0.48,0.5,0.22,2.45,GOLD]]:
		Models.ring(root,part[0],part[1],part[2],Vector3.UP*part[3],part[4],10)
	for x in [-0.25,0.25]:
		Models.block(root,Vector3(0.32,0.75,0.4),Vector3(x,0.45,0),"b98a36")
		var wing = Models.block(root,Vector3(1.15,1.35,0.08),Vector3(x*3.6,1.9,-0.4),"fffdf2")
		wing.rotation.z = signf(x)*0.5
	var sword = Models.block(root,Vector3(0.14,2.2,0.2),Vector3(0.75,1.9,0.4),"ff8a35")
	sword.rotation.x = 0.25
	Models.block(root,Vector3(0.6,0.9,0.12),Vector3(-0.5,1.35,0.5),cloth(enemy))
	root.set_meta("tall",3.3)
