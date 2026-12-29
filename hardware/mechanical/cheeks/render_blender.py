# SPDX-FileCopyrightText: 2026 Lari Mahlio
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
"""Concept renders of the oak cheeks in the prototype frame (Blender 4.x / 5.x, Cycles).

Run cheeks.py first (it writes the meshes to build/), then:

    /Applications/Blender.app/Contents/MacOS/Blender -b -P render_blender.py [-- --samples 96 --views hero,top,side,rear,legends,jacks,frame]

Writes renders/<view>.png next to this file. The oak is a 3D shader built from the recipe in oak.py: growth rings
around a pith axis that runs front to back, so the side faces show flat-sawn grain and the ends show end grain.
"""
import json
import math
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import oak  # noqa: E402  (numpy is not needed for the constants)

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SAMPLES = int(ARGS[ARGS.index("--samples") + 1]) if "--samples" in ARGS else 96
VIEWS = ARGS[ARGS.index("--views") + 1].split(",") if "--views" in ARGS else ["hero", "top", "side", "rear", "legends", "knobs", "fader", "jacks", "frame"]
RES = (1800, 1100)
SCALE = int(ARGS[ARGS.index("--percent") + 1]) if "--percent" in ARGS else 100
MM = 0.001
with open(os.path.join(HERE, "web", "scene.json")) as _f:
    UNIT = json.load(_f)[0]          # frame facts from cheeks.py
W = UNIT["inside"]

# FreeCAD group name -> material key (see FINISH in cheeks.py)
CONTROLS = ("label_", "knob_", "cap_", "fader_", "led_", "pointers", "slots", "bezels", "screws", "nuts")


def lin(c):
    return tuple(x ** 2.2 for x in c) + (1.0,)


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.samples = SAMPLES
    sc.cycles.use_denoising = True
    try:
        prefs = bpy.context.preferences.addons["cycles"].preferences
        prefs.compute_device_type = "METAL"
        prefs.get_devices()
        for d in prefs.devices:
            d.use = True
        sc.cycles.device = "GPU"
    except Exception:
        sc.cycles.device = "CPU"
    sc.render.resolution_x, sc.render.resolution_y = RES
    sc.render.resolution_percentage = SCALE
    sc.render.film_transparent = False
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"
    sc.view_settings.exposure = -0.35
    return sc


def principled(name, color, rough=0.5, metal=0.0, coat=0.0, emit=0.0, alpha=1.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = lin(color)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Coat Weight"].default_value = coat
    if emit:
        b.inputs["Emission Color"].default_value = lin(color)
        b.inputs["Emission Strength"].default_value = emit
    return m


def oak_material(side):
    """oak.oak() as shader nodes, in mm of object space."""
    px, pz, rx, rz = oak.PITH[side]
    px += UNIT["inside"] if side == "right" else 0.0     # oak.py counts x from the cheek's inside face
    m = bpy.data.materials.new(f"oak_{side}")
    m.use_nodes = True
    nt = m.node_tree
    N, Ln = nt.nodes, nt.links
    bsdf = N["Principled BSDF"]
    x0 = -1600

    def node(kind, x, y, **kw):
        n = N.new(kind)
        n.location = (x, y)
        for k, v in kw.items():
            setattr(n, k, v)
        return n

    def math_(op, a, b=None, c=None, x=0, y=0, clamp=False):
        n = node("ShaderNodeMath", x, y, operation=op, use_clamp=clamp)
        for i, v in enumerate((a, b, c)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            else:
                Ln.new(v, n.inputs[i])
        return n.outputs[0]

    def noise(p, sx, sy, sz, detail, x, y, seed):
        sc = node("ShaderNodeVectorMath", x - 200, y, operation="MULTIPLY")
        Ln.new(p, sc.inputs[0])
        sc.inputs[1].default_value = (sx, sy, sz)
        off = node("ShaderNodeVectorMath", x - 100, y, operation="ADD")
        Ln.new(sc.outputs[0], off.inputs[0])
        off.inputs[1].default_value = (seed * 17.3, seed * 5.1, seed * 11.7)
        n = node("ShaderNodeTexNoise", x, y)
        n.inputs["Scale"].default_value = 1.0
        n.inputs["Detail"].default_value = detail
        n.inputs["Roughness"].default_value = 0.5
        Ln.new(off.outputs[0], n.inputs["Vector"])
        return n.outputs["Fac"]

    seed = 7 if side == "left" else 19
    tc = node("ShaderNodeTexCoord", x0, 0)
    pmm = node("ShaderNodeVectorMath", x0 + 150, 0, operation="SCALE")
    Ln.new(tc.outputs["Object"], pmm.inputs[0])
    pmm.inputs["Scale"].default_value = 1000.0
    P = pmm.outputs[0]
    sep = node("ShaderNodeSeparateXYZ", x0 + 300, 0)
    Ln.new(P, sep.inputs[0])
    X, Y, Z = sep.outputs
    dx = math_("SUBTRACT", X, math_("MULTIPLY_ADD", Y, rx, px, x=x0 + 450, y=200), x=x0 + 600, y=200)
    dz = math_("SUBTRACT", Z, math_("MULTIPLY_ADD", Y, rz, pz, x=x0 + 450, y=0), x=x0 + 600, y=0)
    comb = node("ShaderNodeCombineXYZ", x0 + 750, 100)
    Ln.new(dx, comb.inputs[0])
    Ln.new(dz, comb.inputs[2])
    ln = node("ShaderNodeVectorMath", x0 + 900, 100, operation="LENGTH")
    Ln.new(comb.outputs[0], ln.inputs[0])
    d = ln.outputs["Value"]
    n1 = noise(P, oak.WARP[1], oak.WARP[2], oak.WARP[1], 3, x0 + 900, -200, seed)
    d = math_("ADD", d, math_("MULTIPLY_ADD", n1, oak.WARP[0], -oak.WARP[0] / 2, x=x0 + 1050, y=-200), x=x0 + 1200, y=0)
    r = math_("DIVIDE", d, oak.RING, x=x0 + 1350, y=0)
    n2 = noise(P, oak.WIDTH[1], oak.WIDTH[2], oak.WIDTH[1], 2, x0 + 1200, -400, seed + 5)
    r = math_("ADD", r, math_("MULTIPLY_ADD", n2, oak.WIDTH[0], -oak.WIDTH[0] / 2, x=x0 + 1350, y=-400), x=x0 + 1500, y=0)
    t = math_("FRACT", r, x=x0 + 1650, y=0)
    e = math_("ABSOLUTE", math_("SUBTRACT", t, oak.EARLY_AT, x=x0 + 1800, y=0), x=x0 + 1950, y=0)
    e = math_("MULTIPLY_ADD", e, -1 / oak.EARLY_W, 1.0, x=x0 + 2100, y=0, clamp=True)
    early = math_("POWER", e, 0.8, x=x0 + 2250, y=0)
    n3 = noise(P, oak.PORE_F[0], oak.PORE_F[1], oak.PORE_F[0], 2, x0 + 1800, -400, seed + 11)
    pores = math_("MULTIPLY_ADD", n3, 7.0, -3.4, x=x0 + 1950, y=-400, clamp=True)
    pores = math_("MULTIPLY", pores, math_("MULTIPLY_ADD", early, 0.85, 0.15, x=x0 + 2100, y=-300), x=x0 + 2250, y=-400)
    n4 = noise(P, 0.01, 0.003, 0.01, 2, x0 + 1800, -700, seed + 23)
    tone = math_("MULTIPLY_ADD", n4, 0.5, 0.62, x=x0 + 1950, y=-700)

    def mix(fac, a, b, x, y):
        n = node("ShaderNodeMix", x, y, data_type="RGBA")
        Ln.new(fac, n.inputs[0])
        sa = [s for s in n.inputs if s.identifier == "A_Color"][0]
        sb = [s for s in n.inputs if s.identifier == "B_Color"][0]
        for s, v in ((sa, a), (sb, b)):
            if isinstance(v, tuple):
                s.default_value = v
            else:
                Ln.new(v, s)
        return [s for s in n.outputs if s.identifier == "Result_Color"][0]

    col = mix(early, lin(oak.LATE), lin(oak.EARLY), x0 + 2450, 0)
    porek = math_("MULTIPLY", pores, 0.8, x=x0 + 2400, y=-400)
    col = mix(porek, col, lin(oak.PORE), x0 + 2600, 0)
    tint = node("ShaderNodeVectorMath", x0 + 2750, 0, operation="SCALE")
    Ln.new(col, tint.inputs[0])
    Ln.new(tone, tint.inputs["Scale"])
    Ln.new(tint.outputs[0], bsdf.inputs["Base Color"])
    rough = math_("MULTIPLY_ADD", pores, 0.25, 0.42, x=x0 + 2600, y=-300)
    Ln.new(rough, bsdf.inputs["Roughness"])
    bsdf.inputs["Coat Weight"].default_value = 0.25       # oiled finish
    bsdf.inputs["Coat Roughness"].default_value = 0.35
    bump = node("ShaderNodeBump", x0 + 2750, -400)
    bump.inputs["Strength"].default_value = 0.25
    bump.inputs["Distance"].default_value = 0.0002
    Ln.new(math_("SUBTRACT", early, pores, x=x0 + 2600, y=-500), bump.inputs["Height"])
    Ln.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return m


def materials():
    mats = {
        "cheek_left": oak_material("left"), "cheek_right": oak_material("right"),
        "frame": principled("anodised", (0.80, 0.81, 0.83), 0.32, 1.0),
        "shield": principled("shield", (0.92, 0.92, 0.93), 0.18, 1.0),
        "cover": principled("cover", (0.50, 0.51, 0.53), 0.75, 1.0),
        "panels": principled("fr4", (0.03, 0.03, 0.035), 0.38, 0.0, 0.2),
        "rear_strips": principled("fr4_rear", (0.03, 0.03, 0.035), 0.38, 0.0, 0.2),
        "feet": principled("rubber", (0.05, 0.05, 0.05), 0.8),
        "screws": principled("steel", (0.78, 0.78, 0.80), 0.25, 1.0),
        "cheek_screws": principled("stainless", (0.80, 0.80, 0.82), 0.22, 1.0),
        "nuts": principled("nickel", (0.74, 0.74, 0.76), 0.2, 1.0),
        "rear_nuts": principled("nickel_r", (0.74, 0.74, 0.76), 0.2, 1.0),
        "rear_jacks": principled("jack", (0.13, 0.13, 0.14), 0.45),
        "rear_boards": principled("pcb", (0.05, 0.30, 0.16), 0.4),
        "pointers": principled("pointer", (0.95, 0.95, 0.95), 0.5),
        "slots": principled("slot", (0.0, 0.0, 0.0), 0.9),
        "bezels": principled("bezel", (0.10, 0.10, 0.10), 0.5),
    }
    knobs = {"black": (0.10, 0.10, 0.10), "red": (0.49, 0.11, 0.11), "blue": (0.13, 0.22, 0.43),
             "mustard": (0.71, 0.54, 0.16), "forest": (0.18, 0.32, 0.21)}
    for k, c in knobs.items():
        mats["knob_" + k] = principled("knob_" + k, c, 0.42)
    caps = {"white": (0.90, 0.89, 0.87), "green": (0.27, 0.71, 0.42), "yellow": (0.90, 0.74, 0.23),
            "red": (0.88, 0.28, 0.25)}
    for k, c in caps.items():
        mats["cap_" + k] = principled("cap_" + k, c, 0.3)
    mats["fader_grey"] = principled("fader_grey", (0.50, 0.51, 0.53), 0.45)
    mats["fader_white"] = principled("fader_white", (0.92, 0.92, 0.90), 0.45)
    mats["fader_line"] = principled("fader_line", (0.03, 0.03, 0.03), 0.5)
    leds = {"red": (0.95, 0.25, 0.20), "yellow": (0.95, 0.75, 0.20), "green": (0.25, 0.85, 0.40),
            "white": (0.95, 0.95, 0.92)}
    for k, c in leds.items():
        mats["led_" + k] = principled("led_" + k, c, 0.3, emit=0.5)
    return mats


def load(mats):
    objs = {}
    for f in sorted(os.listdir(os.path.join(HERE, "build"))):
        if not f.endswith(".stl"):
            continue
        name = f[:-4]
        bpy.ops.wm.stl_import(filepath=os.path.join(HERE, "build", f), global_scale=MM)
        o = bpy.context.selected_objects[0]
        o.name = name
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)   # object space = world, metres
        o.data.materials.append(mats.get(name, mats["frame"]))
        if name.startswith(("cheek_", "knob_", "fader_")) or name in ("feet",):
            bpy.ops.object.shade_smooth_by_angle(angle=math.radians(35))
        objs[name] = o
    return objs


def labels():
    """The legend print (labels.py) as a thin image plane on each top panel."""
    a, z0 = UNIT["slope"], UNIT["z0"]
    v = UNIT["thick"] + 0.01
    objs = {}
    for n, (x0, w, kind) in enumerate(UNIT["panels"]):
        pw = UNIT.get("print", {}).get(kind, w)         # the print keeps its drawn width, centred on the panel
        x0, w = x0 + (w - pw) / 2, pw
        pts = []
        for x, u in ((x0, UNIT["u0"]), (x0 + w, UNIT["u0"]), (x0 + w, UNIT["u0"] + UNIT["length"]), (x0, UNIT["u0"] + UNIT["length"])):
            pts.append(tuple(c * MM for c in (x, u * math.cos(a) - v * math.sin(a), u * math.sin(a) + v * math.cos(a) + z0)))
        me = bpy.data.meshes.new(f"label_{n}")
        me.from_pydata(pts, [], [(0, 1, 2, 3)])
        uv = me.uv_layers.new()
        for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
            uv.data[i].uv = c
        o = bpy.data.objects.new(f"label_{n}", me)
        bpy.context.scene.collection.objects.link(o)
        m = bpy.data.materials.get("label_" + kind)
        if m is None:
            m = principled("label_" + kind, (0, 0, 0), 0.42)
            t = m.node_tree.nodes.new("ShaderNodeTexImage")
            t.image = bpy.data.images.load(os.path.join(HERE, "web", f"label-{kind}.png"))
            t.interpolation = "Cubic"
            m.node_tree.links.new(t.outputs["Color"], m.node_tree.nodes["Principled BSDF"].inputs["Base Color"])
        me.materials.append(m)
        objs[f"label_{n}"] = o
    r = UNIT.get("rear")                                # the rear strips' print (rear_labels.py), read from behind
    for n, (x0, w, kind) in enumerate(UNIT["panels"] if r else ()):
        u = r["u"] + 0.03
        pts = [tuple(c * MM for c in (x, u * math.cos(a) - vv * math.sin(a), u * math.sin(a) + vv * math.cos(a) + z0))
               for x, vv in ((x0 + w, r["v0"]), (x0, r["v0"]), (x0, r["v1"]), (x0 + w, r["v1"]))]
        me = bpy.data.meshes.new(f"rear_print_{n}")
        me.from_pydata(pts, [], [(0, 1, 2, 3)])
        uv = me.uv_layers.new()
        for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
            uv.data[i].uv = c
        o = bpy.data.objects.new(f"rear_print_{n}", me)
        bpy.context.scene.collection.objects.link(o)
        m = bpy.data.materials.get("rear_print_" + kind)
        if m is None:
            m = principled("rear_print_" + kind, (0, 0, 0), 0.42)
            t = m.node_tree.nodes.new("ShaderNodeTexImage")
            t.image = bpy.data.images.load(os.path.join(HERE, "web", f"label-rear-{kind}.png"))
            t.interpolation = "Cubic"
            b = m.node_tree.nodes["Principled BSDF"]
            m.node_tree.links.new(t.outputs["Color"], b.inputs["Base Color"])
            m.node_tree.links.new(t.outputs["Alpha"], b.inputs["Alpha"])
        me.materials.append(m)
        o.visible_shadow = False
        objs[f"rear_print_{n}"] = o
    return objs


def stage(sc):
    w = bpy.data.worlds.new("w")
    sc.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.62, 0.62, 0.64, 1)
    w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.12
    bpy.ops.mesh.primitive_plane_add(size=6, location=(W / 2 * MM, 0.18, UNIT["floor"] * MM))
    floor = bpy.context.object
    floor.data.materials.append(principled("floor", (0.42, 0.41, 0.40), 0.8))
    for loc, energy, size in (((-0.5, -0.6, 0.9), 80, 0.9), ((1.0, -0.3, 0.7), 25, 0.8), ((0.25, 1.2, 0.7), 45, 0.7)):
        bpy.ops.object.light_add(type="AREA", location=loc)
        L = bpy.context.object
        L.data.energy = energy
        L.data.size = size
        L.rotation_euler = (Vector((W / 2 * MM, 0.18, 0.02)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()


def camera(sc, loc, target, lens=50):
    if sc.camera is None:
        bpy.ops.object.camera_add()
        sc.camera = bpy.context.object
    cam = sc.camera
    cam.location = Vector(loc) * MM
    cam.rotation_euler = (Vector(target) * MM - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = lens
    cam.data.dof.use_dof = False


def _at(kind, dx=0.0, du=0.0, dv=0.0):
    """A point near the first control of a kind (cheeks.py axes): dx across, du up the panel, dv off its face."""
    _, x, u, _ = next(c for c in UNIT["controls"] if c[0] == kind)
    a, u, v = UNIT["slope"], u + du, UNIT["thick"] + dv
    return (x + dx, u * math.cos(a) - v * math.sin(a), u * math.sin(a) + v * math.cos(a) + UNIT["z0"])


VIEW = {   # camera position and target, mm in cheeks.py axes; objects hidden
    "hero": ((-300, -560, 470), (W / 2 - 5, 160, 5), 45, ()),
    "top": ((W / 2, 40, 1050), (W / 2, 164, 25), 53, ()),
    "side": ((-560, 40, 95), (-10, 175, 25), 45, ()),
    "rear": ((W + 230, 900, 330), (W / 2 + 50, 300, 30), 40, ()),
    "legends": ((W - 22, 597, 168), (W - 98, 345, 42), 50, ()),         # the master's rear strip, close, in the rear view's direction
    "jacks": ((W + 160, 800, 230), (W / 2 + 70, 330, 40), 36, ("rear_strips", "rear_nuts", "rear_print_")),
    "knobs": (_at("big", -72, -112, 122), _at("big", 5, -14, 6), 75, ()),      # the first channel's filter section, close
    "fader": (_at("fader", -70, -75, 95), _at("fader", 0, 12, 6), 85, ()),   # its fader cap, close
    "frame": ((-300, 0, 175), (W - 130, 180, 22), 22, ("panels", "rear_print_", "rear_strips", "rear_nuts", "rear_jacks", "rear_boards", "cheek_left", "cheek_screws", "feet") + CONTROLS),
}


def main():
    sc = reset()
    mats = materials()
    objs = load(mats)
    objs.update(labels())
    stage(sc)
    os.makedirs(os.path.join(HERE, "renders"), exist_ok=True)
    for v in VIEWS:
        loc, tgt, lens, hidden = VIEW[v]
        for name, o in objs.items():
            o.hide_render = any(name == h or (h.endswith("_") and name.startswith(h)) for h in hidden)
        camera(sc, loc, tgt, lens)
        sc.render.filepath = os.path.join(HERE, "renders", f"{v}.png")
        bpy.ops.render.render(write_still=True)


main()
