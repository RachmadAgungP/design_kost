"""
VERSI 2 (Budget ~Rp 300 Juta - Konsep Kos Tumbuh):
Kos-Kosan Minimalis Modern 20m x 7m (1 Lantai Siap Tumbuh) + Toko Warung Sembako, Print & ATK
- 1 Toko depan (4.5m x 5.2m): rak sembako, etalase ATK, meja kasir + PC & printer
- 5 Kamar Kos (3.0m x 4.0m) + 5 Kamar Mandi Dalam (1.25m x 1.50m)
- Jalur masuk & parkir motor samping lega (X=0..15.5m) + kanopi ringan
- Tangga servis/siap-tumbuh ramping & hemat tempat di ujung belakang menuju dek toren air
- Atap spandek pasir miring tersembunyi di balik fasad parapet minimalis modern
- Renders 4 HD stills into renders_v2/ + saves kos_kosan_20x7_v2.blend
"""
import math
import os
import sys

SKILL_KIT = os.path.join(os.path.expanduser("~"), ".gemini", "config", "skills", "blueprint", "kit")
if os.path.isdir(SKILL_KIT) and SKILL_KIT not in sys.path:
    sys.path.insert(0, SKILL_KIT)

import bpy

# Reuse helper functions from build.py
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import bkit as K
import build as B


def build_v2_scene(M, colls):
    c1 = colls["l1_structure"]
    c1i = colls["l1_interior"]
    cs = colls["stairs"]
    cr = colls["roof"]

    # 1. Ground, street, apron, L1 slabs, right boundary wall, side motorbike parking
    B.build_site(M, colls)

    # 2. Front Warung Sembako, Print & ATK (X=0..4.5, Y=0..5.2)
    B.build_warung(M, colls)

    # 3. Service niche between shop & Room 1
    K.box("l1_service_box", 4.50, 5.00, 0.0, 4.00, 0.15, 3.05, M["wall_warm"], coll=c1)

    # 4. 5 Kos Rooms (3.0m x 4.0m + en-suite bathroom) along X = 5.0 .. 20.0
    for i in range(5):
        B.build_room(f"L1_R{i+1}", 5.0 + i * 3.0, 0.15, M, c1, c1i)
    K.box("l1_wall_rear_end", 19.85, 20.0, 0.0, 5.60, 0.15, 3.15, M["wall_white"], coll=c1)

    # Corridor columns along Y = 5.38..5.58
    for cx in (4.90, 8.00, 11.00, 14.00, 17.00, 19.80):
        K.box(f"l1_col_{cx:.1f}", cx, cx + 0.20, 5.38, 5.58, 0.15, 3.10, M["concrete_dark"], bevel=0.005, coll=c1)

    # Corridor warm ceiling downlights
    for lx in (6.5, 9.5, 12.5, 15.5, 18.5):
        K.cyl(f"corr_led_{lx:.1f}", lx, 4.75, 0.06, 3.03, 3.05, M["led_warm"], bevel=0.001)

    # 5. Ultra-compact space-saving steel staircase at the very rear right corner (X=15.8..19.0, Y=6.00..6.82)
    # Serves as maintenance stair to rear water tank deck now, and ready to connect to future Lantai 2!
    n_steps = 15
    z_start, z_end = 0.15, 3.20
    x_start = 15.85
    tread_run = 0.20
    tread_depth = 0.24
    rise = (z_end - z_start) / n_steps
    y0, y1 = 6.02, 6.82  # ultra-slim 0.80m width to maximize space!
    x_end = x_start + n_steps * tread_run  # 18.85

    for sy in (y0 + 0.06, y1 - 0.06):
        K.beam(
            f"v2_stair_str_{sy:.2f}",
            (x_start, sy, z_start + 0.02),
            (x_end, sy, z_end - 0.05),
            w=0.05, h=0.14, mat=M["metal_black"], bevel=0.003
        )
    for i in range(n_steps):
        tx0 = x_start + i * tread_run
        tz = z_start + (i + 1) * rise
        K.box(f"v2_tread_{i:02d}", tx0, tx0 + tread_depth, y0, y1, tz - 0.04, tz, M["wood_wpc"], bevel=0.003, coll=cs)
    K.beam(
        "v2_stair_rail",
        (x_start, y0 + 0.025, z_start + 0.92),
        (x_end, y0 + 0.025, z_end + 0.92),
        w=0.035, h=0.035, mat=M["metal_black"], bevel=0.002
    )
    for i in (0, 5, 10, 14):
        px = x_start + i * tread_run + 0.10
        pz = z_start + (i + 1) * rise
        K.box(f"v2_bal_{i}", px - 0.014, px + 0.014, y0 + 0.01, y0 + 0.04, pz, pz + 0.92, M["metal_black"], bevel=0.001, coll=cs)

    # Compact rear service landing & concrete deck for water tank (X=18.85..20.0, Y=5.58..6.85)
    K.box("v2_landing_slab", x_end, 19.98, 5.58, 6.85, 3.05, 3.20, M["tile_corridor"], bevel=0.004, coll=cs)
    K.box("v2_landing_col", 19.86, 19.98, 6.73, 6.85, 0.11, 3.05, M["metal_black"], bevel=0.003, coll=cs)
    K.box("v2_landing_rail_b", 19.94, 19.98, 5.58, 6.85, 4.10, 4.14, M["metal_black"], bevel=0.002, coll=cs)
    K.box("v2_landing_rail_r", x_end, 19.98, 6.81, 6.85, 4.10, 4.14, M["metal_black"], bevel=0.002, coll=cs)
    for px in (x_end + 0.02, 19.94):
        K.box(f"v2_lpost_{px:.2f}", px, px + 0.04, 6.81, 6.85, 3.20, 4.14, M["metal_black"], bevel=0.002, coll=cs)

    # 6. MINIMALIST MODERN 1-STORY ROOF & FACADE PARAPET (Budget-friendly Spandek roof hidden behind sleek parapet!)
    K.STAGE[0] = "roof"
    # Ceiling slab / soffit over L1 rooms & shop (Z=3.05..3.18)
    K.box("v2_ceiling_slab", -0.10, 20.10, -0.05, 5.65, 3.05, 3.18, M["wall_white"], bevel=0.005, coll=cr)

    # Sleek modern front parapet crown above shop (makes 1-story building look tall, bold, and minimalist modern!)
    K.box("v2_facade_crown_main", -0.25, 0.20, -0.05, 7.02, 3.08, 4.35, M["wall_white"], bevel=0.008, coll=cr)
    K.box("v2_facade_crown_frame_t", -0.35, 0.25, -0.08, 7.05, 4.25, 4.42, M["concrete_dark"], bevel=0.006, coll=cr)
    K.box("v2_facade_crown_frame_l", -0.35, 0.25, -0.08, 0.16, 3.08, 4.42, M["concrete_dark"], bevel=0.006, coll=cr)
    K.box("v2_facade_crown_frame_r", -0.35, 0.25, 6.82, 7.05, 3.08, 4.42, M["concrete_dark"], bevel=0.006, coll=cr)
    # Warm vertical WPC wood slats accent on the right half of the front crown (above the kos gate)
    for ly in [5.18 + i * 0.14 for i in range(12)]:
        K.box(f"v2_crown_slat_{ly:.2f}", -0.30, -0.22, ly, ly + 0.055, 3.12, 4.24, M["wood_wpc"], bevel=0.002, coll=cr)
    # Subtle horizontal wood accent band above the signboard on the left side
    K.box("v2_crown_accent_bar", -0.28, -0.22, 0.25, 4.95, 3.72, 3.92, M["wood_wpc"], bevel=0.003, coll=cr)

    # Side & rear parapet walls hiding the budget spandek roof
    K.box("v2_parapet_left", -0.25, 20.12, -0.05, 0.15, 3.18, 4.15, M["wall_white"], bevel=0.006, coll=cr)
    K.box("v2_parapet_right", 0.20, 20.12, 5.48, 5.66, 3.18, 3.95, M["wall_white"], bevel=0.006, coll=cr)
    K.box("v2_parapet_rear", 19.92, 20.12, -0.05, 5.66, 3.18, 3.95, M["wall_white"], bevel=0.006, coll=cr)
    # Charcoal coping trim along parapets
    K.box("v2_coping_l", -0.27, 20.14, -0.07, 0.17, 4.15, 4.21, M["concrete_dark"], bevel=0.003, coll=cr)
    K.box("v2_coping_r", 0.18, 20.14, 5.46, 5.68, 3.95, 4.01, M["concrete_dark"], bevel=0.003, coll=cr)
    K.box("v2_coping_b", 19.90, 20.14, -0.07, 5.68, 3.95, 4.01, M["concrete_dark"], bevel=0.003, coll=cr)

    # Sloped Spandek Pasir metal roof tucked neatly behind parapets (slopes gently from Y=0.15 to Y=5.48)
    roof_mat = M["concrete_dark"]
    K.prism(
        "v2_spandek_roof",
        [(0.18, 0.16), (18.20, 0.16), (18.20, 5.46), (0.18, 5.46)],
        lambda x, y: 3.95 - (y - 0.16) * (0.55 / 5.30),
        0.04,
        roof_mat,
    )
    # Move spandek roof prism into roof collection
    sp = bpy.data.objects.get("v2_spandek_roof")
    if sp:
        for col in list(sp.users_collection):
            col.objects.unlink(sp)
        cr.objects.link(sp)

    # Small flat concrete service deck at rear roof (X=18.2..19.95) for 1 water tank (toren 1000L)
    K.box("v2_toren_deck", 18.20, 19.95, 0.15, 5.50, 3.18, 3.30, M["concrete_mid"], bevel=0.004, coll=cr)
    tk = K.cyl("v2_toren_air", 19.05, 1.50, 0.55, 3.30, 4.55, M["tank_blue"], bevel=0.04)
    for col in list(tk.users_collection):
        col.objects.unlink(tk)
    cr.objects.link(tk)


def render_v2_shots(scene, colls, shots, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    cams = {
        "v2_hero_front": K.camera("cam_v2_hero", loc=(-9.8, 12.2, 3.4), target=(6.2, 3.2, 2.0), lens=32),
        "v2_side_parking": K.camera("cam_v2_side", loc=(11.5, 17.8, 5.2), target=(9.8, 3.3, 1.8), lens=28),
        "v2_cutaway_plan": K.camera("cam_v2_cutaway", loc=(10.0, 20.5, 18.5), target=(10.0, 3.3, 1.4), lens=38),
        "v2_warung_detail": K.camera("cam_v2_warung", loc=(-6.5, 5.8, 2.1), target=(1.2, 3.0, 1.9), lens=34),
    }

    for shot in shots:
        if shot not in cams:
            continue
        colls["roof"].hide_render = (shot == "v2_cutaway_plan")
        colls["roof"].hide_viewport = (shot == "v2_cutaway_plan")
        scene.camera = cams[shot]
        out_path = os.path.join(out_dir, f"{shot}.png")
        scene.render.filepath = out_path
        print(f"[render] {shot} -> {out_path}")
        bpy.ops.render.render(write_still=True)

    colls["roof"].hide_render = False
    colls["roof"].hide_viewport = False
    scene.camera = cams["v2_hero_front"]


def main():
    opts, shots = K.args(default_shots=("v2_hero_front", "v2_side_parking", "v2_cutaway_plan", "v2_warung_detail"))
    scene = B.setup_scene(opts, default_samples=52, default_res="1280x720")
    B.setup_world(scene)
    M = B.make_materials()

    colls = {
        "site": B.make_collection("01_Site_Parkir"),
        "l1_structure": B.make_collection("02_Lantai1_Struktur"),
        "l1_interior": B.make_collection("03_Lantai1_Interior"),
        "stairs": B.make_collection("04_Tangga_Servis_SiapTumbuh"),
        "roof": B.make_collection("05_Atap_Spandek_Parapet"),
    }

    build_v2_scene(M, colls)

    proj_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    out_dir = opts.get("out", os.path.join(proj_dir, "renders_v2"))
    blend_path = os.path.join(proj_dir, "kos_kosan_20x7_v2.blend")

    if not opts.get("no_render"):
        render_v2_shots(scene, colls, shots, out_dir)

    bpy.ops.wm.save_as_mainfile(filepath=blend_path)
    print(f"[saved] {blend_path}")


if __name__ == "__main__":
    main()
