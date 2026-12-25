"""Shared helpers for the T126 spike's editor scripts: texture import with
the right compression per map type, and a small material graph builder.

Scripts run through scripts/run_py.sh import it with:
    sys.path.insert(0, os.path.dirname(os.path.abspath(sys.argv[0])))
    import matgraph; importlib.reload(matgraph)
"""
import os

import unreal

eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()

# kind -> (compression, sRGB, flip green, sampler type)
KINDS = {
    "color": (unreal.TextureCompressionSettings.TC_DEFAULT, True, False,
              unreal.MaterialSamplerType.SAMPLERTYPE_COLOR),
    "normal": (unreal.TextureCompressionSettings.TC_NORMALMAP, False, False,
               unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL),
    # OpenGL normals (Poly Haven model maps): flip green for Unreal
    "normal_gl": (unreal.TextureCompressionSettings.TC_NORMALMAP, False, True,
                  unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL),
    "mask": (unreal.TextureCompressionSettings.TC_MASKS, False, False,
             unreal.MaterialSamplerType.SAMPLERTYPE_MASKS),
}
SHARED_WRAP = unreal.SamplerSourceMode.SSM_WRAP_WORLD_GROUP_SETTINGS


def import_textures(files, dest):
    """files: {asset name: (source path, kind)}. Returns {name: Texture2D}."""
    tasks = []
    for name, (path, _) in files.items():
        t = unreal.AssetImportTask()
        t.set_editor_property("filename", path)
        t.set_editor_property("destination_path", dest)
        t.set_editor_property("destination_name", name)
        t.set_editor_property("replace_existing", True)
        t.set_editor_property("automated", True)
        t.set_editor_property("save", False)
        tasks.append(t)
    tools.import_asset_tasks(tasks)
    out = {}
    for name, (path, kind) in files.items():
        a = eal.load_asset(f"{dest}/{name}")
        if a is None:
            raise RuntimeError(f"texture import failed: {path}")
        comp, srgb, flip, _ = KINDS[kind]
        a.set_editor_property("compression_settings", comp)
        a.set_editor_property("srgb", srgb)
        a.set_editor_property("flip_green_channel", flip)
        eal.save_loaded_asset(a)
        out[name] = a
    return out


def kind_of(texture):
    comp = texture.get_editor_property("compression_settings")
    if comp == unreal.TextureCompressionSettings.TC_NORMALMAP:
        return "normal"
    if comp == unreal.TextureCompressionSettings.TC_MASKS:
        return "mask"
    return "color"


def material(path):
    """Open the material at path with an empty graph, creating it if needed."""
    folder, name = path.rsplit("/", 1)
    if eal.does_asset_exist(path):
        m = eal.load_asset(path)
        mel.delete_all_material_expressions(m)
    else:
        m = tools.create_asset(name, folder, unreal.Material, unreal.MaterialFactoryNew())
    return m


def finish(m):
    mel.recompile_material(m)
    eal.save_loaded_asset(m)


def struct(cls, **props):
    """These editor structs take no constructor arguments."""
    v = cls()
    for k, x in props.items():
        v.set_editor_property(k, x)
    return v


class Graph:
    def __init__(self, m):
        self.m = m
        self.y = 0

    def node(self, cls, x=-600, **props):
        e = mel.create_material_expression(self.m, cls, x, self.y)
        self.y += 140
        for k, v in props.items():
            e.set_editor_property(k, v)
        return e

    def link(self, a, out, b, inp):
        if not mel.connect_material_expressions(a, out, b, inp):
            raise RuntimeError(f"connect {a.get_name()}.{out} -> {b.get_name()}.{inp} failed")

    def const(self, v):
        return self.node(unreal.MaterialExpressionConstant, r=v)

    def op(self, cls, a, b, a_out="", b_out=""):
        e = self.node(cls)
        self.link(a, a_out, e, "A")
        self.link(b, b_out, e, "B")
        return e

    def lerp(self, a, b, alpha, a_out="", b_out="", alpha_out=""):
        e = self.node(unreal.MaterialExpressionLinearInterpolate)
        self.link(a, a_out, e, "A")
        self.link(b, b_out, e, "B")
        if isinstance(alpha, float):
            e.set_editor_property("const_alpha", alpha)
        else:
            self.link(alpha, alpha_out, e, "Alpha")
        return e

    def tex(self, texture, uv=None, param=None):
        """Texture sample (or texture parameter when param is a name),
        sampler type from the texture's compression, shared wrap sampler."""
        cls = (unreal.MaterialExpressionTextureSampleParameter2D if param
               else unreal.MaterialExpressionTextureSample)
        e = self.node(cls, texture=texture, sampler_type=KINDS[kind_of(texture)][3],
                      sampler_source=SHARED_WRAP)
        if param:
            e.set_editor_property("parameter_name", param)
        if uv is not None:
            self.link(uv, "", e, "UVs")
        return e

    def hlsl(self, code, inputs, outputs):
        """Custom HLSL node. inputs: {name: (expression, output)}; outputs:
        {name: number of floats}, the first one is the node's own result."""
        types = {1: unreal.CustomMaterialOutputType.CMOT_FLOAT1, 2: unreal.CustomMaterialOutputType.CMOT_FLOAT2,
                 3: unreal.CustomMaterialOutputType.CMOT_FLOAT3, 4: unreal.CustomMaterialOutputType.CMOT_FLOAT4}
        names = list(outputs)
        e = self.node(unreal.MaterialExpressionCustom, code=code, output_type=types[outputs[names[0]]],
                      inputs=[struct(unreal.CustomInput, input_name=n) for n in inputs],
                      additional_outputs=[struct(unreal.CustomOutput, output_name=n, output_type=types[outputs[n]])
                                          for n in names[1:]])
        for n, (src, out) in inputs.items():
            self.link(src, out, e, n)
        return e

    def scalar(self, name, value):
        return self.node(unreal.MaterialExpressionScalarParameter, parameter_name=name, default_value=value)

    def vector(self, name, rgb):
        return self.node(unreal.MaterialExpressionVectorParameter, parameter_name=name,
                         default_value=unreal.LinearColor(*rgb, 1.0))

    def out(self, e, prop, out=""):
        if not mel.connect_material_property(e, out, prop):
            raise RuntimeError(f"connect to {prop} failed")


def source_dir():
    return os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), "SourceArt")
