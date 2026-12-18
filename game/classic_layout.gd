extends RefCounted

# The Classic UI (T120): WBC2's layout adapted to a 1920x1080 screen. Each
# region is a rectangle in reference pixels. Smaller 16:9 screens scale the
# whole UI by height (1280x720 is 2/3); other shapes keep the left regions on
# the left, the right ones on the right and the message bar centred.
const REFERENCE = Vector2(1920, 1080)

# Region: [x, y, width, height, anchor]. Anchor "left", "right" or "centre".
const REGIONS = {
	# Top bar: army size left, message bar centre, day/night and resources right.
	"army": [0, 0, 200, 44, "left"],
	"idle": [204, 0, 130, 44, "left"],
	"next": [338, 0, 90, 44, "left"],
	"message": [590, 0, 740, 84, "centre"],
	"daynight": [1334, 0, 162, 44, "right"],
	"resources": [1500, 0, 420, 44, "right"],
	"notice": [1334, 48, 586, 32, "right"],
	# Just above the bottom left block: the card dialog, groups and the status line.
	"dialog": [8, 196, 760, 504, "left"],
	"groups": [8, 704, 992, 34, "left"],
	"status": [8, 742, 992, 34, "left"],
	# The bottom left block and its parts.
	"block": [0, 780, 1000, 300, "left"],
	"portrait": [14, 794, 190, 272, "left"],
	"selection": [212, 790, 452, 282, "left"],
	"gems": [672, 830, 48, 200, "left"],
	"commands": [728, 804, 258, 258, "left"],
	# Bottom right.
	"minimap": [1620, 780, 300, 300, "right"],
}
# Parts drawn inside the block.
const INSIDE_BLOCK = ["portrait", "selection", "gems", "commands"]
# The middle of the bottom edge: no control, the map shows through (as AoE2).
const OPEN = [1000, 780, 620, 300]

static func scale_for(screen: Vector2) -> float:
	return screen.y / REFERENCE.y

# The area the UI is laid out in, in reference pixels, for a screen size.
static func area(screen: Vector2) -> Vector2:
	return screen / scale_for(screen)

static func rect(region: String, room: Vector2 = REFERENCE) -> Rect2:
	var spec = REGIONS[region]
	var box = Rect2(spec[0], spec[1], spec[2], spec[3])
	var spare = room - REFERENCE
	match spec[4]:
		"right": box.position.x += spare.x
		"centre": box.position.x += spare.x / 2
	box.position.y += spare.y if box.position.y >= REFERENCE.y / 2 else 0.0
	return box

static func open_rect(room: Vector2 = REFERENCE) -> Rect2:
	var spare = room - REFERENCE
	return Rect2(OPEN[0], OPEN[1] + spare.y, OPEN[2] + spare.x, OPEN[3])
