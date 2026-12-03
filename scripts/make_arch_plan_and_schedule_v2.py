"""
Generator Gambar Denah Arsitektur 2D (CAD Style) + Gantt Chart 12 Minggu, Cashflow & Manajemen Pekerja
Proyek: Kos-Kosan Minimalis Modern 20m x 7m — Versi 2 (1 Lantai Siap Tumbuh, 108 m2)

Output:
  renders_v2/Denah_Arsitektur_2D_Kos_V2.png  (2400 x 1400 px, CAD blueprint style)
  renders_v2/Gantt_Cashflow_Kos_V2.png       (2000 x 1250 px, 12-week Gantt + Cashflow + Workers)
  Jadwal_Cashflow_Pekerja_V2.csv             (Excel-ready phase schedule & cashflow)
"""
import csv
import math
import os
from PIL import Image, ImageDraw, ImageFont

PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R_V2 = os.path.join(PROJ, "renders_v2")
os.makedirs(R_V2, exist_ok=True)


def load_font(size, bold=False):
    paths = (
        ["C:/Windows/Fonts/segoeuib.ttf", "C:/Windows/Fonts/arialbd.ttf"]
        if bold else
        ["C:/Windows/Fonts/segoeui.ttf", "C:/Windows/Fonts/arial.ttf"]
    )
    for p in paths:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


F_XL = load_font(34, True)
F_LG = load_font(24, True)
F_MD = load_font(18, True)
F_SM = load_font(15, False)
F_SMB = load_font(15, True)
F_XS = load_font(13, False)
F_XSB = load_font(13, True)


def rp(v):
    return f"Rp {v:,.0f}".replace(",", ".")


# =============================================================================
# 1. TRUE 2D ARCHITECTURAL FLOOR PLAN (CAD STYLE, SCALE 1:100)
# =============================================================================
def draw_2d_floor_plan():
    W, H = 2400, 1400
    img = Image.new("RGB", (W, H), (252, 252, 250))
    dr = ImageDraw.Draw(img)

    # Coordinate transform: 1 meter = 96 px (20m = 1920 px, 7m = 672 px)
    S = 92.0
    OX, OY = 210, 320  # origin (X=0, Y=0) at top-left of building (Y increases downward so street=left, rooms=top, corridor/parking=bottom)

    def pt(x, y):
        return (int(OX + x * S), int(OY + y * S))

    def rect(x0, y0, x1, y1, fill=None, outline=None, width=1):
        p0, p1 = pt(x0, y0), pt(x1, y1)
        dr.rectangle([min(p0[0], p1[0]), min(p0[1], p1[1]), max(p0[0], p1[0]), max(p0[1], p1[1])], fill=fill, outline=outline, width=width)

    # Outer architectural border & header
    dr.rectangle([24, 24, W - 24, H - 24], outline=(30, 36, 44), width=3)
    dr.rectangle([24, 24, W - 24, 108], fill=(26, 32, 40))
    dr.rectangle([24, 102, W - 24, 108], fill=(186, 122, 54))
    dr.text((52, 38), "DENAH ARSITEKTUR 2D — KOS-KOSAN MINIMALIS MODERN 20,00 m × 7,00 m (VERSI 2)", font=F_XL, fill=(255, 255, 255))
    dr.text((52, 78), "Skala Visual 1 : 100  •  1 Lantai Siap Tumbuh (108 m²)  •  5 Kamar (3×4 m + KM Dalam) + Toko Warung/Print/ATK + Parkir Samping + 12 Titik Kolom Struktur", font=F_SM, fill=(210, 206, 198))

    # Subtle room zone fills (architectural pastel zoning)
    rect(0.0, 0.0, 4.5, 5.2, fill=(255, 248, 232))     # Toko Warung
    rect(4.5, 0.0, 5.0, 4.0, fill=(235, 235, 232))     # Service niche
    for i in range(5):
        rx0 = 5.0 + i * 3.0
        rect(rx0, 0.0, rx0 + 3.0, 4.0, fill=(242, 247, 250))          # Kamar Kos
        rect(rx0 + 0.12, 0.15, rx0 + 1.38, 1.65, fill=(224, 238, 242))  # KM Dalam
    rect(4.5, 4.0, 20.0, 5.5, fill=(245, 243, 238))    # Koridor
    rect(0.0, 5.5, 20.0, 7.0, fill=(232, 235, 238))    # Parkir Motor
    rect(0.0, 5.2, 4.5, 5.5, fill=(232, 235, 238))

    # --- STRUCTURAL GRIDLINES (AS BANGUNAN) ---
    x_grids = [("1", 0.0), ("2", 4.5), ("3", 5.0), ("4", 8.0), ("5", 11.0), ("6", 14.0), ("7", 17.0), ("8", 20.0)]
    y_grids = [("A", 0.0), ("B", 4.0), ("C", 5.5), ("D", 7.0)]

    for lbl, gx in x_grids:
        px = pt(gx, 0)[0]
        # Dashed gridline
        for dy in range(OY - 95, OY + int(7.0 * S) + 85, 16):
            dr.line([(px, dy), (px, min(dy + 8, OY + int(7.0 * S) + 85))], fill=(180, 186, 194), width=1)
        # Top grid bubble
        dr.ellipse([px - 16, OY - 128, px + 16, OY - 96], fill=(255, 255, 255), outline=(40, 46, 54), width=2)
        dr.text((px - 5, OY - 121), lbl, font=F_SMB, fill=(30, 36, 44))

    for lbl, gy in y_grids:
        py = pt(0, gy)[1]
        for dx in range(OX - 95, OX + int(20.0 * S) + 75, 16):
            dr.line([(dx, py), (min(dx + 8, OX + int(20.0 * S) + 75), py)], fill=(180, 186, 194), width=1)
        dr.ellipse([OX - 128, py - 16, OX - 96, py + 16], fill=(255, 255, 255), outline=(40, 46, 54), width=2)
        dr.text((OX - 117, py - 9), lbl, font=F_SMB, fill=(30, 36, 44))

    # --- WALLS (CAD HATCHED DARK WALLS) ---
    W_COL = (44, 50, 58)
    # Outer top wall (Y=0..0.15)
    rect(0.0, 0.0, 20.0, 0.15, fill=W_COL)
    # Rear right wall (X=19.85..20.0)
    rect(19.85, 0.0, 20.0, 5.60, fill=W_COL)
    # Bottom right boundary wall (Y=6.85..7.0)
    rect(0.0, 6.85, 20.0, 7.0, fill=(100, 106, 114))
    # Shop walls
    rect(4.35, 0.0, 4.50, 5.20, fill=W_COL)
    rect(0.0, 5.05, 4.50, 5.20, fill=W_COL)
    # Shop front glass storefront (double blue glass line)
    rect(0.0, 0.15, 0.15, 5.05, fill=(160, 210, 228), outline=(26, 98, 120), width=2)
    # Shop side window opening
    rect(1.40, 5.05, 3.40, 5.20, fill=(160, 210, 228), outline=(26, 98, 120), width=2)

    # Service bay wall
    rect(4.50, 3.88, 5.00, 4.00, fill=W_COL)

    # 5 Rooms walls, doors (with CAD swing arcs!), windows, KM dalam & furniture outlines
    for i in range(5):
        x0 = 5.0 + i * 3.0
        x1 = x0 + 3.0
        # Left partition wall
        rect(x0, 0.15, x0 + 0.12, 4.00, fill=W_COL)
        # Corridor wall (Y=3.88..4.00)
        rect(x0, 3.88, x1, 4.00, fill=W_COL)
        # Door opening (x0+0.25 .. x0+1.10) + CAD Door Leaf & Swing Arc
        rect(x0 + 0.25, 3.86, x0 + 1.10, 4.02, fill=(242, 247, 250))
        p_hinge = pt(x0 + 0.25, 3.88)
        p_open = pt(x0 + 0.25, 3.03)
        dr.line([p_hinge, p_open], fill=(160, 82, 34), width=3)
        r_px = int(0.85 * S)
        dr.arc([p_hinge[0] - r_px, p_hinge[1] - r_px, p_hinge[0] + r_px, p_hinge[1] + r_px], 270, 360, fill=(160, 82, 34), width=2)
        # Window opening (x0+1.45 .. x0+2.65)
        rect(x0 + 1.45, 3.88, x0 + 2.65, 4.00, fill=(160, 210, 228), outline=(26, 98, 120), width=2)
        # Back boven vents
        rect(x0 + 0.35, 0.0, x0 + 1.15, 0.15, fill=(160, 210, 228), outline=(26, 98, 120), width=1)
        rect(x0 + 1.55, 0.0, x1 - 0.35, 0.15, fill=(160, 210, 228), outline=(26, 98, 120), width=1)

        # KM Dalam walls (x0+0.12..x0+1.38, y=0.15..1.65)
        rect(x0 + 1.30, 0.15, x0 + 1.38, 1.65, fill=W_COL)
        rect(x0 + 0.12, 1.57, x0 + 1.38, 1.65, fill=W_COL)
        # KM Door opening + swing
        rect(x0 + 0.65, 1.55, x0 + 1.28, 1.67, fill=(224, 238, 242))
        kh = pt(x0 + 0.65, 1.65)
        dr.line([kh, pt(x0 + 0.65, 2.28)], fill=(34, 102, 114), width=2)
        rk = int(0.63 * S)
        dr.arc([kh[0] - rk, kh[1] - rk, kh[0] + rk, kh[1] + rk], 0, 90, fill=(34, 102, 114), width=1)

        # CAD Furniture outlines (light thin architectural lines)
        # Toilet + sink
        rect(x0 + 0.20, 0.22, x0 + 0.56, 0.72, fill=(255, 255, 255), outline=(110, 120, 130), width=1)
        rect(x0 + 0.92, 0.22, x0 + 1.24, 0.54, fill=(255, 255, 255), outline=(110, 120, 130), width=1)
        # Bed (1.20 x 2.00 m)
        rect(x1 - 1.32, 0.22, x1 - 0.12, 2.22, fill=(255, 255, 255), outline=(120, 130, 140), width=2)
        rect(x1 - 1.10, 0.32, x1 - 0.34, 0.68, fill=(240, 244, 248), outline=(140, 150, 160), width=1)
        # Wardrobe + Desk
        rect(x0 + 0.14, 1.80, x0 + 0.66, 2.75, fill=(252, 244, 232), outline=(140, 110, 80), width=1)
        rect(x0 + 1.50, 3.30, x1 - 0.25, 3.84, fill=(252, 244, 232), outline=(140, 110, 80), width=1)

        # Room labels
        p_lbl = pt(x0 + 1.48, 2.55)
        dr.text((p_lbl[0] - 46, p_lbl[1] - 12), f"KAMAR {i+1}", font=F_SMB, fill=(26, 32, 40))
        dr.text((p_lbl[0] - 48, p_lbl[1] + 6), "3,0×4,0 m", font=F_XS, fill=(75, 85, 95))
        dr.text((p_lbl[0] - 32, p_lbl[1] + 22), "±0.00", font=F_XS, fill=(34, 102, 114))
        p_km = pt(x0 + 0.72, 1.05)
        dr.text((p_km[0] - 34, p_km[1] - 8), "KM DALAM", font=F_XSB, fill=(34, 102, 114))
        dr.text((p_km[0] - 28, p_km[1] + 8), "1,25×1,5", font=F_XS, fill=(75, 85, 95))

    # Shop interior CAD outlines
    rect(0.60, 0.18, 4.10, 0.66, fill=(246, 232, 210), outline=(130, 95, 55), width=2)   # Rak Sembako
    rect(3.85, 0.90, 4.32, 3.40, fill=(246, 232, 210), outline=(130, 95, 55), width=2)   # Rak ATK/HVS
    rect(1.35, 1.95, 2.85, 2.55, fill=(220, 240, 246), outline=(40, 110, 130), width=2)  # Etalase Kaca
    rect(2.40, 3.65, 3.65, 4.95, fill=(246, 232, 210), outline=(130, 95, 55), width=2)   # Meja Kasir/Print
    dr.text(pt(1.25, 1.05), "TOKO WARUNG SEMBAKO,", font=F_MD, fill=(140, 74, 24))
    dr.text(pt(1.65, 1.32), "PRINT & ATK (4,5×5,2 m)", font=F_SMB, fill=(140, 74, 24))
    dr.text(pt(1.45, 2.15), "Etalase ATK", font=F_XS, fill=(34, 102, 114))
    dr.text(pt(2.48, 4.15), "Kasir & Print", font=F_XS, fill=(110, 70, 35))
    dr.text(pt(1.80, 0.34), "Rak Sembako", font=F_XS, fill=(110, 70, 35))

    # Parking bay lines + label (X=5.0..15.0, Y=5.55..6.85)
    for k in range(9):
        px = 5.2 + k * 1.10
        dr.line([pt(px, 5.65), pt(px, 6.75)], fill=(120, 128, 138), width=2)
    dr.text(pt(7.2, 6.08), "AREA PARKIR MOTOR SAMPING BERKANOPI (8–10 MOTOR)  |  El. -0.04", font=F_SMB, fill=(55, 65, 75))
    dr.text(pt(8.5, 4.65), "KORIDOR DEPAN KAMAR (LEBAR 1,50 m)  |  El. ±0.00", font=F_SMB, fill=(60, 68, 78))
    dr.text(pt(0.75, 5.95), "GERBANG & JALUR", font=F_XSB, fill=(55, 65, 75))
    dr.text(pt(0.95, 6.18), "MASUK MOTOR", font=F_XSB, fill=(55, 65, 75))

    # Rear Compact Staircase (X=15.85..18.85, Y=6.02..6.82) + Landing (18.85..19.95)
    rect(15.85, 6.02, 18.85, 6.82, fill=(244, 224, 196), outline=(140, 82, 34), width=2)
    for s in range(1, 15):
        sx = 15.85 + s * 0.20
        dr.line([pt(sx, 6.02), pt(sx, 6.82)], fill=(140, 82, 34), width=1)
    # Up arrow on stair
    dr.line([pt(16.1, 6.42), pt(18.6, 6.42)], fill=(204, 68, 36), width=3)
    dr.polygon([pt(18.75, 6.42), pt(18.45, 6.26), pt(18.45, 6.58)], fill=(204, 68, 36))
    rect(18.85, 5.58, 19.95, 6.82, fill=(235, 228, 218), outline=(120, 90, 60), width=2)
    dr.text(pt(15.95, 5.72), "TANGGA SERVIS / SIAP L2 (0,8m)", font=F_XSB, fill=(180, 56, 28))

    # --- 12 STRUCTURAL FOOTPLAT COLUMNS (SIAP 2 LANTAI) — SOLID BLACK SQUARES ---
    col_pts = [
        (0.0, 0.0), (4.5, 0.0), (8.0, 0.0), (11.0, 0.0), (14.0, 0.0), (17.0, 0.0), (19.9, 0.0),
        (0.0, 5.12), (4.9, 5.48), (8.0, 5.48), (11.0, 5.48), (14.0, 5.48), (17.0, 5.48), (19.9, 5.48),
    ]
    for cx, cy in col_pts:
        px, py = pt(cx, cy)
        dr.rectangle([px - 9, py - 9, px + 9, py + 9], fill=(18, 22, 28), outline=(204, 68, 36), width=2)

    # --- ARCHITECTURAL DIMENSION CHAINS ---
    def dim_h(x0, x1, y_px, label, col=(34, 102, 114)):
        px0, px1 = pt(x0, 0)[0], pt(x1, 0)[0]
        dr.line([(px0, y_px), (px1, y_px)], fill=col, width=2)
        for x in (px0, px1):
            dr.line([(x, y_px - 8), (x, y_px + 8)], fill=col, width=2)
        mx = (px0 + px1) // 2
        tb = dr.textbbox((0, 0), label, font=F_XSB)
        tw = tb[2] - tb[0]
        dr.rectangle([mx - tw // 2 - 5, y_px - 18, mx + tw // 2 + 5, y_px - 1], fill=(252, 252, 250))
        dr.text((mx - tw // 2, y_px - 17), label, font=F_XSB, fill=col)

    def dim_v(y0, y1, x_px, label, col=(34, 102, 114)):
        py0, py1 = pt(0, y0)[1], pt(0, y1)[1]
        dr.line([(x_px, py0), (x_px, py1)], fill=col, width=2)
        for y in (py0, py1):
            dr.line([(x_px - 8, y), (x_px + 8, y)], fill=col, width=2)
        my = (py0 + py1) // 2
        dr.text((x_px + 10, my - 8), label, font=F_XSB, fill=col)

    # Top dimension chain (bays)
    dim_h(0.0, 4.5, OY - 44, "4,50 m (Toko)")
    dim_h(4.5, 5.0, OY - 44, "0,5")
    for i in range(5):
        dim_h(5.0 + i * 3.0, 8.0 + i * 3.0, OY - 44, "3,00 m")
    # Overall top length
    dim_h(0.0, 20.0, OY - 76, "PANJANG TOTAL BANGUNAN = 20,00 m", col=(26, 32, 40))

    # Right dimension chain (width)
    rx = OX + int(20.0 * S) + 42
    dim_v(0.0, 4.0, rx, "4,00 m (Kamar)")
    dim_v(4.0, 5.5, rx, "1,50 m (Koridor)")
    dim_v(5.5, 7.0, rx, "1,50 m (Parkir)")
    dim_v(0.0, 7.0, rx + 120, "TOTAL 7,00 m", col=(26, 32, 40))

    # Street label on left
    dr.text((OX - 180, OY + 220), "JALAN", font=F_LG, fill=(120, 126, 134))
    dr.text((OX - 180, OY + 252), "DEPAN", font=F_LG, fill=(120, 126, 134))
    dr.text((OX - 180, OY + 286), "(Akses Masuk)", font=F_SM, fill=(140, 146, 154))

    # --- BOTTOM ARCHITECTURAL LEGEND & TITLE BLOCK ---
    ly = 1090
    dr.line([(48, ly), (W - 48, ly)], fill=(40, 46, 54), width=2)
    dr.text((56, ly + 16), "LEGENDA & SPESIFIKASI STRUKTUR DENAH:", font=F_MD, fill=(26, 32, 40))

    # Legend items
    dr.rectangle([56, ly + 52, 74, ly + 70], fill=(18, 22, 28), outline=(204, 68, 36), width=2)
    dr.text((86, ly + 51), "Kolom Struktur 20×20 cm + Footplat Siap 2 Lantai (Besi Ø12 Ulir SNI)", font=F_SM, fill=(40, 46, 54))
    dr.rectangle([56, ly + 84, 96, ly + 96], fill=W_COL)
    dr.text((108, ly + 80), "Dinding Bata Ringan Hebel 10 cm + Plester Aci (Luar 15 cm, Sekat 12 cm)", font=F_SM, fill=(40, 46, 54))
    dr.rectangle([56, ly + 114, 96, ly + 126], fill=(160, 210, 228), outline=(26, 98, 120), width=2)
    dr.text((108, ly + 110), "Bukaan Kaca Aluminium Hitam (Toko 8 mm, Jendela Kamar 5 mm, Boven Kaca Es 5 mm)", font=F_SM, fill=(40, 46, 54))
    dr.text((56, ly + 146), "Elevasi Lantai:  Kamar & Toko = ±0.00  |  KM Dalam = -0.02  |  Koridor = ±0.00  |  Area Parkir Motor = -0.04  |  Tinggi Plafon Bersih = +2.90 m", font=F_SMB, fill=(34, 102, 114))

    # Right summary box
    dr.rounded_rectangle([1480, ly + 20, W - 52, H - 48], radius=8, fill=(244, 242, 236), outline=(186, 122, 54), width=2)
    dr.text((1504, ly + 34), "RINGKASAN LUAS & TARGET BUDGET VERSI 2", font=F_MD, fill=(26, 32, 40))
    dr.text((1504, ly + 66), "• Luas Lahan: 140,0 m²  |  Luas Terbangun L1: 108,7 m²  |  Parkir Paving: 31,3 m²", font=F_SM, fill=(40, 46, 54))
    dr.text((1504, ly + 94), "• Jumlah Unit: 5 Kamar Kos (3×4 m + KM Dalam) + 1 Toko Warung/Print/ATK", font=F_SM, fill=(40, 46, 54))
    dr.text((1504, ly + 122), "• Total Estimasi Biaya: Rp 275.235.000  (Material Rp 199,64 jt + Upah Rp 75,60 jt)", font=F_SMB, fill=(180, 56, 28))
    dr.text((1504, ly + 150), "• Durasi Konstruksi: 12 Minggu (~3 Bulan)  |  Cadangan dari 300 jt: Rp 24,76 jt", font=F_SMB, fill=(34, 102, 114))

    out = os.path.join(R_V2, "Denah_Arsitektur_2D_Kos_V2.png")
    img.save(out, quality=95)
    print(f"[saved] {out}")
    return out


# =============================================================================
# 2. 12-WEEK CONSTRUCTION PHASES, CASHFLOW & LABOR SCHEDULE (GANTT + CSV)
# =============================================================================
# Exact reconciliation with verified totals: Material = Rp 199.635.000, Upah = Rp 75.600.000, Total = Rp 275.235.000
PHASES = [
    # (No, Nama Tahap, W_start, W_end, Pekerja, Material_Rp, Upah_Rp, Fokus_Checklist)
    (1, "Tahap 1: Persiapan, Galian & Pondasi Siap 2 Lt", 1, 2, "1 Mandor, 2 Tukang Batu, 3 Kenek (6 org)",
     22_840_000, 11_500_000, "Bowplank siku 20×7m, galian 12 footplat 80×80, batu kali & sloof Ø12"),
    (2, "Tahap 2: Struktur Kolom, Ring Balok & Dak Toren", 3, 4, "1 Mandor, 2 Tukang Besi/Batu, 3 Kenek (6 org)",
     22_840_000, 11_500_000, "Cor 12 kolom 20×20, ring balok, stek besi siap L2 & dak toren belakang"),
    (3, "Tahap 3: Pasang Bata Ringan, Roster & Plester", 5, 6, "1 Mandor, 3 Tukang Batu, 3 Kenek (7 org)",
     22_243_000, 13_600_000, "Hebel 26 m³ (5 kamar, 5 KM, toko, parapet), roster pagar, plester 2 sisi"),
    (4, "Tahap 4: Atap Baja Ringan, Kanopi & Tangga", 7, 8, "Subkon Baja Ringan (3) + Tukang Las (2) + 2 Kenek",
     28_860_000, 10_500_000, "Rangka C75 + spandek pasir, talang, kanopi parkir hollow, tangga belakang"),
    (5, "Tahap 5: Plumbing, Instalasi Listrik & Plafon", 8, 9, "2 Tukang MEP (Listrik/Pipa) + 2 Tukang Gypsum",
     42_851_000, 9_500_000, "Pipa air bersih/kotor, septic tank, toren, kabel NYM, conduit, plafon gypsum"),
    (6, "Tahap 6: Keramik Lantai/KM, Pintu, Jendela & Kaca", 10, 11, "2 Tukang Keramik + Subkon Aluminium/Kaca (2) + 2 Kenek",
     51_631_000, 11_500_000, "Keramik kamar/toko/5 KM, paving parkir, pasang 5 pintu/jendela & kaca toko"),
    (7, "Tahap 7: Pengecatan, Lampu, Token PLN & Kartu Hotel", 11, 12, "2 Tukang Cat + 1 Teknisi Listrik + 1 Kenek (4 org)",
     8_370_000, 7_500_000, "Sealer + cat interior/eksterior, waterproofing dak, lampu LED, 6 token PLN & 5 kartu hotel"),
]


def draw_gantt_cashflow():
    W, H = 2000, 1250
    img = Image.new("RGB", (W, H), (248, 247, 244))
    dr = ImageDraw.Draw(img)

    # Header
    dr.rectangle([0, 0, W, 96], fill=(26, 32, 40))
    dr.rectangle([0, 90, W, 96], fill=(186, 122, 54))
    dr.text((40, 16), "MANAJEMEN WAKTU, PEKERJA & CASHFLOW — KOS-KOSAN VERSI 2 (12 MINGGU / 3 BULAN)", font=F_XL, fill=(255, 255, 255))
    dr.text((40, 58), "Total Material Rp 199,64 Jt  +  Upah Borongan Rp 75,60 Jt  =  Grand Total Rp 275,24 Jt  (Sisa Cadangan Rp 24,76 Jt dari Budget Rp 300 Jt)", font=F_SM, fill=(215, 210, 200))

    # --- TOP PANEL: 12-WEEK GANTT CHART + COST PER PHASE ---
    gx0, gy0 = 40, 122
    name_w = 470
    wk_w = 62
    cost_x = gx0 + name_w + 12 * wk_w + 14

    dr.rounded_rectangle([gx0, gy0, W - 40, 710], radius=10, fill=(255, 255, 255), outline=(210, 206, 198), width=2)
    dr.rectangle([gx0, gy0, W - 40, gy0 + 44], fill=(34, 102, 114))
    dr.text((gx0 + 16, gy0 + 12), "TAHAP PEKERJAAN & KOMPOSISI PEKERJA", font=F_MD, fill=(255, 255, 255))
    for w in range(1, 13):
        wx = gx0 + name_w + (w - 1) * wk_w
        dr.text((wx + 16, gy0 + 12), f"M{w}", font=F_SMB, fill=(255, 255, 255))
    dr.text((cost_x, gy0 + 12), "MATERIAL", font=F_SMB, fill=(255, 255, 255))
    dr.text((cost_x + 150, gy0 + 12), "UPAH", font=F_SMB, fill=(255, 255, 255))
    dr.text((cost_x + 285, gy0 + 12), "TOTAL TAHAP", font=F_SMB, fill=(255, 230, 160))
    dr.text((cost_x + 455, gy0 + 12), "KUMULATIF", font=F_SMB, fill=(255, 255, 255))

    bar_colors = [
        (46, 114, 158), (34, 102, 114), (186, 122, 54),
        (204, 88, 46), (112, 84, 156), (48, 136, 92), (54, 66, 82)
    ]

    cum = 0
    row_h = 74
    for idx, (no, title, ws, we, workers, mat, upah, note) in enumerate(PHASES):
        ry = gy0 + 50 + idx * row_h
        if idx % 2 == 1:
            dr.rectangle([gx0 + 2, ry, W - 42, ry + row_h], fill=(247, 246, 242))
        # Vertical week grid
        for w in range(13):
            wx = gx0 + name_w + w * wk_w
            dr.line([(wx, gy0 + 44), (wx, gy0 + 50 + 7 * row_h)], fill=(230, 228, 222), width=1)

        tot = mat + upah
        cum += tot
        dr.text((gx0 + 14, ry + 10), title, font=F_SMB, fill=(26, 32, 40))
        dr.text((gx0 + 14, ry + 34), f"Pekerja: {workers}", font=F_XS, fill=(85, 92, 102))

        # Gantt bar
        bx0 = gx0 + name_w + (ws - 1) * wk_w + 5
        bx1 = gx0 + name_w + we * wk_w - 5
        dr.rounded_rectangle([bx0, ry + 16, bx1, ry + 54], radius=7, fill=bar_colors[idx])
        dur = we - ws + 1
        dr.text((bx0 + 10, ry + 26), f"M{ws}–M{we} ({dur} mg)", font=F_XSB, fill=(255, 255, 255))

        # Costs
        dr.text((cost_x, ry + 24), rp(mat), font=F_SM, fill=(40, 46, 54))
        dr.text((cost_x + 150, ry + 24), rp(upah), font=F_SM, fill=(40, 46, 54))
        dr.text((cost_x + 285, ry + 24), rp(tot), font=F_SMB, fill=(192, 58, 32))
        dr.text((cost_x + 455, ry + 24), rp(cum), font=F_SMB, fill=(34, 102, 114))

    # --- BOTTOM PANEL: CASHFLOW BAR CHART + CUMULATIVE S-CURVE ---
    cy0, cy1 = 738, 1210
    dr.rounded_rectangle([40, cy0, W - 40, cy1], radius=10, fill=(255, 255, 255), outline=(210, 206, 198), width=2)
    dr.text((64, cy0 + 16), "GRAFIK ARUS KAS (CASHFLOW PER TAHAP & KUMULATIF KURVA-S) — SIAPKAN DANA SEBELUM TIAP TAHAP MULAI", font=F_MD, fill=(26, 32, 40))

    # Chart area
    ch_x0, ch_y0, ch_x1, ch_y1 = 140, cy0 + 68, W - 120, cy1 - 68
    dr.line([(ch_x0, ch_y1), (ch_x1, ch_y1)], fill=(80, 86, 94), width=2)
    dr.line([(ch_x0, ch_y0), (ch_x0, ch_y1)], fill=(80, 86, 94), width=2)

    # Y-axis horizontal guide lines (0 .. 300 jt)
    for m_jt in (0, 50, 100, 150, 200, 250, 300):
        yy = int(ch_y1 - (m_jt / 300.0) * (ch_y1 - ch_y0))
        dr.line([(ch_x0, yy), (ch_x1, yy)], fill=(232, 230, 225), width=1)
        dr.text((54, yy - 8), f"Rp {m_jt} jt", font=F_XS, fill=(95, 102, 112))

    # Plot phase bars (height scaled to 300 jt max) and cumulative S-curve
    step_w = (ch_x1 - ch_x0) // len(PHASES)
    s_pts = []
    cum = 0
    for idx, (no, title, ws, we, workers, mat, upah, note) in enumerate(PHASES):
        tot = mat + upah
        cum += tot
        mx = ch_x0 + idx * step_w + step_w // 2
        # Bar for phase cost
        bh = int((tot / 300_000_000.0) * (ch_y1 - ch_y0))
        dr.rounded_rectangle([mx - 58, ch_y1 - bh, mx + 58, ch_y1], radius=5, fill=bar_colors[idx])
        dr.text((mx - 42, ch_y1 - bh - 20), f"{tot/1e6:.1f} jt", font=F_XSB, fill=bar_colors[idx])
        dr.text((mx - 46, ch_y1 + 10), f"Tahap {no}", font=F_SMB, fill=(30, 36, 44))
        dr.text((mx - 46, ch_y1 + 28), f"(M{ws}–M{we})", font=F_XS, fill=(95, 102, 112))
        # S-curve point
        sy = int(ch_y1 - (cum / 300_000_000.0) * (ch_y1 - ch_y0))
        s_pts.append((mx, sy, cum))

    # Draw cumulative S-curve
    for i in range(len(s_pts) - 1):
        dr.line([s_pts[i][:2], s_pts[i + 1][:2]], fill=(204, 54, 36), width=4)
    for mx, sy, cval in s_pts:
        dr.ellipse([mx - 7, sy - 7, mx + 7, sy + 7], fill=(204, 54, 36), outline=(255, 255, 255), width=2)
        dr.text((mx - 34, sy - 26), f"{cval/1e6:.1f} jt", font=F_XSB, fill=(180, 42, 26))

    # Budget ceiling line at 300 jt
    y300 = int(ch_y1 - (300.0 / 300.0) * (ch_y1 - ch_y0))
    for dx in range(ch_x0, ch_x1, 18):
        dr.line([(dx, y300), (min(dx + 10, ch_x1), y300)], fill=(34, 130, 74), width=2)
    dr.text((ch_x0 + 18, y300 + 6), "Batas Budget Rp 300 Jt (Sisa Cadangan Rp 24,76 Jt)", font=F_XSB, fill=(34, 130, 74))

    out = os.path.join(R_V2, "Gantt_Cashflow_Kos_V2.png")
    img.save(out, quality=95)
    print(f"[saved] {out}")
    return out


def export_csv():
    csv_path = os.path.join(PROJ, "Jadwal_Cashflow_Pekerja_V2.csv")
    cum = 0
    with open(csv_path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["Tahap", "Uraian Pekerjaan", "Minggu Mulai", "Minggu Selesai", "Durasi (Minggu)", "Kebutuhan Pekerja", "Biaya Material (Rp)", "Biaya Upah (Rp)", "Total Tahap (Rp)", "Cashflow Kumulatif (Rp)", "Checklist Pengawasan Kualitas"])
        for no, title, ws, we, workers, mat, upah, note in PHASES:
            tot = mat + upah
            cum += tot
            w.writerow([f"Tahap {no}", title, f"M{ws}", f"M{we}", we - ws + 1, workers, mat, upah, tot, cum, note])
        t_mat = sum(p[5] for p in PHASES)
        t_upah = sum(p[6] for p in PHASES)
        w.writerow(["TOTAL", "Total Konstruksi (12 Minggu)", "M1", "M12", 12, "Puncak 6–7 orang", t_mat, t_upah, t_mat + t_upah, t_mat + t_upah, "Sisa cadangan Rp 24.765.000 dari budget Rp 300 Jt"])
    print(f"[saved] {csv_path} (Total Material={rp(t_mat)}, Upah={rp(t_upah)}, Grand={rp(t_mat+t_upah)})")


if __name__ == "__main__":
    draw_2d_floor_plan()
    draw_gantt_cashflow()
    export_csv()
