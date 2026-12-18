extends MeshInstance3D

# Raised ground (T107). The simulation gives each map cell of 2 world units a
# ground: 0, 2 and 4 for low, middle and high, odd on a ramp between two
# levels. Low ground is the landscape plane; this mesh draws the tops of the
# raised cells and ramps, and rock walls where heights differ (cliffs).
const RISE = 1.2 # World units per level
const SIDE = 108
const CELL = 2.0
const WEST = -54.0
const SOUTH = -108.0
const INSIDE = 0.01 # Samples a cell just inside its edge
const TOPS = [Color("739657"), Color("8aa862"), Color("8aa862"), Color("a3b86e"), Color("a3b86e")]
const RAMP = Color("b59a6a")
const ROCK = Color("7d6f5e")

var sim
var grounds := PackedByteArray()
var raised := false

func _init(simulation):
	sim = simulation
	name = "Terrain"
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	var paint = StandardMaterial3D.new()
	paint.vertex_color_use_as_albedo = true
	paint.cull_mode = BaseMaterial3D.CULL_DISABLED
	paint.roughness = 1.0
	material_override = paint

# Height of the ground at x, z in world units.
func height(x: float, z: float) -> float:
	return sim.ground_height(x,z) * RISE if raised else 0.0

# Rebuilds the mesh when the map's heights change (after a reset).
func build():
	var latest = sim.grounds()
	if latest == grounds and mesh != null:
		return
	grounds = latest
	raised = grounds.count(0) != grounds.size()
	var tool = SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	var faces = 0
	for j in SIDE:
		for i in SIDE:
			var code = grounds[j*SIDE+i]
			if code:
				faces += top(tool,i,j,code)
			# The edges toward +x and +z, when either side is raised.
			if i+1 < SIDE and (code or grounds[j*SIDE+i+1]):
				faces += wall(tool,Vector2(WEST+(i+1)*CELL,SOUTH+j*CELL),Vector2(0,CELL),Vector2(1,0))
			if j+1 < SIDE and (code or grounds[(j+1)*SIDE+i]):
				faces += wall(tool,Vector2(WEST+i*CELL,SOUTH+(j+1)*CELL),Vector2(CELL,0),Vector2(0,1))
	mesh = tool.commit() if faces else null
	# Trees stand on the ground they grow on.
	for tree in get_tree().get_nodes_in_group("trees") if is_inside_tree() else []:
		tree.position.y = height(tree.position.x,tree.position.z)

func top(tool: SurfaceTool, i: int, j: int, code: int) -> int:
	var x0 = WEST + i*CELL
	var z0 = SOUTH + j*CELL
	var corners = []
	for c in [Vector2(0,0),Vector2(1,0),Vector2(1,1),Vector2(0,1)]:
		var x = x0 + c.x*CELL
		var z = z0 + c.y*CELL
		var inside_x = x + (INSIDE if c.x == 0 else -INSIDE)
		var inside_z = z + (INSIDE if c.y == 0 else -INSIDE)
		corners.append(Vector3(x,height(inside_x,inside_z),z))
	var color = RAMP if code % 2 else TOPS[code]
	quad(tool,corners,color)
	return 1

# A wall along the edge from start to start+run, between the cell behind it
# (toward -normal) and the one in front. Its ends rise from the lower ground
# to the higher at each end; level edges draw nothing.
func wall(tool: SurfaceTool, start: Vector2, run: Vector2, normal: Vector2) -> int:
	var ends = [start, start+run]
	var low = []
	var high = []
	for p in ends:
		var behind = p - normal*INSIDE + run.normalized()*(INSIDE if p == start else -INSIDE)
		var front = p + normal*INSIDE + run.normalized()*(INSIDE if p == start else -INSIDE)
		var a = height(behind.x,behind.y)
		var b = height(front.x,front.y)
		low.append(min(a,b))
		high.append(max(a,b))
	if is_equal_approx(low[0],high[0]) and is_equal_approx(low[1],high[1]):
		return 0
	quad(tool,[Vector3(ends[0].x,low[0],ends[0].y),Vector3(ends[1].x,low[1],ends[1].y),
		Vector3(ends[1].x,high[1],ends[1].y),Vector3(ends[0].x,high[0],ends[0].y)],ROCK)
	return 1

func quad(tool: SurfaceTool, corners: Array, color: Color):
	var normal = (corners[3]-corners[0]).cross(corners[1]-corners[0]).normalized()
	if normal.y < 0:
		normal = -normal
	for index in [0,1,2,0,2,3]:
		tool.set_color(color)
		tool.set_normal(normal)
		tool.add_vertex(corners[index])

# The ground under a screen point: where the view ray first meets the raised
# ground, else the low plane.
func pick(camera: Camera3D, screen: Vector2):
	var origin = camera.project_ray_origin(screen)
	var direction = camera.project_ray_normal(screen)
	var flat = Plane(Vector3.UP,0).intersects_ray(origin,direction)
	if not raised or flat == null:
		return flat
	var above = Plane(Vector3.UP,2*RISE+0.1).intersects_ray(origin,direction)
	if above == null:
		return flat
	var step = direction * (0.05 / -direction.y)
	var below = above + step
	while below.y > height(below.x,below.z):
		if below.y < 0:
			return flat
		above = below
		below += step
	for i in 10:
		var middle = (above+below)/2
		if middle.y > height(middle.x,middle.z):
			above = middle
		else:
			below = middle
	var hit = height(below.x,below.z)
	return flat if is_zero_approx(hit) else Vector3(below.x,hit,below.z)
