extends RefCounted

# Messages of the match with the place each one is about (T120). The message
# bar shows the newest; Space goes to it, and each further Space steps back
# to an older one, then starts again at the newest.
const KEPT = 30

var entries = [] # {text, place: Vector3}, oldest first
var cursor := -1 # Entry shown by the last Space, -1 when none

func clear():
	entries.clear()
	cursor = -1

func post(text: String, place: Vector3):
	entries.append({"text": text, "place": place})
	if entries.size() > KEPT:
		entries.pop_front()
	cursor = -1

# The next message for Space, or an empty dictionary when there is none.
func cycle() -> Dictionary:
	if entries.is_empty():
		return {}
	cursor = entries.size() - 1 if cursor <= 0 else cursor - 1
	return entries[cursor]

# The entry the bar shows: the one Space went to, else the newest.
func shown() -> Dictionary:
	if entries.is_empty():
		return {}
	return entries[cursor] if cursor >= 0 else entries.back()
