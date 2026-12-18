extends MeshInstance3D

# Veils the ground from the simulation's vision grid. One cell is one world unit.
# The map is 216 units square, from x=-54 to 162 and z=-108 to 108 (T093).
const SIDE = 216
const CENTER_X = 54.0
const WEST = CENTER_X - SIDE/2.0
const GROUND = 520.0 # Reaches past the view from any corner of the map
enum {UNSEEN, EXPLORED, VISIBLE}
const VEIL = """
float veil(sampler2D cells, vec2 uv) {
	float state = texture(cells, uv).r * 255.0;
	return state < 1.0 ? mix(0.94, 0.5, state) : mix(0.5, 0.0, state - 1.0);
}
"""
const SHADER = """
shader_type spatial;
render_mode unshaded, depth_test_disabled, shadows_disabled;
uniform sampler2D vision : filter_linear, repeat_disable;
uniform float scale;
""" + VEIL + """
void fragment() {
	ALBEDO = vec3(0.02, 0.04, 0.07);
	ALPHA = veil(vision, (UV - 0.5) * scale + 0.5);
}
"""

var sim
var cells := PackedByteArray()
var texture: ImageTexture

func _init(simulation):
	sim = simulation
	name = "Fog"
	var plane = PlaneMesh.new()
	plane.size = Vector2.ONE * GROUND
	mesh = plane
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	position.x = CENTER_X
	texture = ImageTexture.create_from_image(Image.create_empty(SIDE,SIDE,false,Image.FORMAT_R8))
	var shader = Shader.new()
	shader.code = SHADER
	var material = ShaderMaterial.new()
	material.shader = shader
	material.set_shader_parameter("vision",texture)
	material.set_shader_parameter("scale",GROUND/SIDE)
	material_override = material

func refresh():
	var latest = sim.vision()
	if latest == cells:
		return
	cells = latest
	texture.update(Image.create_from_data(SIDE,SIDE,false,Image.FORMAT_R8,cells))
	for tree in get_tree().get_nodes_in_group("trees"):
		tree.visible = state_at(tree.position) != UNSEEN

func state_at(world: Vector3) -> int:
	var column = clampi(floori(world.x - WEST),0,SIDE-1)
	var row = clampi(floori(world.z + SIDE/2.0),0,SIDE-1)
	return cells[row*SIDE + column]
