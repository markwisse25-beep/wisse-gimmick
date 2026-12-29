"""Render product views from the same indexed geometry as the browser and the STL.

Run using the Blender 4.3 bpy Python module. Axes and dimensions are in mm.
"""

import bpy
import numpy as np
from mathutils import Vector
from math import sin, cos, radians
from pathlib import Path
import struct
import json
import os

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
OUT = Path(os.environ.get("OUT", str(ASSETS)))
S = int(os.environ.get("SIZE", 720))
model = os.environ.get("MODEL", "optie2_standaard")
params = json.loads((ROOT / "models_summary.json").read_text())[model]
width = params["outer_diam_mm"]

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = "CYCLES"
sc.cycles.samples = int(os.environ.get("SAMPLES", 10))
sc.cycles.max_bounces = 4
sc.cycles.use_denoising = True
sc.render.resolution_percentage = 100
sc.render.film_transparent = True
sc.render.image_settings.file_format = "WEBP"
sc.render.image_settings.quality = 93
sc.render.image_settings.color_mode = "RGBA"
sc.render.threads_mode = "FIXED"
sc.render.threads = 6
sc.view_settings.view_transform = "AgX"
sc.view_settings.look = "AgX - Medium High Contrast"
sc.view_settings.exposure = -0.65
world = bpy.data.worlds.new("Studio")
world.use_nodes = True
world.node_tree.nodes.get("Background").inputs[0].default_value = (0.85, 0.89, 1.0, 1.0)
world.node_tree.nodes.get("Background").inputs[1].default_value = 0.55
sc.world = world
obj = bpy.data.objects


def add(ob):
    sc.collection.objects.link(ob)
    return ob


def lamp(name, pos, size, power, color):
    data = bpy.data.lights.new(name, "AREA")
    data.shape = "DISK"
    data.energy = power * 1000
    data.size = size
    data.color = color
    a = add(obj.new(name, data))
    a.location = pos
    a.rotation_euler = (
        (Vector((0, 0, 30)) - a.location).to_track_quat("-Z", "Y").to_euler()
    )
    return a


def texture(nt, name, space):
    node = nt.nodes.new("ShaderNodeTexImage")
    node.image = bpy.data.images.load(str(ASSETS / name), check_existing=True)
    node.image.colorspace_settings.name = space
    return node


def mat(name, color, rough=0.42):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    shader = m.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = (*color, 1)
    shader.inputs["Roughness"].default_value = rough
    return m, shader


def outer(color):
    m, p = mat("Outer " + color, (0.50, 0.225, 0.040), 0.47)
    nt = m.node_tree
    diff = texture(nt, "skin.jpg", "sRGB")
    nor = texture(nt, "normal.jpg", "Non-Color")
    normal = nt.nodes.new("ShaderNodeNormalMap")
    nt.links.new(nor.outputs[0], normal.inputs["Color"])
    normal.inputs["Strength"].default_value = 0.62
    nt.links.new(normal.outputs[0], p.inputs["Normal"])
    if color == "geel":
        nt.links.new(diff.outputs[0], p.inputs["Base Color"])
    else:
        lum = nt.nodes.new("ShaderNodeRGBToBW")
        nt.links.new(diff.outputs[0], lum.inputs[0])
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        c = ramp.color_ramp
        c.elements[0].position = 0.013
        c.elements[1].position = 0.8
        mid = c.elements.new(0.255)
        if color == "rood":
            c.elements[0].color = (0.027, 0.001, 0.005, 1)
            mid.color = (0.235, 0.018, 0.062, 1)
            c.elements[-1].color = (0.70, 0.30, 0.40, 1)
        else:
            c.elements[0].color = (0.16, 0.085, 0.025, 1)
            mid.color = (0.78, 0.74, 0.54, 1)
            c.elements[-1].color = (1.0, 0.98, 0.93, 1)
        nt.links.new(lum.outputs[0], ramp.inputs[0])
        nt.links.new(ramp.outputs[0], p.inputs["Base Color"])
    return m


def print_mat(col):
    colors = {
        "geel": (0.56, 0.211, 0.024),
        "rood": (0.25, 0.023, 0.052),
        "wit": (0.795, 0.733, 0.59),
    }
    m, p = mat("PLA " + col, colors[col], 0.49)
    nt = m.node_tree
    tex = nt.nodes.new("ShaderNodeTexCoord")
    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.wave_type = "BANDS"
    wave.bands_direction = "Z"
    wave.inputs["Scale"].default_value = 10.4
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.19
    bump.inputs["Distance"].default_value = 0.033
    nt.links.new(tex.outputs["Object"], wave.inputs["Vector"])
    nt.links.new(wave.outputs[0], bump.inputs["Height"])
    nt.links.new(bump.outputs[0], p.inputs["Normal"])
    return m


def get_part(f, name):
    n, nf, skin = struct.unpack("<III", f.read(12))
    p = np.frombuffer(f.read(n * 32), "<f4").reshape(n, 8)
    faces = np.frombuffer(f.read(nf * 6), "<u2").reshape(nf, 3)
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(p[:, :3].tolist(), [], faces.tolist())
    mesh.update()
    uv = mesh.uv_layers.new(name="Skin")
    coords = p[faces.ravel(), 6:8].copy()
    coords[:, 1] = 1.0 - coords[:, 1]
    uv.data.foreach_set("uv", coords.ravel())
    mesh.polygons.foreach_set("use_smooth", np.ones(nf, dtype=bool))
    mesh.normals_split_custom_set_from_vertices(p[:, 3:6].tolist())
    obj3 = add(obj.new(name, mesh))
    mesh.materials.append(None)
    mesh.materials.append(None)
    mesh.polygons.foreach_set("material_index", (np.arange(nf) >= skin).astype("i"))
    return obj3


with (ASSETS / (model + ".bin")).open("rb") as f:
    assert f.read(4) == b"WUI1"
    base = get_part(f, "Onderkant")
    cap = get_part(f, "Bovenkap")

camera = add(obj.new("Camera", bpy.data.cameras.new("Camera")))
sc.camera = camera
camera.data.lens = 74
camera.data.clip_start = 0.1
camera.data.clip_end = 3500
key = lamp("Key", (-80, -85, 130), 90, 400, (1.0, 0.935, 0.84))
fill = lamp("Fill", (92, -22, 85), 115, 103, (0.86, 0.94, 1.0))
rim = lamp("Rim", (40, 85, 105), 60, 340, (1.0, 0.87, 0.66))
bpy.ops.mesh.primitive_plane_add(size=2000)
ground = bpy.context.object
ground.data.materials.append(mat("Ground", (0.81, 0.76, 0.68), 0.85)[0])
ground.is_shadow_catcher = False
ground.visible_camera = False


def render(angle, color, style, opened, name):
    pla = print_mat(color)
    skin = outer(color) if style == "skin" else pla
    for part in (base, cap):
        part.data.materials[0] = skin
        part.data.materials[1] = pla
        part.rotation_euler.z = radians(angle)
    cap.location.z = params["H_seam"] + (
        params["H_core"] + width * 0.163 if opened else 0
    )
    if opened:
        cap.rotation_euler.z += radians(params["route"][-1][0])
    h = width + cap.location.z - params["H_seam"]
    a = radians(18 if opened else 12.5)
    ctr = Vector((0.0, 0.0, h * (0.475 if opened else 0.455)))
    distance = h * (2.68 if opened else 2.67)
    camera.location = ctr + Vector((0, -distance * cos(a), distance * sin(a)))
    camera.rotation_euler = (ctr - camera.location).to_track_quat("-Z", "Y").to_euler()
    sc.render.resolution_x = S
    sc.render.resolution_y = S
    sc.render.filepath = str(OUT / (name + ".webp"))
    bpy.ops.render.render(write_still=True)


def product_set():
    for style in ("skin", "print"):
        for color in ("geel", "rood", "wit"):
            if model == "optie2_standaard":
                render(244, color, style, False, f"{color}-{style}")
            render(244, color, style, True, f"{color}-{style}-{model[5]}")


if os.environ.get("VIEWS"):
    for spec in os.environ["VIEWS"].split(";"):
        a, color, style, opened, name = spec.split(",")
        render(float(a), color, style, bool(int(opened)), name)
else:
    OUT = ASSETS / "views"
    OUT.mkdir(exist_ok=True)
    product_set()
