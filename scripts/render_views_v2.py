"""
Render complete architectural documentation set from kos_kosan_20x7_v2.blend:
  01_denah_atas.png          - Orthographic floor plan (roof hidden)
  02_tampak_depan.png        - Orthographic front elevation
  03_tampak_belakang.png     - Orthographic rear elevation
  04_tampak_samping_kanan.png- Orthographic right elevation (corridor & parking side)
  05_tampak_samping_kiri.png - Orthographic left elevation (rear wall / vent side)
  06_tampak_atas.png         - Orthographic top roof view
  07_interior_kamar.png      - Interior of 3x4m Kos Room
  08_interior_km_dalam.png   - Interior of 1.25x1.50m En-Suite Bathroom
  09_interior_warung.png     - Interior of Front Warung Sembako, Print & ATK
"""
import math
import os
import sys

import bpy
from mathutils import Vector


def make_cam(name, loc, target, ortho=False, ortho_scale=24.0, lens=22.0):
    cd = bpy.data.cameras.new(name)
    cd.type = "ORTHO" if ortho else "PERSP"
    if ortho:
        cd.ortho_scale = ortho_scale
    else:
        cd.lens = lens
    cd.clip_start = 0.05
    cd.clip_end = 500.0
    co = bpy.data.objects.new(name, cd)
    bpy.context.scene.collection.objects.link(co)
    co.location = loc
    direction = Vector(target) - Vector(loc)
    # Handle straight-down top views cleanly (keep +Y up, +X right)
    if abs(direction.normalized().z) > 0.999:
        co.rotation_euler = (0.0, 0.0, 0.0)
    else:
        co.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    return co


def add_fill_light(name, loc, energy, color=(1.0, 0.95, 0.88), size=1.0):
    ld = bpy.data.lights.new(name, "AREA")
    ld.energy = energy
    ld.color = color
    ld.size = size
    o = bpy.data.objects.new(name, ld)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    return o


def main():
    proj_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    blend_path = os.path.join(proj_dir, "kos_kosan_20x7_v2.blend")
    out_dir = os.path.join(proj_dir, "renders_v2", "lengkap")
    os.makedirs(out_dir, exist_ok=True)

    bpy.ops.wm.open_mainfile(filepath=blend_path)
    scene = bpy.context.scene

    # Clean, fast HD settings for 9 architectural sheets
    scene.render.resolution_x = 1200
    scene.render.resolution_y = 720
    scene.cycles.samples = 36
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.025
    scene.cycles.use_denoising = True
    scene.cycles.denoiser = "OPENIMAGEDENOISE"

    roof_coll = bpy.data.collections.get("05_Atap_Spandek_Parapet")

    # Add warm interior ceiling lights inside Room 1 (X=5..8, Y=0..4) and its bathroom so interior shots are bright & crisp
    add_fill_light("int_room1_main", (6.7, 2.3, 2.92), energy=140.0, color=(1.0, 0.94, 0.84), size=1.2)
    add_fill_light("int_room1_bath", (5.75, 0.90, 2.90), energy=85.0, color=(0.96, 0.98, 1.0), size=0.6)

    # Slightly open Room 1 bathroom door so bathroom can also be glimpsed & hide nothing
    bath_door = bpy.data.objects.get("L1_R1_bath_door")

    views = [
        # (filename, camera, hide_roof, exposure, hide_objs)
        ("01_denah_atas.png",
         make_cam("cam_denah", (10.0, 3.5, 22.0), (10.0, 3.5, 0.0), ortho=True, ortho_scale=23.5),
         True, -1.10, []),
        ("02_tampak_depan.png",
         make_cam("cam_depan", (-14.0, 3.5, 2.3), (0.0, 3.5, 2.3), ortho=True, ortho_scale=10.5),
         False, -1.05, []),
        ("03_tampak_belakang.png",
         make_cam("cam_belakang", (34.0, 3.5, 2.3), (20.0, 3.5, 2.3), ortho=True, ortho_scale=10.5),
         False, -1.05, []),
        ("04_tampak_samping_kanan.png",
         make_cam("cam_kanan", (10.0, 22.0, 2.4), (10.0, 3.5, 2.4), ortho=True, ortho_scale=23.0),
         False, -1.05, []),
        ("05_tampak_samping_kiri.png",
         make_cam("cam_kiri", (10.0, -15.0, 2.4), (10.0, 3.5, 2.4), ortho=True, ortho_scale=23.0),
         False, -1.05, []),
        ("06_tampak_atas.png",
         make_cam("cam_atas", (10.0, 3.5, 22.0), (10.0, 3.5, 0.0), ortho=True, ortho_scale=23.5),
         False, -1.10, []),
        # Interior of Room 1 (3.0m x 4.0m: X=5.0..8.0, Y=0.0..4.0, Z=0.15..3.05)
        ("07_interior_kamar.png",
         make_cam("cam_int_kamar", (5.55, 3.55, 1.55), (7.25, 1.25, 0.85), ortho=False, lens=18.0),
         False, -0.35, []),
        # Interior of Room 1 En-Suite Bathroom (X=5.12..6.38, Y=0.15..1.65)
        ("08_interior_km_dalam.png",
         make_cam("cam_int_km", (6.10, 1.85, 1.55), (5.55, 0.45, 0.72), ortho=False, lens=18.0),
         False, -0.30, ["L1_R1_bath_door"]),
        # Interior of Front Warung Sembako, Print & ATK (X=0..4.5, Y=0..5.2)
        ("09_interior_warung.png",
         make_cam("cam_int_warung", (0.55, 4.45, 1.65), (2.75, 1.60, 1.05), ortho=False, lens=20.0),
         False, -0.55, []),
    ]

    for fname, cam, hide_roof, exp, hide_names in views:
        if roof_coll:
            roof_coll.hide_render = hide_roof
        hidden = []
        for hn in hide_names:
            obj = bpy.data.objects.get(hn)
            if obj:
                obj.hide_render = True
                hidden.append(obj)

        scene.view_settings.exposure = exp
        scene.camera = cam
        out_path = os.path.join(out_dir, fname)
        scene.render.filepath = out_path
        print(f"[render] {fname}")
        bpy.ops.render.render(write_still=True)

        for obj in hidden:
            obj.hide_render = False

    print("[done] All 9 architectural views rendered.")


if __name__ == "__main__":
    main()
