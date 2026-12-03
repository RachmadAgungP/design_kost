"""
Generator Denah Arsitektur 2D Revisi (2 Kios Depan: Kios 1 Warung/Print/ATK + Kios 2 Laundry/Makanan Take-Away)
Proyek: Kos-Kosan Minimalis Modern 20,00 m x 7,00 m (Versi 2 — 1 Lantai Siap Tumbuh)

Output:
  renders_v2/Denah_Arsitektur_2D_Kos_V2_2Kios.png (2400 x 1400 px)
"""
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


def draw_2d_plan_2kios():
    W, H = 2400, 1400
    img = Image.new("RGB", (W, H), (252, 252, 250))
    dr = ImageDraw.Draw(img)

    S = 92.0
    OX, OY = 210, 320

    def pt(x, y):
        return (int(OX + x * S), int(OY + y * S))

    def rect(x0, y0, x1, y1, fill=None, outline=None, width=1):
        p0, p1 = pt(x0, y0), pt(x1, y1)
        dr.rectangle([min(p0[0], p1[0]), min(p0[1], p1[1]), max(p0[0], p1[0]), max(p0[1], p1[1])], fill=fill, outline=outline, width=width)

    # Outer border & header
    dr.rectangle([24, 24, W - 24, H - 24], outline=(30, 36, 44), width=3)
    dr.rectangle([24, 24, W - 24, 108], fill=(26, 32, 40))
    dr.rectangle([24, 102, W - 24, 108], fill=(186, 122, 54))
    dr.text((52, 38), "DENAH ARSITEKTUR 2D (REVISI 2 KIOS) — KOS-KOSAN 20,00 m × 7,00 m (VERSI 2)", font=F_XL, fill=(255, 255, 255))
    dr.text((52, 78), "Skala Visual 1 : 100  •  Kios 1: Warung/Print/ATK (2,6×4,5 m)  +  Kios 2: Laundry / Kuliner Take-Away (2,5×4,5 m)  +  5 Kamar Kos (3×4 m + KM Dalam)", font=F_SM, fill=(210, 206, 198))

    # Zone fills
    rect(0.0, 0.0, 4.5, 2.60, fill=(255, 247, 230))     # Kios 1: Warung/Print/ATK
    rect(0.0, 2.60, 4.5, 5.20, fill=(232, 246, 242))    # Kios 2: Laundry / Makanan
    rect(4.5, 0.0, 5.0, 4.0, fill=(235, 235, 232))      # Service niche
    for i in range(5):
        rx0 = 5.0 + i * 3.0
        rect(rx0, 0.0, rx0 + 3.0, 4.0, fill=(242, 247, 250))
        rect(rx0 + 0.12, 0.15, rx0 + 1.38, 1.65, fill=(224, 238, 242))
    rect(4.5, 4.0, 20.0, 5.5, fill=(245, 243, 238))     # Koridor
    rect(0.0, 5.5, 20.0, 7.0, fill=(232, 235, 238))     # Parkir Motor
    rect(0.0, 5.2, 4.5, 5.5, fill=(232, 235, 238))

    # Gridlines (As Bangunan)
    x_grids = [("1", 0.0), ("2", 4.5), ("3", 5.0), ("4", 8.0), ("5", 11.0), ("6", 14.0), ("7", 17.0), ("8", 20.0)]
    y_grids = [("A", 0.0), ("A1", 2.60), ("B", 4.0), ("C", 5.5), ("D", 7.0)]

    for lbl, gx in x_grids:
        px = pt(gx, 0)[0]
        for dy in range(OY - 95, OY + int(7.0 * S) + 85, 16):
            dr.line([(px, dy), (px, min(dy + 8, OY + int(7.0 * S) + 85))], fill=(180, 186, 194), width=1)
        dr.ellipse([px - 16, OY - 128, px + 16, OY - 96], fill=(255, 255, 255), outline=(40, 46, 54), width=2)
        dr.text((px - 5, OY - 121), lbl, font=F_SMB, fill=(30, 36, 44))

    for lbl, gy in y_grids:
        py = pt(0, gy)[1]
        for dx in range(OX - 95, OX + int(20.0 * S) + 75, 16):
            dr.line([(dx, py), (min(dx + 8, OX + int(20.0 * S) + 75), py)], fill=(180, 186, 194), width=1)
        dr.ellipse([OX - 128, py - 16, OX - 96, py + 16], fill=(255, 255, 255), outline=(40, 46, 54), width=2)
        dr.text((OX - (120 if len(lbl) > 1 else 117), py - 9), lbl, font=F_XSB if len(lbl) > 1 else F_SMB, fill=(30, 36, 44))

    # --- WALLS ---
    W_COL = (44, 50, 58)
    rect(0.0, 0.0, 20.0, 0.15, fill=W_COL)
    rect(19.85, 0.0, 20.0, 5.60, fill=W_COL)
    rect(0.0, 6.85, 20.0, 7.0, fill=(100, 106, 114))
    rect(4.35, 0.0, 4.50, 5.20, fill=W_COL)
    rect(0.0, 5.05, 4.50, 5.20, fill=W_COL)
    rect(4.50, 3.88, 5.00, 4.00, fill=W_COL)

    # NEW FULL-HEIGHT PARTITION WALL BETWEEN KIOS 1 & KIOS 2 (Y = 2.54..2.66, Hebel 10cm + plester)
    rect(0.0, 2.54, 4.50, 2.66, fill=(192, 58, 32))  # Highlighted in architectural terracotta so partition is crystal clear!

    # Front Storefronts for BOTH Kiosks (separate glass doors + showcase windows!)
    # Kios 1 front (Y=0.15..2.54): Showcase glass (0.15..1.65) + Door (1.65..2.50)
    rect(0.0, 0.15, 0.15, 1.65, fill=(160, 210, 228), outline=(26, 98, 120), width=2)
    rect(0.0, 1.65, 0.15, 2.50, fill=(255, 247, 230))
    d1h = pt(0.15, 2.50)
    dr.line([d1h, pt(0.95, 2.50)], fill=(160, 82, 34), width=3)
    r1 = int(0.80 * S)
    dr.arc([d1h[0] - r1, d1h[1] - r1, d1h[0] + r1, d1h[1] + r1], 270, 360, fill=(160, 82, 34), width=2)

    # Kios 2 front (Y=2.66..5.05): Door (2.72..3.57) + Counter/Showcase Glass (3.57..5.05)
    rect(0.0, 3.57, 0.15, 5.05, fill=(160, 210, 228), outline=(26, 98, 120), width=2)
    rect(0.0, 2.72, 0.15, 3.57, fill=(232, 246, 242))
    d2h = pt(0.15, 2.72)
    dr.line([d2h, pt(0.95, 2.72)], fill=(34, 102, 114), width=3)
    dr.arc([d2h[0] - r1, d2h[1] - r1, d2h[0] + r1, d2h[1] + r1], 0, 90, fill=(34, 102, 114), width=2)
    # Side service window on Kios 2 facing motorbike lane
    rect(1.50, 5.05, 3.30, 5.20, fill=(160, 210, 228), outline=(26, 98, 120), width=2)

    # --- KIOS 1 INTERIOR (Warung Sembako, Print & ATK: 2,60m x 4,50m = 11,7 m2) ---
    rect(0.45, 0.18, 3.70, 0.62, fill=(246, 230, 206), outline=(130, 90, 48), width=2)   # Rak Sembako (0,44m)
    rect(3.85, 0.20, 4.32, 2.48, fill=(246, 230, 206), outline=(130, 90, 48), width=2)   # Rak Kertas HVS & ATK
    rect(1.30, 1.92, 3.55, 2.48, fill=(224, 240, 246), outline=(40, 110, 130), width=2)  # Meja Kasir + Printer + Etalase ATK
    dr.text(pt(0.75, 0.92), "KIOS 1: WARUNG, PRINT & ATK", font=F_SMB, fill=(150, 74, 20))
    dr.text(pt(1.25, 1.18), "2,60 × 4,50 m (11,7 m²)", font=F_XS, fill=(100, 68, 38))
    dr.text(pt(1.50, 0.30), "Rak Sembako (4-5 susun)", font=F_XS, fill=(110, 70, 35))
    dr.text(pt(1.55, 2.10), "Kasir + PC/Print + Etalase ATK", font=F_XS, fill=(34, 102, 114))

    # --- KIOS 2 INTERIOR (Laundry Kiloan / Kuliner Take-Away: 2,54m x 4,50m = 11,4 m2) ---
    # Rear 3 stacked washer/dryer units (or kitchen stove + sink/grease trap)
    for mi, my in enumerate((2.82, 3.56, 4.30)):
        rect(3.62, my, 4.30, my + 0.66, fill=(255, 255, 255), outline=(34, 102, 114), width=2)
        dr.ellipse([pt(3.75, my + 0.14)[0], pt(3.75, my + 0.14)[1], pt(4.15, my + 0.52)[0], pt(4.15, my + 0.52)[1]], outline=(34, 102, 114), width=2)
    # Side folding/ironing table or food prep counter
    rect(1.35, 4.42, 3.45, 5.00, fill=(246, 236, 218), outline=(120, 95, 60), width=2)
    # Front weigh/take-away counter
    rect(0.45, 3.70, 1.15, 4.98, fill=(224, 240, 246), outline=(34, 102, 114), width=2)
    dr.text(pt(1.10, 3.05), "KIOS 2: LAUNDRY / KULINER", font=F_SMB, fill=(24, 96, 86))
    dr.text(pt(1.25, 3.30), "2,54 × 4,50 m (11,4 m²)", font=F_XS, fill=(50, 95, 88))
    dr.text(pt(1.48, 4.62), "Meja Setrika / Prep & Rak", font=F_XS, fill=(100, 76, 45))
    dr.text(pt(3.05, 3.82), "3× Mesin Cuci+Dryer", font=F_XS, fill=(24, 96, 86))
    dr.text(pt(3.05, 4.02), "(atau Dapur+GreaseTrap)", font=F_XS, fill=(90, 100, 105))

    # --- 5 KOS ROOMS (3,0 x 4,0 m + KM Dalam) ---
    for i in range(5):
        x0 = 5.0 + i * 3.0
        x1 = x0 + 3.0
        rect(x0, 0.15, x0 + 0.12, 4.00, fill=W_COL)
        rect(x0, 3.88, x1, 4.00, fill=W_COL)
        rect(x0 + 0.25, 3.86, x0 + 1.10, 4.02, fill=(242, 247, 250))
        p_hinge = pt(x0 + 0.25, 3.88)
        dr.line([p_hinge, pt(x0 + 0.25, 3.03)], fill=(160, 82, 34), width=3)
        r_px = int(0.85 * S)
        dr.arc([p_hinge[0] - r_px, p_hinge[1] - r_px, p_hinge[0] + r_px, p_hinge[1] + r_px], 270, 360, fill=(160, 82, 34), width=2)
        rect(x0 + 1.45, 3.88, x0 + 2.65, 4.00, fill=(160, 210, 228), outline=(26, 98, 120), width=2)
        rect(x0 + 0.35, 0.0, x0 + 1.15, 0.15, fill=(160, 210, 228), outline=(26, 98, 120), width=1)
        rect(x0 + 1.55, 0.0, x1 - 0.35, 0.15, fill=(160, 210, 228), outline=(26, 98, 120), width=1)

        rect(x0 + 1.30, 0.15, x0 + 1.38, 1.65, fill=W_COL)
        rect(x0 + 0.12, 1.57, x0 + 1.38, 1.65, fill=W_COL)
        rect(x0 + 0.65, 1.55, x0 + 1.28, 1.67, fill=(224, 238, 242))
        kh = pt(x0 + 0.65, 1.65)
        dr.line([kh, pt(x0 + 0.65, 2.28)], fill=(34, 102, 114), width=2)
        rk = int(0.63 * S)
        dr.arc([kh[0] - rk, kh[1] - rk, kh[0] + rk, kh[1] + rk], 0, 90, fill=(34, 102, 114), width=1)

        rect(x0 + 0.20, 0.22, x0 + 0.56, 0.72, fill=(255, 255, 255), outline=(110, 120, 130), width=1)
        rect(x0 + 0.92, 0.22, x0 + 1.24, 0.54, fill=(255, 255, 255), outline=(110, 120, 130), width=1)
        rect(x1 - 1.32, 0.22, x1 - 0.12, 2.22, fill=(255, 255, 255), outline=(120, 130, 140), width=2)
        rect(x1 - 1.10, 0.32, x1 - 0.34, 0.68, fill=(240, 244, 248), outline=(140, 150, 160), width=1)
        rect(x0 + 0.14, 1.80, x0 + 0.66, 2.75, fill=(252, 244, 232), outline=(140, 110, 80), width=1)
        rect(x0 + 1.50, 3.30, x1 - 0.25, 3.84, fill=(252, 244, 232), outline=(140, 110, 80), width=1)

        p_lbl = pt(x0 + 1.48, 2.55)
        dr.text((p_lbl[0] - 46, p_lbl[1] - 12), f"KAMAR {i+1}", font=F_SMB, fill=(26, 32, 40))
        dr.text((p_lbl[0] - 48, p_lbl[1] + 6), "3,0×4,0 m", font=F_XS, fill=(75, 85, 95))
        dr.text((p_lbl[0] - 32, p_lbl[1] + 22), "±0.00", font=F_XS, fill=(34, 102, 114))
        p_km = pt(x0 + 0.72, 1.05)
        dr.text((p_km[0] - 34, p_km[1] - 8), "KM DALAM", font=F_XSB, fill=(34, 102, 114))
        dr.text((p_km[0] - 28, p_km[1] + 8), "1,25×1,5", font=F_XS, fill=(75, 85, 95))

    # Parking + Corridor + Rear Stair
    for k in range(9):
        px = 5.2 + k * 1.10
        dr.line([pt(px, 5.65), pt(px, 6.75)], fill=(120, 128, 138), width=2)
    dr.text(pt(7.2, 6.08), "AREA PARKIR MOTOR SAMPING BERKANOPI (8–10 MOTOR)  |  El. -0.04", font=F_SMB, fill=(55, 65, 75))
    dr.text(pt(8.5, 4.65), "KORIDOR DEPAN KAMAR (LEBAR 1,50 m)  |  El. ±0.00", font=F_SMB, fill=(60, 68, 78))
    dr.text(pt(0.75, 5.95), "GERBANG & JALUR", font=F_XSB, fill=(55, 65, 75))
    dr.text(pt(0.95, 6.18), "MASUK MOTOR", font=F_XSB, fill=(55, 65, 75))

    rect(15.85, 6.02, 18.85, 6.82, fill=(244, 224, 196), outline=(140, 82, 34), width=2)
    for s in range(1, 15):
        sx = 15.85 + s * 0.20
        dr.line([pt(sx, 6.02), pt(sx, 6.82)], fill=(140, 82, 34), width=1)
    dr.line([pt(16.1, 6.42), pt(18.6, 6.42)], fill=(204, 68, 36), width=3)
    dr.polygon([pt(18.75, 6.42), pt(18.45, 6.26), pt(18.45, 6.58)], fill=(204, 68, 36))
    rect(18.85, 5.58, 19.95, 6.82, fill=(235, 228, 218), outline=(120, 90, 60), width=2)
    dr.text(pt(15.95, 5.72), "TANGGA SERVIS / SIAP L2 (0,8m)", font=F_XSB, fill=(180, 56, 28))

    # Structural Columns
    col_pts = [
        (0.0, 0.0), (4.5, 0.0), (8.0, 0.0), (11.0, 0.0), (14.0, 0.0), (17.0, 0.0), (19.9, 0.0),
        (0.0, 5.12), (4.9, 5.48), (8.0, 5.48), (11.0, 5.48), (14.0, 5.48), (17.0, 5.48), (19.9, 5.48),
    ]
    for cx, cy in col_pts:
        px, py = pt(cx, cy)
        dr.rectangle([px - 9, py - 9, px + 9, py + 9], fill=(18, 22, 28), outline=(204, 68, 36), width=2)

    # Dimension chains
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

    def dim_v(y0, y1, x_px, label, col=(34, 102, 114), side="right"):
        py0, py1 = pt(0, y0)[1], pt(0, y1)[1]
        dr.line([(x_px, py0), (x_px, py1)], fill=col, width=2)
        for y in (py0, py1):
            dr.line([(x_px - 8, y), (x_px + 8, y)], fill=col, width=2)
        my = (py0 + py1) // 2
        tx = x_px + 10 if side == "right" else x_px - 115
        dr.text((tx, my - 8), label, font=F_XSB, fill=col)

    dim_h(0.0, 4.5, OY - 44, "4,50 m (2 Kios)")
    dim_h(4.5, 5.0, OY - 44, "0,5")
    for i in range(5):
        dim_h(5.0 + i * 3.0, 8.0 + i * 3.0, OY - 44, "3,00 m")
    dim_h(0.0, 20.0, OY - 76, "PANJANG TOTAL BANGUNAN = 20,00 m", col=(26, 32, 40))

    # Left vertical dimension chain showing exact 2-kiosk split!
    lx = OX - 52
    dim_v(0.0, 2.60, lx, "2,60 m\nKios 1", col=(180, 74, 24), side="left")
    dim_v(2.60, 5.20, lx, "2,60 m\nKios 2", col=(24, 110, 96), side="left")
    dim_v(5.20, 7.00, lx, "1,80 m\nMotor", col=(75, 85, 95), side="left")

    # Right vertical dimension chain
    rx = OX + int(20.0 * S) + 40
    dim_v(0.0, 4.0, rx, "4,00 m (Kamar)")
    dim_v(4.0, 5.5, rx, "1,50 m (Koridor)")
    dim_v(5.5, 7.0, rx, "1,50 m (Parkir)")
    dim_v(0.0, 7.0, rx + 128, "TOTAL 7,00 m", col=(26, 32, 40))

    # Bottom legend & technical notes for 2 kiosks
    ly = 1090
    dr.line([(48, ly), (W - 48, ly)], fill=(40, 46, 54), width=2)
    dr.text((56, ly + 16), "CATATAN TEKNIS REVISI 2 KIOS (SEKAT PENUH):", font=F_MD, fill=(26, 32, 40))
    dr.rectangle([56, ly + 52, 96, ly + 64], fill=(192, 58, 32))
    dr.text((108, ly + 48), "Sekat Pemisah Kios 1 & Kios 2: Bata Ringan Hebel 10 cm + Plester Aci RAPAT SAMPAI PLAFON (kedap bau & suara)", font=F_SMB, fill=(180, 54, 28))
    dr.text((56, ly + 82), "• Kios 1 (Warung/Print/ATK — 11,7 m²): Pintu kaca sendiri, rak sembako kiri, rak HVS belakang, kasir & printer kanan (lorong 1,35 m).", font=F_SM, fill=(40, 46, 54))
    dr.text((56, ly + 110), "• Kios 2 (Laundry / Kuliner Take-Away — 11,4 m²): Siapkan pipa buang 2\"–3\" + floor drain + exhaust fan (+ grease trap bila untuk makanan).", font=F_SM, fill=(40, 46, 54))
    dr.text((56, ly + 138), "• Tambahan Biaya Sekat, Pintu & Utilitas Kios 2: ~Rp 5–7 Juta (masih aman masuk cadangan Rp 24,76 Jt dari total budget Rp 300 Juta).", font=F_SMB, fill=(34, 102, 114))

    dr.rounded_rectangle([1560, ly + 20, W - 52, H - 48], radius=8, fill=(244, 242, 236), outline=(186, 122, 54), width=2)
    dr.text((1584, ly + 36), "POTENSI TAMBAHAN INCOME (2 KIOS)", font=F_MD, fill=(26, 32, 40))
    dr.text((1584, ly + 68), "• Kios 1 (Warung/Print): Dikelola sendiri", font=F_SM, fill=(40, 46, 54))
    dr.text((1584, ly + 96), "• Kios 2 (Laundry/Kuliner): Kelola sendiri atau", font=F_SM, fill=(40, 46, 54))
    dr.text((1584, ly + 118), "  disewakan ~Rp 12–18 Jt / tahun!", font=F_SMB, fill=(180, 56, 28))
    dr.text((1584, ly + 148), "• Estimasi Balik Modal: ~2,5 – 3,2 Tahun", font=F_SMB, fill=(34, 102, 114))

    out = os.path.join(R_V2, "Denah_Arsitektur_2D_Kos_V2_2Kios.png")
    img.save(out, quality=95)
    print(f"[saved] {out}")
    return out


if __name__ == "__main__":
    draw_2d_plan_2kios()
