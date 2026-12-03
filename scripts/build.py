"""
Kos-Kosan Minimalis Modern 20m x 7m (2 Lantai) + Toko Warung Sembako, Print & ATK
Built following the Nyxera0x/blueprint methodology:
- Numbers first (metres, Z up)
- Every architectural element as a separate bevelled object
- Khronos PBR Neutral tone mapping, thin Fresnel glass, Nishita physical sky
- Renders architectural stills + saves .blend file

Usage:
  blender -b --factory-startup -P scripts/build.py -- hero_front side_corridor cutaway_plan warung_detail --res 1280x720 --samples 64
"""
import math
import os
import sys

SKILL_KIT = os.path.join(os.path.expanduser("~"), ".gemini", "config", "skills", "blueprint", "kit")
if os.path.isdir(SKILL_KIT) and SKILL_KIT not in sys.path:
    sys.path.insert(0, SKILL_KIT)

import bmesh
import bpy
from mathutils import Vector

import bkit as K


# =============================================================================
# 1. SCENE & RENDER SETUP (CPU/GPU auto-detect + Khronos PBR Neutral)
# =============================================================================
def setup_scene(opts, default_samples=48, default_res="1280x720"):
    K.OPTS = opts
    K.FILM = False
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    for m in list(bpy.data.materials):
        bpy.data.materials.remove(m, do_unlink=True)

    scene = bpy.context.scene
    scene.render.engine = "CYCLES"

    # Auto-detect GPU; fallback cleanly to CPU + OpenImageDenoise
    cp = bpy.context.preferences.addons["cycles"].preferences
    use_gpu = False
    for dev_type in ("OPTIX", "CUDA", "HIP", "ONEAPI"):
        try:
            devs = cp.get_devices_for_type(dev_type)
            if devs:
                cp.compute_device_type = dev_type
                for d in devs:
                    d.use = True
                use_gpu = True
                break
        except Exception:
            pass

    if use_gpu:
        scene.cycles.device = "GPU"
        scene.cycles.denoiser = "OPTIX" if cp.compute_device_type == "OPTIX" else "OPENIMAGEDENOISE"
    else:
        scene.cycles.device = "CPU"
        scene.cycles.denoiser = "OPENIMAGEDENOISE"

    scene.cycles.samples = int(opts.get("samples", default_samples))
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.02
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 8
    scene.cycles.diffuse_bounces = 4
    scene.cycles.glossy_bounces = 4
    scene.cycles.transmission_bounces = 6
    scene.cycles.transparent_max_bounces = 16
    scene.cycles.caustics_reflective = False
    scene.cycles.caustics_refractive = False

    rx, ry = map(int, str(opts.get("res", default_res)).split("x"))
    scene.render.resolution_x = rx
    scene.render.resolution_y = ry
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"

    scene.view_settings.view_transform = "Khronos PBR Neutral"
    try:
        scene.view_settings.look = "None"
    except TypeError:
        pass
    scene.view_settings.exposure = float(opts.get("exposure", -1.05))

    K.ROOT = scene.collection
    return scene


def setup_world(scene):
    """Bright tropical late-afternoon architectural daylight (Nishita physical sky)."""
    world = bpy.data.worlds.new("KosWorld")
    scene.world = world
    world.use_nodes = True
    N, L = world.node_tree.nodes, world.node_tree.links
    N.clear()

    out = N.new("ShaderNodeOutputWorld")
    bg = N.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 0.42

    sky = N.new("ShaderNodeTexSky")
    for st in ("MULTIPLE_SCATTERING", "NISHITA", "SINGLE_SCATTERING"):
        try:
            sky.sky_type = st
            break
        except TypeError:
            pass
    sky.sun_disc = True
    sky.sun_elevation = math.radians(32.0)
    sky.sun_rotation = math.radians(130.0)  # warm sun from front-right casting crisp shadows
    if hasattr(sky, "air_density"):
        sky.air_density = 1.15
    if hasattr(sky, "aerosol_density"):
        sky.aerosol_density = 1.1
    elif hasattr(sky, "dust_density"):
        sky.dust_density = 1.1
    if hasattr(sky, "ozone_density"):
        sky.ozone_density = 1.0

    L.new(sky.outputs["Color"], bg.inputs["Color"])
    L.new(bg.outputs["Background"], out.inputs["Surface"])


# =============================================================================
# 2. PROCEDURAL ARCHITECTURAL MATERIALS
# =============================================================================
def make_plaster(name, color, rough=0.82, bump_str=0.06, scale=18.0):
    m, N, L, b = K.new_mat(name)
    tc = N.new("ShaderNodeTexCoord")
    n1 = K.noise_tex(N, L, tc.outputs["Object"], scale, detail=6.0, rough=0.65)
    n2 = K.noise_tex(N, L, tc.outputs["Object"], scale * 0.18, detail=3.0, rough=0.5)
    dark = tuple(max(0.0, c * 0.92) for c in color)
    col = K.mix_rgb(N, L, n2, dark, color)
    L.new(col, b.inputs["Base Color"])
    K.inp(b, "Roughness", rough)
    K.bump_into(N, L, b, n1, bump_str, 0.004)
    return m


def make_wood(name, col_a=(0.36, 0.21, 0.10), col_b=(0.24, 0.13, 0.06), rough=0.45):
    m, N, L, b = K.new_mat(name)
    tc = N.new("ShaderNodeTexCoord")
    mp = N.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.5, 10.0, 1.5)
    L.new(tc.outputs["Object"], mp.inputs["Vector"])
    n = K.noise_tex(N, L, mp.outputs["Vector"], 4.5, detail=8.0, rough=0.65)
    col = K.mix_rgb(N, L, n, col_b, col_a)
    L.new(col, b.inputs["Base Color"])
    K.inp(b, "Roughness", rough)
    K.bump_into(N, L, b, n, 0.08, 0.002)
    return m


def make_tiles(name, color=(0.76, 0.74, 0.70), mortar=(0.45, 0.44, 0.42), tile_size=0.60, rough=0.32):
    m, N, L, b = K.new_mat(name)
    tc = N.new("ShaderNodeTexCoord")
    br = N.new("ShaderNodeTexBrick")
    br.offset = 0.0
    br.inputs["Scale"].default_value = 1.0
    br.inputs["Brick Width"].default_value = tile_size
    br.inputs["Row Height"].default_value = tile_size
    br.inputs["Mortar Size"].default_value = 0.004
    br.inputs["Color1"].default_value = (*color, 1)
    br.inputs["Color2"].default_value = (color[0] * 0.96, color[1] * 0.96, color[2] * 0.96, 1)
    br.inputs["Mortar"].default_value = (*mortar, 1)
    L.new(tc.outputs["Object"], br.inputs["Vector"])
    L.new(br.outputs["Color"], b.inputs["Base Color"])
    K.inp(b, "Roughness", rough)
    K.bump_into(N, L, b, br.outputs["Fac"], 0.12, 0.002)
    return m


def make_materials():
    M = {}
    # Warm Tropical Minimalist Modern palette (warm cream plaster, deep charcoal, rich teak, stone)
    M["wall_white"] = make_plaster("WallCreamWhite", (0.89, 0.85, 0.79), rough=0.84, bump_str=0.05)
    M["wall_warm"] = make_plaster("WallWarmGreige", (0.56, 0.52, 0.47), rough=0.82, bump_str=0.07)
    M["concrete_dark"] = make_plaster("ConcreteCharcoal", (0.09, 0.095, 0.105), rough=0.70, bump_str=0.12, scale=10.0)
    M["concrete_mid"] = make_plaster("ConcreteMid", (0.34, 0.33, 0.32), rough=0.80, bump_str=0.14, scale=12.0)
    M["stone_accent"] = make_tiles("StoneAndesite", (0.20, 0.20, 0.21), (0.10, 0.10, 0.11), 0.30, rough=0.78)
    M["wood_wpc"] = make_wood("WoodTeakWPC", (0.45, 0.22, 0.08), (0.26, 0.12, 0.04), rough=0.38)
    M["wood_door"] = make_wood("WoodWalnutDoor", (0.28, 0.14, 0.06), (0.16, 0.08, 0.03), rough=0.36)
    M["wood_light"] = make_wood("WoodOakLight", (0.62, 0.44, 0.26), (0.46, 0.31, 0.17), rough=0.45)
    M["metal_black"] = K.principled("MetalBlack", (0.04, 0.042, 0.048), rough=0.28, metal=0.88)
    M["metal_silver"] = K.principled("MetalSilver", (0.72, 0.74, 0.76), rough=0.25, metal=0.92)
    M["glass"] = K.glass("GlassClear", tint=(0.90, 0.94, 0.95))
    M["glass_frost"] = K.principled("GlassFrost", (0.85, 0.89, 0.90), rough=0.35, metal=0.0)
    M["tile_corridor"] = make_tiles("TileCorridor", (0.68, 0.64, 0.59), (0.42, 0.40, 0.37), 0.60, rough=0.34)
    M["tile_room"] = make_tiles("TileRoom", (0.83, 0.80, 0.75), (0.58, 0.55, 0.51), 0.50, rough=0.28)
    M["tile_bath"] = make_tiles("TileBath", (0.56, 0.60, 0.62), (0.36, 0.38, 0.40), 0.30, rough=0.25)
    M["tile_shop"] = make_tiles("TileShop", (0.85, 0.83, 0.79), (0.56, 0.54, 0.51), 0.60, rough=0.22)
    M["paving"] = make_tiles("PavingBlock", (0.28, 0.28, 0.29), (0.16, 0.16, 0.17), 0.25, rough=0.86)
    M["park_line"] = K.principled("ParkLine", (0.88, 0.87, 0.84), rough=0.75)
    M["asphalt"] = make_plaster("Asphalt", (0.11, 0.115, 0.12), rough=0.90, bump_str=0.22, scale=35.0)
    M["grass"] = make_plaster("Grass", (0.14, 0.24, 0.10), rough=0.95, bump_str=0.25, scale=25.0)
    M["foliage"] = make_plaster("Foliage", (0.10, 0.24, 0.08), rough=0.75, bump_str=0.18, scale=14.0)
    M["soil"] = make_plaster("Soil", (0.14, 0.10, 0.07), rough=0.95, bump_str=0.20, scale=20.0)
    M["ceramic"] = K.principled("CeramicWhite", (0.93, 0.93, 0.94), rough=0.15, metal=0.0)
    M["bed_sheet"] = K.principled("BedSheet", (0.90, 0.89, 0.87), rough=0.85)
    M["bed_blanket"] = K.principled("BedBlanket", (0.24, 0.33, 0.40), rough=0.88)
    M["sign_bg"] = K.principled("SignBG", (0.06, 0.065, 0.075), rough=0.30, metal=0.4)
    M["sign_text"] = K.emissive("SignText", (1.0, 0.84, 0.52), 4.2)
    M["led_warm"] = K.emissive("LEDWarm", (1.0, 0.80, 0.50), 9.0)
    M["led_shop"] = K.emissive("LEDShop", (0.99, 0.96, 0.90), 6.0)
    M["tank_blue"] = K.principled("TankBlue", (0.08, 0.20, 0.38), rough=0.35)
    M["printer_body"] = K.principled("PrinterBody", (0.13, 0.14, 0.16), rough=0.40)
    M["paper_white"] = K.principled("PaperWhite", (0.94, 0.93, 0.91), rough=0.78)
    M["pack_red"] = K.principled("PackRed", (0.72, 0.14, 0.12), rough=0.45)
    M["pack_yellow"] = K.principled("PackYellow", (0.86, 0.66, 0.12), rough=0.45)
    M["pack_blue"] = K.principled("PackBlue", (0.14, 0.34, 0.68), rough=0.45)
    M["pack_green"] = K.principled("PackGreen", (0.15, 0.48, 0.22), rough=0.45)
    M["pack_orange"] = K.principled("PackOrange", (0.85, 0.38, 0.10), rough=0.45)
    return M


def make_collection(name, parent=None):
    c = bpy.data.collections.new(name)
    (parent or bpy.context.scene.collection).children.link(c)
    return c


def add_3d_text(name, text_str, loc, rot_deg, size, depth, mat, coll):
    font_curve = bpy.data.curves.new(name=name + "_curve", type="FONT")
    font_curve.body = text_str
    font_curve.size = size
    font_curve.extrude = depth
    font_curve.align_x = "CENTER"
    font_curve.align_y = "CENTER"
    font_curve.materials.append(mat)
    obj = bpy.data.objects.new(name, font_curve)
    obj.location = loc
    obj.rotation_euler = tuple(math.radians(a) for a in rot_deg)
    coll.objects.link(obj)
    return obj


# =============================================================================
# 3. BUILDING COMPONENTS (NUMBERS FIRST: 20.0m x 7.0m, 2 FLOORS)
# =============================================================================
def build_site(M, colls):
    c = colls["site"]
    K.STAGE[0] = "site"
    # Ground plane (large enough so edges never show at horizon)
    K.box("ground_surround", -120.0, 140.0, -120.0, 140.0, -0.20, -0.06, M["grass"], bevel=0.0, coll=c)
    # Street asphalt in front (-X)
    K.box("street_asphalt", -14.0, -2.2, -120.0, 140.0, -0.10, -0.01, M["asphalt"], bevel=0.0, coll=c)
    # Street curb & front sidewalk apron
    K.box("street_curb", -2.2, -2.0, -120.0, 140.0, -0.05, 0.08, M["concrete_mid"], bevel=0.01, coll=c)
    K.box("front_apron", -2.0, 0.0, -0.5, 7.5, -0.05, 0.06, M["paving"], bevel=0.005, coll=c)

    # Main L1 foundation & finished floor slab (20m x 7m)
    K.box("slab_l1_shop", 0.0, 4.5, 0.0, 5.2, 0.0, 0.15, M["tile_shop"], bevel=0.004, coll=c)
    K.box("slab_l1_rooms", 4.5, 20.0, 0.0, 4.0, 0.0, 0.15, M["tile_room"], bevel=0.004, coll=c)
    K.box("slab_l1_corridor", 4.5, 20.0, 4.0, 5.5, 0.0, 0.15, M["tile_corridor"], bevel=0.004, coll=c)
    K.box("slab_l1_parking", 0.0, 20.0, 5.5, 7.0, 0.0, 0.11, M["paving"], bevel=0.004, coll=c)
    K.box("slab_l1_entry", 0.0, 4.5, 5.2, 5.5, 0.0, 0.13, M["paving"], bevel=0.004, coll=c)

    # Right boundary perimeter wall (Y = 6.85..7.0) with minimalist roster vents
    K.box("boundary_wall_r_low", 0.0, 20.0, 6.85, 7.0, 0.10, 1.85, M["wall_warm"], bevel=0.006, coll=c)
    K.box("boundary_wall_r_cap", 0.0, 20.0, 6.83, 7.02, 2.35, 2.45, M["concrete_dark"], bevel=0.005, coll=c)
    # Roster blocks along top of right boundary wall (for ventilation & modern look)
    for x in [0.4 + i * 0.42 for i in range(46)]:
        K.box(f"roster_r_{x:.1f}", x, x + 0.18, 6.86, 6.99, 1.85, 2.35, M["wall_white"], bevel=0.003, coll=c)

    # Front minimalist planter box with organic clustered shrubs & slender bamboo stems
    K.box("planter_front_box", -0.85, -0.05, -0.10, 1.65, 0.06, 0.48, M["concrete_dark"], bevel=0.008, coll=c)
    K.box("planter_front_soil", -0.78, -0.12, -0.02, 1.58, 0.35, 0.44, M["soil"], bevel=0.0, coll=c)
    for i, (px, py, r, h) in enumerate((
        (-0.48, 0.22, 0.16, 0.56), (-0.36, 0.34, 0.14, 0.62), (-0.54, 0.40, 0.12, 0.53),
        (-0.44, 0.72, 0.18, 0.60), (-0.32, 0.85, 0.14, 0.56), (-0.56, 0.82, 0.13, 0.54),
        (-0.45, 1.24, 0.17, 0.58), (-0.35, 1.38, 0.14, 0.64), (-0.55, 1.34, 0.13, 0.52),
    )):
        s = K.sphere(f"shrub_front_{i}", px, py, h, r, M["foliage"], squash=0.72, seg=18)
        for col in list(s.users_collection):
            col.objects.unlink(s)
        c.objects.link(s)
    # Slender ornamental bamboo stalks in front planter
    for i, (bx, by, bh) in enumerate(((-0.22, 0.18, 1.85), (-0.28, 0.32, 2.10), (-0.20, 0.50, 1.65))):
        st = K.cyl(f"bamboo_stalk_{i}", bx, by, 0.016, 0.42, bh, M["foliage"], verts=12, bevel=0.001)
        for col in list(st.users_collection):
            col.objects.unlink(st)
        c.objects.link(st)
    # Side Motorbike Parking Zone (X = 5.0..15.0, Y = 5.55..6.85) — 100% clear from front gate!
    for i in range(9):
        px = 5.2 + i * 1.10
        K.box(f"park_line_{i}", px, px + 0.05, 5.65, 6.75, 0.110, 0.115, M["park_line"], bevel=0.0, coll=c)
    # Minimalist steel & clear-glass rain canopy over side motorbike parking (X = 4.6..15.2, Y = 5.55..6.88)
    K.box("park_canopy_beam_l", 4.6, 15.2, 5.56, 5.62, 2.98, 3.05, M["metal_black"], bevel=0.002, coll=c)
    K.box("park_canopy_beam_r", 4.6, 15.2, 6.80, 6.86, 2.74, 2.81, M["metal_black"], bevel=0.002, coll=c)
    for rx in [4.8 + i * 1.15 for i in range(10)]:
        K.beam(f"park_rafter_{rx:.1f}", (rx, 5.58, 3.01), (rx, 6.86, 2.77), w=0.04, h=0.07, mat=M["metal_black"], bevel=0.002)
    K.prism(
        "park_canopy_glass",
        [(4.6, 5.58), (15.2, 5.58), (15.2, 6.88), (4.6, 6.88)],
        lambda x, y: 3.05 - (y - 5.58) * (0.24 / 1.30),
        0.012,
        M["glass"],
    )
    # Simple minimalist parked motorbike silhouettes in bays 2, 4, 6 so scale is immediately readable
    for bi, bx in enumerate((6.85, 9.05, 11.25)):
        # Wheels
        K.cyl(f"moto_wf_{bi}", bx, 5.90, 0.22, 0.11, 0.21, M["metal_black"], verts=18, bevel=0.01)
        K.cyl(f"moto_wr_{bi}", bx, 6.55, 0.22, 0.11, 0.21, M["metal_black"], verts=18, bevel=0.01)
        # Body & seat
        K.box(f"moto_body_{bi}", bx - 0.16, bx + 0.16, 5.88, 6.62, 0.34, 0.72, M["concrete_dark"] if bi % 2 == 0 else M["pack_red"], bevel=0.04, coll=c)
        K.box(f"moto_seat_{bi}", bx - 0.14, bx + 0.14, 6.12, 6.58, 0.72, 0.80, M["metal_black"], bevel=0.02, coll=c)
        K.box(f"moto_head_{bi}", bx - 0.12, bx + 0.12, 5.84, 6.02, 0.72, 1.02, M["concrete_dark"], bevel=0.03, coll=c)
        K.box(f"moto_bar_{bi}", bx - 0.34, bx + 0.34, 5.92, 5.97, 0.98, 1.02, M["metal_silver"], bevel=0.008, coll=c)


def build_warung(M, colls):
    """Front Ground-Floor Shop: Warung Sembako, Print & ATK (X=0..4.5, Y=0..5.2, Z=0.15..3.05)."""
    c = colls["l1_structure"]
    ci = colls["l1_interior"]
    K.STAGE[0] = "warung"

    z0, z1 = 0.15, 3.05
    # Left outer wall (Y=0..0.15)
    K.box("shop_wall_left", 0.0, 4.5, 0.0, 0.15, z0, z1, M["wall_white"], coll=c)
    # Back wall separating shop from service bay/room 1 (X=4.35..4.50)
    K.box("shop_wall_back", 4.35, 4.50, 0.15, 5.20, z0, z1, M["wall_white"], coll=c)
    # Right wall separating shop from kos entrance (Y=5.05..5.20) with a side service window
    K.box("shop_wall_right_front", 0.0, 1.4, 5.05, 5.20, z0, z1, M["wall_white"], coll=c)
    K.box("shop_wall_right_low", 1.4, 3.4, 5.05, 5.20, z0, 1.15, M["wall_white"], coll=c)
    K.box("shop_wall_right_high", 1.4, 3.4, 5.05, 5.20, 2.35, z1, M["wall_white"], coll=c)
    K.box("shop_wall_right_back", 3.4, 4.5, 5.05, 5.20, z0, z1, M["wall_white"], coll=c)
    # Side window frame + glass
    K.box("shop_side_win_frame_b", 1.4, 3.4, 5.07, 5.18, 1.15, 1.20, M["metal_black"], bevel=0.002, coll=c)
    K.box("shop_side_win_frame_t", 1.4, 3.4, 5.07, 5.18, 2.30, 2.35, M["metal_black"], bevel=0.002, coll=c)
    K.box("shop_side_win_glass", 1.42, 3.38, 5.11, 5.13, 1.20, 2.30, M["glass"], bevel=0.0, coll=c)

    # Front Storefront (X=0.0..0.15, Y=0.15..5.05)
    # Low stone-clad plinth under glass showcase
    K.box("shop_front_plinth", 0.0, 0.15, 0.15, 3.55, z0, 0.55, M["stone_accent"], coll=c)
    # Header beam above glass
    K.box("shop_front_header", 0.0, 0.15, 0.15, 5.05, 2.70, z1, M["wall_white"], coll=c)
    # Matte-black aluminum storefront framing & mullions
    for my in (0.18, 1.30, 2.42, 3.55, 4.30, 5.02):
        z_bot = z0 if my >= 3.55 else 0.55
        K.box(f"shop_mullion_{my:.2f}", 0.02, 0.13, my - 0.03, my + 0.03, z_bot, 2.70, M["metal_black"], bevel=0.002, coll=c)
    K.box("shop_transom_top", 0.02, 0.13, 0.15, 5.05, 2.64, 2.70, M["metal_black"], bevel=0.002, coll=c)
    K.box("shop_transom_mid", 0.02, 0.13, 0.15, 3.55, 0.55, 0.61, M["metal_black"], bevel=0.002, coll=c)
    # Storefront clear thin glass panes
    K.box("shop_glass_showcase", 0.06, 0.08, 0.21, 3.52, 0.61, 2.64, M["glass"], bevel=0.0, coll=c)
    K.box("shop_glass_door_l", 0.06, 0.08, 3.58, 4.27, z0 + 0.04, 2.64, M["glass"], bevel=0.0, coll=c)
    K.box("shop_glass_door_r", 0.06, 0.08, 4.33, 4.99, z0 + 0.04, 2.64, M["glass"], bevel=0.0, coll=c)
    # Door handles (vertical stainless pulls)
    K.cyl("shop_door_handle_l", -0.02, 4.20, 0.015, 1.00, 1.55, M["metal_silver"], bevel=0.002)
    K.cyl("shop_door_handle_r", -0.02, 4.40, 0.015, 1.00, 1.55, M["metal_silver"], bevel=0.002)

    # Front Overhang Canopy + Minimalist Signboard ("WARUNG SEMBAKO • PRINT & ATK")
    K.box("shop_canopy_slab", -1.15, 0.15, -0.05, 7.05, 2.86, 3.08, M["concrete_dark"], bevel=0.008, coll=c)
    K.box("shop_canopy_soffit", -1.08, 0.05, 0.05, 6.95, 2.83, 2.86, M["wood_wpc"], bevel=0.002, coll=c)
    # Signboard box mounted on front edge of canopy above shop
    K.box("shop_sign_box", -1.24, -1.14, 0.25, 4.95, 2.94, 3.48, M["sign_bg"], bevel=0.006, coll=c)
    K.box("shop_sign_trim_t", -1.25, -1.14, 0.24, 4.96, 3.46, 3.50, M["wood_wpc"], bevel=0.002, coll=c)
    add_3d_text(
        "shop_sign_title",
        "WARUNG SEMBAKO  |  PRINT & ATK",
        loc=(-1.25, 2.60, 3.21),
        rot_deg=(90.0, 0.0, -90.0),
        size=0.22,
        depth=0.012,
        mat=M["sign_text"],
        coll=c,
    )
    # Recessed LED downlights under canopy
    for ly in (0.8, 2.2, 3.6, 5.0, 6.2):
        K.cyl(f"canopy_led_{ly:.1f}", -0.55, ly, 0.07, 2.815, 2.832, M["led_warm"], bevel=0.001)

    # Kos Main Entrance Gate (X=0.0, Y=5.20..6.85) — minimalist black steel slatted frame (open)
    K.box("kos_gate_post_l", -0.02, 0.14, 5.20, 5.32, z0, 2.83, M["metal_black"], bevel=0.003, coll=c)
    K.box("kos_gate_post_r", -0.02, 0.14, 6.73, 6.85, z0, 2.83, M["metal_black"], bevel=0.003, coll=c)
    # Half-open sliding/swing gate leaf along the right wall so passage looks inviting
    K.box("kos_gate_leaf_frame", 0.15, 1.55, 6.68, 6.75, 0.16, 2.25, M["metal_black"], bevel=0.002, coll=c)
    for gx in [0.25 + i * 0.12 for i in range(11)]:
        K.box(f"kos_gate_slat_{gx:.2f}", gx, gx + 0.04, 6.69, 6.74, 0.22, 2.19, M["wood_wpc"], bevel=0.001, coll=c)

    # --- SHOP INTERIOR (Sembako shelves, ATK glass counter, Cashier + Print/PC) ---
    packs = [M["pack_red"], M["pack_yellow"], M["pack_blue"], M["pack_green"], M["pack_orange"]]
    # 1) Rak Sembako along Left Wall (Y=0.18..0.68, X=0.6..4.1)
    K.box("rak_sembako_back", 0.60, 4.10, 0.18, 0.22, z0, 2.15, M["metal_black"], bevel=0.002, coll=ci)
    for rx in (0.62, 1.78, 2.94, 4.08):
        K.box(f"rak_post_{rx:.2f}", rx - 0.02, rx + 0.02, 0.20, 0.66, z0, 2.15, M["metal_black"], bevel=0.002, coll=ci)
    for si, sz in enumerate((0.25, 0.72, 1.18, 1.64, 2.10)):
        K.box(f"rak_shelf_{si}", 0.60, 4.10, 0.22, 0.66, sz, sz + 0.03, M["wood_light"], bevel=0.002, coll=ci)
        if si < 4:
            # Stocked sembako boxes/bottles on each shelf
            for pi in range(12):
                px = 0.72 + pi * 0.28
                ph = 0.22 + (pi % 3) * 0.05
                K.box(
                    f"sembako_{si}_{pi}",
                    px, px + 0.20, 0.28, 0.56, sz + 0.03, sz + 0.03 + ph,
                    packs[(si * 3 + pi) % len(packs)], bevel=0.003, coll=ci
                )

    # 2) Rak ATK & Kertas HVS along Back Wall (X=3.85..4.32, Y=0.9..3.4)
    K.box("rak_atk_back", 4.28, 4.32, 0.90, 3.40, z0, 2.15, M["metal_black"], bevel=0.002, coll=ci)
    for si, sz in enumerate((0.25, 0.75, 1.25, 1.75)):
        K.box(f"rak_atk_shelf_{si}", 3.88, 4.28, 0.90, 3.40, sz, sz + 0.03, M["wood_light"], bevel=0.002, coll=ci)
        # Reams of A4/F4 printing paper & colorful stationery binders
        for pi in range(7):
            py = 1.00 + pi * 0.33
            mat_p = M["paper_white"] if si < 2 else packs[pi % len(packs)]
            K.box(f"atk_item_{si}_{pi}", 3.92, 4.22, py, py + 0.24, sz + 0.03, sz + 0.28, mat_p, bevel=0.002, coll=ci)

    # 3) Etalase Kaca ATK (Glass Display Counter, X=1.35..2.85, Y=1.95..2.55)
    K.box("etalase_base", 1.35, 2.85, 1.95, 2.55, z0, 0.45, M["wood_wpc"], bevel=0.003, coll=ci)
    K.box("etalase_top", 1.35, 2.85, 1.95, 2.55, 1.02, 1.05, M["glass"], bevel=0.0, coll=ci)
    K.box("etalase_front_glass", 1.35, 1.37, 1.95, 2.55, 0.45, 1.02, M["glass"], bevel=0.0, coll=ci)
    K.box("etalase_mid_shelf", 1.38, 2.82, 1.98, 2.52, 0.72, 0.74, M["glass"], bevel=0.0, coll=ci)
    for cx in (1.36, 2.84):
        for cy in (1.96, 2.54):
            K.box(f"etalase_post_{cx:.2f}_{cy:.2f}", cx - 0.015, cx + 0.015, cy - 0.015, cy + 0.015, 0.45, 1.05, M["metal_silver"], bevel=0.001, coll=ci)
    # Stationery boxes inside etalase
    for pi in range(5):
        K.box(f"etalase_item_{pi}", 1.48 + pi * 0.26, 1.68 + pi * 0.26, 2.08, 2.40, 0.74, 0.84, packs[pi % len(packs)], bevel=0.002, coll=ci)

    # 4) Meja Kasir + Komputer + Mesin Print/Fotokopi (X=2.40..3.65, Y=3.60..4.95)
    K.box("desk_print_top", 2.40, 3.65, 3.65, 4.95, 0.88, 0.93, M["wood_light"], bevel=0.003, coll=ci)
    K.box("desk_print_body", 2.45, 3.60, 3.70, 4.90, z0, 0.88, M["wall_warm"], bevel=0.003, coll=ci)
    # PC Monitor on counter
    K.box("pc_monitor", 2.75, 2.80, 4.15, 4.65, 1.02, 1.34, M["printer_body"], bevel=0.003, coll=ci)
    K.box("pc_screen", 2.74, 2.755, 4.18, 4.62, 1.05, 1.31, M["led_shop"], bevel=0.0, coll=ci)
    K.box("pc_stand", 2.76, 2.86, 4.36, 4.44, 0.93, 1.03, M["metal_black"], bevel=0.002, coll=ci)
    # Printer / Photocopy machine next to desk
    K.box("printer_unit", 3.15, 3.68, 3.65, 4.25, 0.93, 1.24, M["printer_body"], bevel=0.006, coll=ci)
    K.box("printer_tray", 3.05, 3.20, 3.78, 4.12, 1.00, 1.04, M["paper_white"], bevel=0.001, coll=ci)

    # Bright interior shop ceiling panel lights
    for lx in (1.4, 3.1):
        for ly in (1.4, 3.6):
            K.box(f"shop_led_{lx:.1f}_{ly:.1f}", lx - 0.30, lx + 0.30, ly - 0.15, ly + 0.15, z1 - 0.03, z1 - 0.005, M["led_shop"], bevel=0.001, coll=ci)
            K.light(f"shop_area_{lx:.1f}_{ly:.1f}", "AREA", (lx, ly, z1 - 0.12), energy=85.0, color=(1.0, 0.96, 0.90), size=0.6)


def build_room(room_id, x0, z0, M, struct_coll, int_coll, skip_left_wall=False):
    """
    One modular 3.0m x 4.0m Kos Room with En-Suite Bathroom (Kamar Mandi Dalam 1.25m x 1.50m).
    X: x0 .. x0 + 3.00
    Y: 0.00 .. 4.00
    Z: z0 .. z0 + 2.90
    """
    x1 = x0 + 3.00
    z1 = z0 + 2.90
    wt = 0.12  # partition wall thickness

    # Back exterior wall (Y = 0.00..0.15) with high horizontal vent window (Z = z0+2.15 .. z0+2.60)
    K.box(f"{room_id}_wall_back_low", x0, x1, 0.0, 0.15, z0, z0 + 2.15, M["wall_white"], coll=struct_coll)
    K.box(f"{room_id}_wall_back_top", x0, x1, 0.0, 0.15, z0 + 2.60, z1, M["wall_white"], coll=struct_coll)
    K.box(f"{room_id}_wall_back_p1", x0, x0 + 0.35, 0.0, 0.15, z0 + 2.15, z0 + 2.60, M["wall_white"], coll=struct_coll)
    K.box(f"{room_id}_wall_back_p2", x0 + 1.15, x0 + 1.55, 0.0, 0.15, z0 + 2.15, z0 + 2.60, M["wall_white"], coll=struct_coll)
    K.box(f"{room_id}_wall_back_p3", x1 - 0.35, x1, 0.0, 0.15, z0 + 2.15, z0 + 2.60, M["wall_white"], coll=struct_coll)
    # Frosted vent glass on back wall
    K.box(f"{room_id}_vent_bath", x0 + 0.35, x0 + 1.15, 0.06, 0.09, z0 + 2.15, z0 + 2.60, M["glass_frost"], bevel=0.0, coll=struct_coll)
    K.box(f"{room_id}_vent_bed", x0 + 1.55, x1 - 0.35, 0.06, 0.09, z0 + 2.15, z0 + 2.60, M["glass"], bevel=0.0, coll=struct_coll)

    # Left divider wall (at x0)
    if not skip_left_wall:
        K.box(f"{room_id}_wall_left", x0, x0 + wt, 0.15, 3.88, z0, z1, M["wall_white"], coll=struct_coll)

    # Corridor-facing front wall (Y = 3.88..4.00)
    # Door opening: x0 + 0.25 .. x0 + 1.10 (0.85m wide x 2.10m tall)
    # Window opening: x0 + 1.45 .. x0 + 2.65 (1.20m wide x 1.45m tall, Z = z0+0.75..z0+2.20)
    K.box(f"{room_id}_front_p1", x0, x0 + 0.25, 3.88, 4.00, z0, z1, M["wall_white"], coll=struct_coll)
    K.box(f"{room_id}_front_door_top", x0 + 0.25, x0 + 1.10, 3.88, 4.00, z0 + 2.10, z1, M["wall_white"], coll=struct_coll)
    K.box(f"{room_id}_front_p2", x0 + 1.10, x0 + 1.45, 3.88, 4.00, z0, z1, M["wall_white"], coll=struct_coll)
    K.box(f"{room_id}_front_win_bot", x0 + 1.45, x0 + 2.65, 3.88, 4.00, z0, z0 + 0.75, M["wall_white"], coll=struct_coll)
    K.box(f"{room_id}_front_win_top", x0 + 1.45, x0 + 2.65, 3.88, 4.00, z0 + 2.20, z1, M["wall_white"], coll=struct_coll)
    K.box(f"{room_id}_front_p3", x0 + 2.65, x1, 3.88, 4.00, z0, z1, M["wall_white"], coll=struct_coll)

    # Door frame + wood door leaf + handle
    K.box(f"{room_id}_door_frame_l", x0 + 0.25, x0 + 0.30, 3.86, 4.02, z0, z0 + 2.10, M["metal_black"], bevel=0.002, coll=struct_coll)
    K.box(f"{room_id}_door_frame_r", x0 + 1.05, x0 + 1.10, 3.86, 4.02, z0, z0 + 2.10, M["metal_black"], bevel=0.002, coll=struct_coll)
    K.box(f"{room_id}_door_frame_t", x0 + 0.25, x0 + 1.10, 3.86, 4.02, z0 + 2.05, z0 + 2.10, M["metal_black"], bevel=0.002, coll=struct_coll)
    K.box(f"{room_id}_door_leaf", x0 + 0.30, x0 + 1.05, 3.91, 3.96, z0 + 0.01, z0 + 2.05, M["wood_door"], bevel=0.003, coll=struct_coll)
    K.box(f"{room_id}_door_handle", x0 + 0.94, x0 + 1.02, 3.96, 4.01, z0 + 1.00, z0 + 1.04, M["metal_silver"], bevel=0.002, coll=struct_coll)

    # Window frame + glass
    K.box(f"{room_id}_win_f_b", x0 + 1.45, x0 + 2.65, 3.88, 4.00, z0 + 0.75, z0 + 0.80, M["metal_black"], bevel=0.002, coll=struct_coll)
    K.box(f"{room_id}_win_f_t", x0 + 1.45, x0 + 2.65, 3.88, 4.00, z0 + 2.15, z0 + 2.20, M["metal_black"], bevel=0.002, coll=struct_coll)
    K.box(f"{room_id}_win_f_l", x0 + 1.45, x0 + 1.50, 3.88, 4.00, z0 + 0.80, z0 + 2.15, M["metal_black"], bevel=0.002, coll=struct_coll)
    K.box(f"{room_id}_win_f_r", x0 + 2.60, x0 + 2.65, 3.88, 4.00, z0 + 0.80, z0 + 2.15, M["metal_black"], bevel=0.002, coll=struct_coll)
    K.box(f"{room_id}_win_mullion", x0 + 2.03, x0 + 2.07, 3.90, 3.98, z0 + 0.80, z0 + 2.15, M["metal_black"], bevel=0.001, coll=struct_coll)
    K.box(f"{room_id}_win_glass", x0 + 1.50, x0 + 2.60, 3.93, 3.95, z0 + 0.80, z0 + 2.15, M["glass"], bevel=0.0, coll=struct_coll)

    # Warm exterior wall sconce next to door
    K.box(f"{room_id}_sconce_body", x0 + 1.22, x0 + 1.32, 4.00, 4.08, z0 + 1.85, z0 + 2.05, M["metal_black"], bevel=0.002, coll=struct_coll)
    K.box(f"{room_id}_sconce_glow", x0 + 1.23, x0 + 1.31, 4.01, 4.07, z0 + 1.83, z0 + 1.85, M["led_warm"], bevel=0.0, coll=struct_coll)

    # --- EN-SUITE BATHROOM (Kamar Mandi Dalam: 1.25m x 1.50m in back-left corner) ---
    bx0, bx1 = x0 + wt, x0 + 1.38
    by0, by1 = 0.15, 1.65
    K.box(f"{room_id}_bath_floor", bx0, bx1, by0, by1, z0, z0 + 0.02, M["tile_bath"], bevel=0.001, coll=int_coll)
    # Bathroom walls (X=bx1 along Y=0.15..1.65, Y=by1 with 0.65m door opening)
    K.box(f"{room_id}_bath_wall_x", bx1 - 0.08, bx1, by0, by1, z0, z1, M["wall_warm"], coll=int_coll)
    K.box(f"{room_id}_bath_wall_y_l", bx0, bx0 + 0.55, by1 - 0.08, by1, z0, z1, M["wall_warm"], coll=int_coll)
    K.box(f"{room_id}_bath_wall_y_t", bx0 + 0.55, bx1, by1 - 0.08, by1, z0 + 2.00, z1, M["wall_warm"], coll=int_coll)
    K.box(f"{room_id}_bath_door", bx0 + 0.57, bx1 - 0.09, by1 - 0.05, by1 - 0.02, z0 + 0.02, z0 + 1.98, M["wall_white"], bevel=0.002, coll=int_coll)
    # Toilet & small sink
    K.box(f"{room_id}_toilet_tank", bx0 + 0.06, bx0 + 0.42, by0 + 0.05, by0 + 0.24, z0 + 0.40, z0 + 0.80, M["ceramic"], bevel=0.01, coll=int_coll)
    K.box(f"{room_id}_toilet_bowl", bx0 + 0.08, bx0 + 0.40, by0 + 0.24, by0 + 0.62, z0 + 0.02, z0 + 0.40, M["ceramic"], bevel=0.02, coll=int_coll)
    K.box(f"{room_id}_sink", bx1 - 0.42, bx1 - 0.10, by0 + 0.06, by0 + 0.36, z0 + 0.78, z0 + 0.88, M["ceramic"], bevel=0.01, coll=int_coll)

    # --- ROOM FURNITURE (Bed, Desk, Wardrobe) ---
    # Bed (1.2m x 2.0m) against back-right corner
    K.box(f"{room_id}_bed_frame", x1 - 1.32, x1 - 0.12, 0.22, 2.22, z0, z0 + 0.28, M["wood_light"], bevel=0.006, coll=int_coll)
    K.box(f"{room_id}_bed_head", x1 - 1.32, x1 - 0.12, 0.17, 0.24, z0 + 0.28, z0 + 0.95, M["wood_wpc"], bevel=0.005, coll=int_coll)
    K.box(f"{room_id}_bed_matt", x1 - 1.28, x1 - 0.16, 0.26, 2.18, z0 + 0.28, z0 + 0.48, M["bed_sheet"], bevel=0.02, coll=int_coll)
    K.box(f"{room_id}_bed_blanket", x1 - 1.29, x1 - 0.15, 0.95, 2.20, z0 + 0.46, z0 + 0.51, M["bed_blanket"], bevel=0.015, coll=int_coll)
    K.box(f"{room_id}_bed_pillow", x1 - 1.05, x1 - 0.38, 0.32, 0.68, z0 + 0.48, z0 + 0.59, M["bed_sheet"], bevel=0.03, coll=int_coll)

    # Study desk under corridor window (Y = 3.30..3.85)
    K.box(f"{room_id}_desk_top", x0 + 1.50, x1 - 0.25, 3.30, 3.85, z0 + 0.72, z0 + 0.76, M["wood_light"], bevel=0.003, coll=int_coll)
    K.box(f"{room_id}_desk_leg1", x0 + 1.52, x0 + 1.56, 3.32, 3.83, z0, z0 + 0.72, M["metal_black"], bevel=0.002, coll=int_coll)
    K.box(f"{room_id}_desk_leg2", x1 - 0.29, x1 - 0.25, 3.32, 3.83, z0, z0 + 0.72, M["metal_black"], bevel=0.002, coll=int_coll)

    # Compact wardrobe next to bathroom (Y = 1.75..2.65)
    K.box(f"{room_id}_wardrobe", x0 + wt + 0.02, x0 + wt + 0.54, 1.80, 2.75, z0, z0 + 2.00, M["wood_wpc"], bevel=0.005, coll=int_coll)


def build_compact_staircase(M, colls):
    """
    Space-saving minimalist straight steel-stringer + wood-tread staircase
    relocated to the REAR END of the right side wall (X = 15.40..18.76, landing 18.76..19.92, Y = 5.82..6.82)
    so the ENTIRE front-to-mid side lane (X = 0..15.4m) is 100% unobstructed for motorbike parking!
    """
    c = colls["stairs"]
    K.STAGE[0] = "stairs"

    n_steps = 16
    z_start, z_end = 0.15, 3.20
    x_start = 15.40
    tread_run = 0.21
    tread_depth = 0.25
    rise = (z_end - z_start) / n_steps
    y0, y1 = 5.82, 6.82

    # Two sleek matte-black steel stringer beams
    x_end = x_start + n_steps * tread_run  # 18.76
    for sy in (y0 + 0.08, y1 - 0.08):
        K.beam(
            f"stair_stringer_{sy:.2f}",
            (x_start, sy, z_start + 0.02),
            (x_end, sy, z_end - 0.06),
            w=0.06, h=0.18, mat=M["metal_black"], bevel=0.003
        )

    # 16 warm wood treads
    for i in range(n_steps):
        tx0 = x_start + i * tread_run
        tz = z_start + (i + 1) * rise
        K.box(f"stair_tread_{i:02d}", tx0, tx0 + tread_depth, y0, y1, tz - 0.045, tz, M["wood_wpc"], bevel=0.004, coll=c)

    # Minimalist steel handrail on open side (Y = y0)
    K.beam(
        "stair_handrail",
        (x_start, y0 + 0.03, z_start + 0.95),
        (x_end, y0 + 0.03, z_end + 0.95),
        w=0.04, h=0.04, mat=M["metal_black"], bevel=0.003
    )
    for i in (0, 4, 8, 12, 15):
        px = x_start + i * tread_run + 0.10
        pz = z_start + (i + 1) * rise
        K.box(f"stair_baluster_{i}", px - 0.015, px + 0.015, y0 + 0.015, y0 + 0.045, pz, pz + 0.95, M["metal_black"], bevel=0.001, coll=c)

    # Compact upper landing bridge at rear end (X = 18.76..19.95, Y = 5.56..6.85) connecting to L2 corridor
    lx0, lx1 = x_end, 19.95
    K.box("stair_landing_slab", lx0, lx1, 5.56, 6.85, 3.05, 3.20, M["tile_corridor"], bevel=0.004, coll=c)
    # Landing sleek black-steel + glass balustrade
    K.box("stair_landing_rail_bt", lx1 - 0.05, lx1, 5.56, 6.85, 4.22, 4.26, M["metal_black"], bevel=0.002, coll=c)
    K.box("stair_landing_rail_bb", lx1 - 0.05, lx1, 5.56, 6.85, 3.22, 3.26, M["metal_black"], bevel=0.002, coll=c)
    K.box("stair_landing_post_b1", lx1 - 0.05, lx1, 5.56, 5.61, 3.20, 4.26, M["metal_black"], bevel=0.002, coll=c)
    K.box("stair_landing_post_b2", lx1 - 0.05, lx1, 6.80, 6.85, 3.20, 4.26, M["metal_black"], bevel=0.002, coll=c)
    K.box("stair_landing_glass_b", lx1 - 0.03, lx1 - 0.01, 5.61, 6.80, 3.26, 4.22, M["glass"], bevel=0.0, coll=c)
    K.box("stair_landing_rail_rt", lx0, lx1, 6.80, 6.85, 4.22, 4.26, M["metal_black"], bevel=0.002, coll=c)
    K.box("stair_landing_rail_rb", lx0, lx1, 6.80, 6.85, 3.22, 3.26, M["metal_black"], bevel=0.002, coll=c)
    K.box("stair_landing_post_r1", lx0, lx0 + 0.05, 6.80, 6.85, 3.20, 4.26, M["metal_black"], bevel=0.002, coll=c)
    K.box("stair_landing_glass_r", lx0 + 0.05, lx1 - 0.05, 6.82, 6.84, 3.26, 4.22, M["glass"], bevel=0.0, coll=c)
    # Light steel column supporting landing corner
    K.box("stair_landing_col", lx1 - 0.12, lx1, 6.72, 6.84, 0.11, 3.05, M["metal_black"], bevel=0.003, coll=c)

    # Rain protection pergola/canopy over rear staircase
    K.box("stair_canopy_frame_l", x_start - 0.2, lx1 + 0.1, 5.60, 5.68, 6.18, 6.28, M["metal_black"], bevel=0.002, coll=c)
    K.box("stair_canopy_frame_r", x_start - 0.2, lx1 + 0.1, 6.78, 6.86, 5.95, 6.05, M["metal_black"], bevel=0.002, coll=c)
    for rx in [x_start - 0.1 + i * 0.78 for i in range(7)]:
        K.beam(f"stair_rafter_{rx:.1f}", (rx, 5.62, 6.22), (rx, 6.86, 6.00), w=0.05, h=0.08, mat=M["metal_black"], bevel=0.002)
    K.prism(
        "stair_canopy_glass",
        [(x_start - 0.2, 5.60), (lx1 + 0.1, 5.60), (lx1 + 0.1, 6.88), (x_start - 0.2, 6.88)],
        lambda x, y: 6.28 - (y - 5.60) * (0.23 / 1.28),
        0.015,
        M["glass"]
    )


def build_building(M, colls):
    c1 = colls["l1_structure"]
    c1i = colls["l1_interior"]
    c2 = colls["l2_structure"]
    c2i = colls["l2_interior"]
    cr = colls["roof"]

    # --- LANTAI 1 ---
    K.STAGE[0] = "l1"
    build_warung(M, colls)
    # Service/plumbing niche between shop (4.5) and Room 1 (5.0)
    K.box("l1_service_box", 4.50, 5.00, 0.0, 4.00, 0.15, 3.05, M["wall_warm"], coll=c1)

    # 5 Rooms on Lantai 1 (X = 5.0 .. 20.0, each 3.0m x 4.0m)
    for i in range(5):
        build_room(f"L1_R{i+1}", 5.0 + i * 3.0, 0.15, M, c1, c1i)
    # End rear wall at X = 20.0
    K.box("l1_wall_rear_end", 19.85, 20.0, 0.0, 5.60, 0.15, 3.05, M["wall_white"], coll=c1)

    # Structural columns along corridor edge (Y = 5.38..5.60)
    for cx in (4.90, 8.00, 11.00, 14.00, 17.00, 19.80):
        K.box(f"l1_col_{cx:.1f}", cx, cx + 0.20, 5.38, 5.58, 0.15, 3.05, M["concrete_dark"], bevel=0.005, coll=c1)

    # --- COMPACT STAIRCASE ---
    build_compact_staircase(M, colls)

    # --- LANTAI 2 SLAB & STRUCTURE (Z = 3.05..3.20 slab, rooms Z = 3.20..6.10) ---
    K.STAGE[0] = "l2"
    # L2 Floor Slabs (cantilevered slightly to X = -0.35 for sleek minimalist facade box)
    K.box("slab_l2_balcony_front", -0.35, 2.00, 0.0, 5.60, 3.05, 3.20, M["tile_corridor"], bevel=0.006, coll=c2)
    K.box("slab_l2_rooms", 2.00, 20.00, 0.0, 4.00, 3.05, 3.20, M["tile_room"], bevel=0.004, coll=c2)
    K.box("slab_l2_corridor", 2.00, 20.00, 4.00, 5.60, 3.05, 3.20, M["tile_corridor"], bevel=0.004, coll=c2)

    # 6 Rooms on Lantai 2 (X = 2.0 .. 20.0, each 3.0m x 4.0m)
    for i in range(6):
        build_room(f"L2_R{i+1}", 2.0 + i * 3.0, 3.20, M, c2, c2i, skip_left_wall=(i == 0))
    # End rear wall at X = 20.0 (L2)
    K.box("l2_wall_rear_end", 19.85, 20.0, 0.0, 5.60, 3.20, 6.25, M["wall_white"], coll=c2)

    # Front Wall of Room L2_R1 facing the front minimalist balcony (X = 1.88..2.02) with REAL window opening!
    K.box("l2_front_wall_l", 1.88, 2.02, 0.0, 1.00, 3.20, 6.10, M["wall_white"], coll=c2)
    K.box("l2_front_wall_r", 1.88, 2.02, 3.00, 4.00, 3.20, 6.10, M["wall_white"], coll=c2)
    K.box("l2_front_wall_b", 1.88, 2.02, 1.00, 3.00, 3.20, 3.95, M["wall_white"], coll=c2)
    K.box("l2_front_wall_t", 1.88, 2.02, 1.00, 3.00, 5.55, 6.10, M["wall_white"], coll=c2)
    K.box("l2_front_win_fb", 1.88, 2.00, 1.00, 3.00, 3.95, 4.01, M["metal_black"], bevel=0.002, coll=c2)
    K.box("l2_front_win_ft", 1.88, 2.00, 1.00, 3.00, 5.49, 5.55, M["metal_black"], bevel=0.002, coll=c2)
    K.box("l2_front_win_fl", 1.88, 2.00, 1.00, 1.06, 4.01, 5.49, M["metal_black"], bevel=0.002, coll=c2)
    K.box("l2_front_win_fr", 1.88, 2.00, 2.94, 3.00, 4.01, 5.49, M["metal_black"], bevel=0.002, coll=c2)
    K.box("l2_front_win_mid", 1.90, 1.98, 1.98, 2.02, 4.01, 5.49, M["metal_black"], bevel=0.002, coll=c2)
    K.box("l2_front_accent_glass", 1.93, 1.95, 1.06, 2.94, 4.01, 5.49, M["glass"], bevel=0.0, coll=c2)

    # Minimalist Modern Front Facade Architectural Frame (Cantilevered Box at X = -0.35..2.0)
    # Thick charcoal architectural portal frame (left wall, top fascia, right fin)
    K.box("facade_frame_left", -0.35, 2.00, -0.05, 0.22, 3.05, 6.65, M["concrete_dark"], bevel=0.008, coll=c2)
    K.box("facade_frame_top", -0.35, 2.00, -0.05, 5.68, 6.25, 6.65, M["concrete_dark"], bevel=0.008, coll=c2)
    K.box("facade_frame_right", -0.35, 1.20, 5.45, 5.68, 3.05, 6.65, M["concrete_dark"], bevel=0.008, coll=c2)
    # Warm WPC wood vertical louver slats (*kisi-kisi kayu*) on front left & right bays
    for ly in [0.35 + i * 0.14 for i in range(10)]:
        K.box(f"facade_slat_l_{ly:.2f}", -0.20, -0.10, ly, ly + 0.055, 3.20, 6.25, M["wood_wpc"], bevel=0.002, coll=c2)
    for ly in [4.15 + i * 0.14 for i in range(9)]:
        K.box(f"facade_slat_r_{ly:.2f}", -0.20, -0.10, ly, ly + 0.055, 3.20, 6.25, M["wood_wpc"], bevel=0.002, coll=c2)
    # Front balcony glass balustrade (Y = 1.75..4.05, X = -0.20)
    K.box("balcony_front_rail_t", -0.22, -0.16, 1.72, 4.10, 4.22, 4.26, M["metal_black"], bevel=0.002, coll=c2)
    K.box("balcony_front_glass", -0.20, -0.18, 1.74, 4.08, 3.22, 4.22, M["glass"], bevel=0.0, coll=c2)
    # Warm recessed LED strip along facade ceiling
    K.box("facade_led_strip", -0.10, 0.02, 0.30, 5.35, 6.22, 6.25, M["led_warm"], bevel=0.0, coll=c2)

    # L2 Corridor Balcony Railing (Y = 5.52..5.58, continuous from X = 1.20 to 18.76; open entry to rear stair landing X = 18.76..19.95!)
    rail_segments = [(1.20, 18.76)]
    for idx, (rx0, rx1) in enumerate(rail_segments):
        K.box(f"l2_rail_top_{idx}", rx0, rx1, 5.52, 5.58, 4.22, 4.26, M["metal_black"], bevel=0.002, coll=c2)
        K.box(f"l2_rail_bot_{idx}", rx0, rx1, 5.53, 5.57, 3.22, 3.26, M["metal_black"], bevel=0.002, coll=c2)
        K.box(f"l2_rail_glass_{idx}", rx0 + 0.02, rx1 - 0.02, 5.54, 5.56, 3.26, 4.22, M["glass"], bevel=0.0, coll=c2)

    # L2 Structural Columns along corridor edge (Y = 5.40..5.58)
    for cx in (2.00, 5.00, 8.00, 11.00, 14.00, 17.00, 19.80):
        K.box(f"l2_col_{cx:.1f}", cx, cx + 0.18, 5.40, 5.58, 3.20, 6.25, M["concrete_dark"], bevel=0.004, coll=c2)

    # Warm corridor ceiling downlights (L1 & L2)
    for z_ceil in (3.04, 6.24):
        for lx in (3.5, 6.5, 9.5, 12.5, 15.5, 18.5):
            if z_ceil < 4.0 and lx < 5.0:
                continue
            K.cyl(f"corr_led_{z_ceil:.1f}_{lx:.1f}", lx, 4.75, 0.06, z_ceil - 0.02, z_ceil, M["led_warm"], bevel=0.001)

    # --- ROOF & PARAPET (Separate collection so Cutaway Plan can hide it cleanly!) ---
    K.STAGE[0] = "roof"
    K.box("roof_slab", -0.35, 20.15, -0.05, 5.75, 6.10, 6.38, M["wall_white"], bevel=0.006, coll=cr)
    # Minimalist parapet walls around flat roof
    K.box("parapet_left", -0.35, 20.15, -0.05, 0.15, 6.38, 7.05, M["wall_white"], bevel=0.006, coll=cr)
    K.box("parapet_right", 2.00, 20.15, 5.55, 5.75, 6.38, 7.05, M["wall_white"], bevel=0.006, coll=cr)
    K.box("parapet_rear", 19.95, 20.15, -0.05, 5.75, 6.38, 7.05, M["wall_white"], bevel=0.006, coll=cr)
    K.box("parapet_front_hi", -0.35, 0.05, -0.05, 5.75, 6.65, 7.15, M["wall_white"], bevel=0.006, coll=cr)
    # Dark charcoal coping trim on top of parapets
    K.box("coping_left", -0.37, 20.17, -0.07, 0.17, 7.05, 7.11, M["concrete_dark"], bevel=0.003, coll=cr)
    K.box("coping_right", 1.98, 20.17, 5.53, 5.77, 7.05, 7.11, M["concrete_dark"], bevel=0.003, coll=cr)
    K.box("coping_rear", 19.93, 20.17, -0.07, 5.77, 7.05, 7.11, M["concrete_dark"], bevel=0.003, coll=cr)
    K.box("coping_front", -0.37, 0.07, -0.07, 5.77, 7.15, 7.21, M["concrete_dark"], bevel=0.003, coll=cr)
    # 2 Rooftop water tanks (toren air) tucked neatly at the rear (linked to roof collection so cutaway hides them!)
    for tid, ty in (("toren_air_1", 1.3), ("toren_air_2", 2.7)):
        tk = K.cyl(tid, 18.6, ty, 0.55, 6.38, 7.65, M["tank_blue"], bevel=0.04)
        for col in list(tk.users_collection):
            col.objects.unlink(tk)
        cr.objects.link(tk)


# =============================================================================
# 4. CAMERAS & RENDER SHOTS
# =============================================================================
def render_shots(scene, colls, shots, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    cams = {
        # 1. Hero 3/4 exterior from front-right street view
        "hero_front": K.camera("cam_hero_front", loc=(-10.5, 13.5, 4.6), target=(6.2, 3.2, 3.1), lens=32),
        # 2. Side-corridor 3/4 view showing all 11 rooms, compact stair, and 20m length
        "side_corridor": K.camera("cam_side_corridor", loc=(12.5, 19.5, 7.2), target=(9.5, 3.2, 3.0), lens=28),
        # 3. High isometric cutaway plan (hides roof so L2 6 rooms + corridor + stair are crystal clear)
        "cutaway_plan": K.camera("cam_cutaway_plan", loc=(10.0, 21.0, 21.5), target=(10.0, 3.4, 3.2), lens=38),
        # 4. Street-level close-up of Warung Sembako, Print & ATK + kos gate
        "warung_detail": K.camera("cam_warung_detail", loc=(-6.5, 5.8, 2.2), target=(1.2, 2.9, 1.9), lens=34),
    }

    for shot in shots:
        if shot not in cams:
            print(f"[warn] Unknown shot: {shot}")
            continue
        # Hide roof only for cutaway_plan
        colls["roof"].hide_render = (shot == "cutaway_plan")
        colls["roof"].hide_viewport = (shot == "cutaway_plan")

        scene.camera = cams[shot]
        out_path = os.path.join(out_dir, f"{shot}.png")
        scene.render.filepath = out_path
        print(f"[render] {shot} -> {out_path}")
        bpy.ops.render.render(write_still=True)

    # Restore roof visibility before saving .blend
    colls["roof"].hide_render = False
    colls["roof"].hide_viewport = False
    scene.camera = cams["hero_front"]


def main():
    opts, shots = K.args(default_shots=("hero_front", "side_corridor", "cutaway_plan", "warung_detail"))
    scene = setup_scene(opts, default_samples=48, default_res="1280x720")
    setup_world(scene)
    M = make_materials()

    colls = {
        "site": make_collection("01_Site"),
        "l1_structure": make_collection("02_Lantai1_Struktur"),
        "l1_interior": make_collection("03_Lantai1_Interior"),
        "stairs": make_collection("04_Tangga_Minimalis"),
        "l2_structure": make_collection("05_Lantai2_Struktur"),
        "l2_interior": make_collection("06_Lantai2_Interior"),
        "roof": make_collection("07_Atap_Parapet"),
    }

    build_building(M, colls)
    build_site(M, colls)

    proj_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    out_dir = opts.get("out", os.path.join(proj_dir, "renders"))
    blend_path = os.path.join(proj_dir, "kos_kosan_20x7.blend")

    if not opts.get("no_render"):
        render_shots(scene, colls, shots, out_dir)

    bpy.ops.wm.save_as_mainfile(filepath=blend_path)
    print(f"[saved] {blend_path}")


if __name__ == "__main__":
    main()
