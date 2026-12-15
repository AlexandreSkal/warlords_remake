extends SceneTree

func _initialize():
	var sim = ClassDB.instantiate("WarlordsSimulation")
	assert(sim.has_method("economy"))
	assert(sim.reset(FileAccess.get_file_as_string("res://bin/scene.json")) == "")
	sim.step()
	assert(sim.economy().gold == 80 and sim.deposits().size() == 4)
	assert(sim.gather(1,0))
	for i in 40:
		sim.step()
	assert(sim.economy().gold == 90)
	assert(sim.can_build("barracks",-200,0))
	assert(sim.build("barracks",-200,0))
	assert(sim.sites()[5] == [80,0,0])
	for i in 80:
		sim.step()
	assert(sim.train(5))
	assert(sim.sites()[5] == [0,1,60])
	for i in 60:
		sim.step()
	assert(sim.snapshot().back()[0] == 6)
	quit()
