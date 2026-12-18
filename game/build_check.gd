# Detects a bridge build older than its sources: bridge/build.sh records an
# md5 per input in game/bin/build.stamp; the game compares them at start.
extends RefCounted

const STAMP = "game/bin/build.stamp"
# Inputs of game/bin: the native bridge, the simulation headers it compiles,
# and the data it stages (keep in sync with bridge/build.sh).
const SOURCES = [["bridge", ""], ["simulation", ".hpp"], ["content/balance/units", ".json"],
	["content/mechanics", ".json"]]
const FILES = ["content/prototype/scene.json"]

static func repo_root() -> String:
	return ProjectSettings.globalize_path("res://").path_join("..").simplify_path()

static func inputs(repo: String) -> Array:
	var paths = FILES.filter(func(path): return FileAccess.file_exists(repo.path_join(path)))
	for source in SOURCES:
		for name in DirAccess.get_files_at(repo.path_join(source[0])):
			if name.ends_with(source[1]):
				paths.append(source[0] + "/" + name)
	paths.sort()
	return paths

static func stamp(repo: String) -> String:
	var lines = ""
	for path in inputs(repo):
		lines += FileAccess.get_md5(repo.path_join(path)) + "  " + path + "\n"
	return lines

# Paths whose content differs from the last build, sorted; the stamp itself
# when there is none.
static func stale(repo: String) -> Array:
	var text = FileAccess.get_file_as_string(repo.path_join(STAMP))
	if text == "":
		return [STAMP]
	var built = {}
	for line in text.split("\n", false):
		var parts = line.split("  ", true, 1)
		if parts.size() == 2:
			built[parts[1]] = parts[0]
	var changed = []
	for path in inputs(repo):
		if built.get(path) != FileAccess.get_md5(repo.path_join(path)):
			changed.append(path)
		built.erase(path)
	changed.append_array(built.keys())
	changed.sort()
	return changed
