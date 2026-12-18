extends SceneTree

# A stale bridge build (sources or staged data changed since bridge/build.sh)
# is reported, so the game never runs new scripts on an old simulation.
const BuildCheck = preload("res://build_check.gd")

func write(path: String, text: String):
	DirAccess.make_dir_recursive_absolute(path.get_base_dir())
	var file = FileAccess.open(path, FileAccess.WRITE)
	file.store_string(text)
	file.close()

func _initialize():
	var repo = OS.get_cache_dir().path_join("warlords-build-check-%d" % Time.get_ticks_usec())
	write(repo + "/bridge/extension.cpp", "a")
	write(repo + "/simulation/world.hpp", "b")
	write(repo + "/simulation/world_test.cpp", "ignored")
	write(repo + "/content/prototype/scene.json", "{}")
	write(repo + "/content/balance/units/knight.json", "{}")
	write(repo + "/content/mechanics/conversion.json", "{}")
	# Missing stamp: a build older than this check.
	assert(BuildCheck.stale(repo) == ["game/bin/build.stamp"])
	write(repo + "/game/bin/build.stamp", BuildCheck.stamp(repo))
	assert(BuildCheck.stale(repo) == [])
	# A test file is not part of the build.
	write(repo + "/simulation/world_test.cpp", "changed")
	assert(BuildCheck.stale(repo) == [])
	write(repo + "/simulation/world.hpp", "c")
	write(repo + "/content/mechanics/repair.json", "{}")
	DirAccess.remove_absolute(repo + "/content/balance/units/knight.json")
	assert(BuildCheck.stale(repo) == ["content/balance/units/knight.json",
		"content/mechanics/repair.json", "simulation/world.hpp"])
	# The real checkout was just built by verify.sh.
	assert(BuildCheck.stale(BuildCheck.repo_root()) == [])
	# The game shows nothing on a fresh build and a banner on a stale one.
	root.content_scale_size = Vector2i(960,540)
	root.content_scale_mode = Window.CONTENT_SCALE_MODE_VIEWPORT
	var scene = load("res://main.tscn").instantiate()
	root.add_child(scene)
	await process_frame
	scene.set_process(false)
	assert(not scene.build_warning.visible)
	scene.show_build_warning(["simulation/world.hpp", "content/mechanics/repair.json"])
	assert(scene.build_warning.visible)
	assert(scene.build_warning.text.begins_with("Out-of-date build (2 changed files)."))
	assert("bridge/build.sh" in scene.build_warning.text)
	print("Build check passed")
	quit()
