extends RefCounted

# Matches start without a Palace (T102). Tests of features that need one
# standing put back the Palaces both sides had at tick 1 before: blue 6 at
# (-6,-3) and red 7 at (114,3), after the four units.
static func with_palaces(text: String) -> String:
	var end = "\n  ],\n  \"resources\""
	assert(text.count(end) == 1)
	return text.replace(end, ",\n    {\"id\": 6, \"type\": \"palace\", \"tick\": 1, \"x\": -6, \"z\": -3, \"team\": 1}," +
		"\n    {\"id\": 7, \"type\": \"palace\", \"tick\": 1, \"x\": 114, \"z\": 3, \"team\": 2}" + end)

static func scene_with_palaces() -> String:
	return with_palaces(FileAccess.get_file_as_string("res://bin/scene.json"))
