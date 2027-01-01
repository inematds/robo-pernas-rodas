"""Render com o Blender (Cycles, CPU). Uso: blender -b --python cad/render.py -- cena.json [cena2.json ...]
cena: {"saida","res":[w,h],"az","el","zoom","orto","itens":[{"arquivo","matriz","cor","alfa"}],"alvo":[x,y,z]|null}"""
import json, math, sys
import bpy
import numpy as np
from mathutils import Matrix, Vector


def faz(cena):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = cena.get("amostras", 40)
    sc.cycles.use_denoising = bool(getattr(bpy.app.build_options, "openimagedenoise", False))
    sc.render.threads_mode, sc.render.threads = "FIXED", cena.get("threads", 6)
    sc.render.resolution_x, sc.render.resolution_y = cena["res"]
    sc.view_settings.view_transform = "Standard"
    S, pts, mats, cache = 0.001, [], {}, {}
    for it in cena["itens"]:
        if it["arquivo"] in cache:
            ob = bpy.data.objects.new("o", cache[it["arquivo"]].data.copy())
            bpy.context.collection.objects.link(ob)
        else:
            antes = set(bpy.data.objects)
            bpy.ops.import_mesh.stl(filepath=it["arquivo"])
            ob = [o for o in bpy.data.objects if o not in antes][0]
            cache[it["arquivo"]] = ob
        ob.matrix_world = Matrix.Scale(S, 4) @ Matrix(it["matriz"])
        k = (tuple(it["cor"]), it.get("alfa", 1))
        if k not in mats:
            m = bpy.data.materials.new("m")
            m.use_nodes = True
            b = m.node_tree.nodes["Principled BSDF"]
            b.inputs["Base Color"].default_value = (*k[0], 1)
            b.inputs["Roughness"].default_value = 0.5
            b.inputs["Alpha"].default_value = k[1]
            mats[k] = m
        ob.data.materials.clear()
        ob.data.materials.append(mats[k])
        co = np.empty(len(ob.data.vertices) * 3, "f")
        ob.data.vertices.foreach_get("co", co)
        W = np.array(ob.matrix_world)
        pts.append(co.reshape(-1, 3) @ W[:3, :3].T + W[:3, 3])
    P = np.concatenate(pts)
    lo, hi = P.min(0), P.max(0)
    c = (lo + hi) / 2
    R = float((hi - lo).max())
    f = cena.get("fundo", [0.9, 0.91, 0.93])
    bpy.ops.mesh.primitive_plane_add(size=30, location=(c[0], c[1], cena.get("chao", lo[2] * 1000) * S - 0.0002))
    m = bpy.data.materials.new("chao")
    m.use_nodes = True
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*f, 1)
    m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.95
    bpy.context.object.data.materials.append(m)
    w = bpy.data.worlds.new("w")
    sc.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (*f, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = 0.6
    az, el = math.radians(cena.get("az", 35)), math.radians(cena.get("el", 20))
    d = np.array([math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el)])      # 0° = de frente (+x)
    C = Vector(c)
    for a, h, e, t in ((az + .7, 1.2, 46, 1.6), (az - 1, .5, 16, 2), (az + math.pi, .9, 16, 2)):
        L = bpy.data.lights.new("l", "AREA")
        L.energy, L.size = e * R * R, R * t
        o = bpy.data.objects.new("l", L)
        o.location = C + Vector((math.cos(a), math.sin(a), h)) * R * 2.2
        o.rotation_euler = (C - o.location).to_track_quat("-Z", "Y").to_euler()
        bpy.context.collection.objects.link(o)
    cd = bpy.data.cameras.new("c")
    cam = bpy.data.objects.new("c", cd)
    bpy.context.collection.objects.link(cam)
    sc.camera = cam
    cam.rotation_euler = (-Vector(d)).to_track_quat("-Z", "Y").to_euler()
    rm = np.array(cam.rotation_euler.to_matrix())
    X = (P - c) @ rm
    wpx, hpx = cena["res"]
    asp = wpx / hpx
    mx, my = (X[:, 0].max() + X[:, 0].min()) / 2, (X[:, 1].max() + X[:, 1].min()) / 2
    lx, ly = np.ptp(X[:, 0]), np.ptp(X[:, 1])
    z = cena.get("zoom", 1)
    if cena.get("orto"):
        cd.type = "ORTHO"
        cd.ortho_scale = 1.08 * (max(lx, ly * asp) if asp >= 1 else max(ly, lx / asp)) / z
        dist = R * 4
    else:
        cd.lens = 85
        t = 18 / 85
        tx, ty = (t, t / asp) if asp >= 1 else (t * asp, t)
        dist = float(np.maximum(np.abs(X[:, 0] - mx) / tx, np.abs(X[:, 1] - my) / ty).__add__(0).__mul__(1.07 / z).__add__(X[:, 2]).max())
    cam.location = Vector(c + rm @ np.array([mx, my, dist]))
    cd.clip_start, cd.clip_end = 0.01, 50
    sc.render.filepath = cena["saida"]
    sc.render.image_settings.file_format = "JPEG" if cena["saida"].endswith("jpg") else "PNG"
    sc.render.image_settings.quality = 90
    bpy.ops.render.render(write_still=True)
    print("RENDER_OK", cena["saida"])


for a in sys.argv[sys.argv.index("--") + 1:]:
    faz(json.load(open(a)))
