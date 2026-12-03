"""
Generator Buku Infografis Material & Spesifikasi Teknis (6 Halaman A4 Landscape + 1 PDF)
Proyek: Kos-Kosan Minimalis Modern 20m x 7m — Versi 2 (1 Lantai Siap Tumbuh, Budget ~300 Jt)

Menghasilkan 6 file PNG resolusi tinggi (1920 x 1358 px) + 1 file PDF gabungan siap cetak:
  01_Infografis_Fasad_Depan.png
  02_Infografis_Denah_Ukuran_Listrik.png
  03_Infografis_Struktur_Atap_Baja.png
  04_Infografis_Interior_Kamar_KM.png
  05_Infografis_Interior_Warung.png
  06_Infografis_Ringkasan_Material_Lampu.png
  Buku_Spesifikasi_Material_Kos_V2.pdf
"""
import math
import os
import textwrap
from PIL import Image, ImageDraw, ImageFont

PROJ_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R_V2 = os.path.join(PROJ_DIR, "renders_v2")
R_LENGKAP = os.path.join(R_V2, "lengkap")
OUT_DIR = os.path.join(R_V2, "infografis")
os.makedirs(OUT_DIR, exist_ok=True)

W, H = 1920, 1358  # A4 Landscape proportion

# Architectural Palette
C_BG = (248, 247, 244)         # Warm paper white
C_DARK = (26, 32, 40)          # Deep charcoal header
C_ACCENT = (186, 122, 54)      # Warm teak gold
C_TEAL = (34, 102, 114)        # Architectural slate teal
C_TEXT = (32, 36, 42)          # Dark text
C_MUTED = (95, 102, 112)       # Secondary text
C_LINE = (210, 206, 198)       # Subtle divider
C_CARD = (255, 255, 255)       # Clean white card
C_ARROW = (204, 68, 36)        # Crisp terracotta-red architectural callout arrow
C_ARROW_BG = (255, 253, 249)   # Callout box fill


def load_font(size, bold=False):
    candidates = (
        ["C:/Windows/Fonts/segoeuib.ttf", "C:/Windows/Fonts/arialbd.ttf", "C:/Windows/Fonts/calibrib.ttf"]
        if bold else
        ["C:/Windows/Fonts/segoeui.ttf", "C:/Windows/Fonts/arial.ttf", "C:/Windows/Fonts/calibri.ttf"]
    )
    for p in candidates:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


F_TITLE = load_font(34, bold=True)
F_SUB = load_font(19, bold=False)
F_H2 = load_font(22, bold=True)
F_H3 = load_font(18, bold=True)
F_BODY = load_font(16, bold=False)
F_SMALL = load_font(14, bold=False)
F_TINY = load_font(13, bold=True)


def new_page(page_no, total_pages, title, subtitle):
    img = Image.new("RGB", (W, H), C_BG)
    dr = ImageDraw.Draw(img)

    # Top Architectural Header Bar
    dr.rectangle([0, 0, W, 102], fill=C_DARK)
    dr.rectangle([0, 96, W, 102], fill=C_ACCENT)
    dr.text((44, 18), title, font=F_TITLE, fill=(255, 255, 255))
    dr.text((44, 62), subtitle, font=F_SUB, fill=(210, 205, 195))

    # Page Badge (top right)
    badge = f"HALAMAN {page_no} / {total_pages}"
    dr.rounded_rectangle([W - 235, 26, W - 40, 72], radius=8, fill=C_ACCENT)
    dr.text((W - 210, 38), badge, font=F_H3, fill=(255, 255, 255))

    # Bottom Title Block (Kop Gambar Arsitektur)
    dr.line([(40, H - 56), (W - 40, H - 56)], fill=C_LINE, width=2)
    dr.text((44, H - 42), "BUKU SPESIFIKASI MATERIAL & DENAH  •  KOS-KOSAN MINIMALIS MODERN 20m × 7m (VERSI 2 — 1 LANTAI SIAP TUMBUH)", font=F_SMALL, fill=C_MUTED)
    dr.text((W - 390, H - 42), "Skala Visual 3D  |  Estimasi Budget ~Rp 300 Jt", font=F_SMALL, fill=C_MUTED)
    return img, dr


def paste_fit(canvas, img_path, box):
    """Paste image centered and fitted inside box=(x0, y0, x1, y1), returning actual placed rect."""
    x0, y0, x1, y1 = box
    bw, bh = x1 - x0, y1 - y0
    src = Image.open(img_path).convert("RGB")
    sw, sh = src.size
    scale = min(bw / sw, bh / sh)
    nw, nh = int(sw * scale), int(sh * scale)
    src = src.resize((nw, nh), Image.Resampling.LANCZOS)
    px = x0 + (bw - nw) // 2
    py = y0 + (bh - nh) // 2
    # Subtle drop border
    dr = ImageDraw.Draw(canvas)
    dr.rectangle([px - 3, py - 3, px + nw + 3, py + nh + 3], fill=(220, 216, 208), outline=(160, 156, 148), width=1)
    canvas.paste(src, (px, py))
    return (px, py, px + nw, py + nh)


def draw_arrow(dr, start, end, color=C_ARROW, width=3):
    """Draw a crisp leader line with elbow and arrowhead pointing to `end`."""
    sx, sy = start
    ex, ey = end
    # White halo underneath for high contrast over any background
    dr.line([start, end], fill=(255, 255, 255), width=width + 4)
    dr.line([start, end], fill=color, width=width)
    # Target dot + arrowhead
    angle = math.atan2(ey - sy, ex - sx)
    ah = 13
    a1 = (ex - ah * math.cos(angle - 0.42), ey - ah * math.sin(angle - 0.42))
    a2 = (ex - ah * math.cos(angle + 0.42), ey - ah * math.sin(angle + 0.42))
    dr.polygon([(ex, ey), a1, a2], fill=color)
    dr.ellipse([ex - 5, ey - 5, ex + 5, ey + 5], fill=color, outline=(255, 255, 255), width=2)


def draw_callout(dr, box_xy, box_w, num, title, lines, target_xy, side="left", color=C_ARROW):
    """
    Draw a clean numbered callout card and a leader arrow to target_xy.
    side='left' -> arrow leaves from right edge of card; 'right' -> leaves from left edge;
    'top' -> leaves from bottom edge; 'bottom' -> leaves from top edge.
    """
    x0, y0 = box_xy
    wrapped = []
    for ln in lines:
        wrapped.extend(textwrap.wrap(ln, width=max(24, int((box_w - 28) / 8.2))))
    line_h = 20
    bh = 40 + len(wrapped) * line_h + 10
    x1, y1 = x0 + box_w, y0 + bh

    # Determine anchor point on card
    if side == "left":
        anchor = (x1, y0 + bh // 2)
    elif side == "right":
        anchor = (x0, y0 + bh // 2)
    elif side == "top":
        anchor = (x0 + box_w // 2, y1)
    else:
        anchor = (x0 + box_w // 2, y0)

    # Draw elbow leader line first (so card sits cleanly on top)
    tx, ty = target_xy
    if side in ("left", "right"):
        mid_x = anchor[0] + (24 if side == "left" else -24)
        dr.line([anchor, (mid_x, anchor[1])], fill=(255, 255, 255), width=7)
        dr.line([anchor, (mid_x, anchor[1])], fill=color, width=3)
        draw_arrow(dr, (mid_x, anchor[1]), (tx, ty), color=color, width=3)
    else:
        mid_y = anchor[1] + (20 if side == "top" else -20)
        dr.line([anchor, (anchor[0], mid_y)], fill=(255, 255, 255), width=7)
        dr.line([anchor, (anchor[0], mid_y)], fill=color, width=3)
        draw_arrow(dr, (anchor[0], mid_y), (tx, ty), color=color, width=3)

    # Card box
    dr.rounded_rectangle([x0, y0, x1, y1], radius=8, fill=C_ARROW_BG, outline=color, width=2)
    # Number badge
    dr.rounded_rectangle([x0 + 8, y0 + 7, x0 + 36, y0 + 33], radius=5, fill=color)
    dr.text((x0 + (17 if num < 10 else 12), y0 + 10), str(num), font=F_H3, fill=(255, 255, 255))
    dr.text((x0 + 44, y0 + 9), title, font=F_H3, fill=C_DARK)
    # Body lines
    cy = y0 + 38
    for ln in wrapped:
        dr.text((x0 + 14, cy), ln, font=F_SMALL, fill=C_TEXT)
        cy += line_h
    return y1


def rel_pt(rect, rx, ry):
    """Convert normalized (0..1, 0..1) inside placed image rect to pixel coordinates."""
    return (int(rect[0] + rx * (rect[2] - rect[0])), int(rect[1] + ry * (rect[3] - rect[1])))


def draw_dim_line(dr, p1, p2, label, color=C_TEAL, text_offset=(0, -24)):
    dr.line([p1, p2], fill=color, width=3)
    # Tick marks
    if abs(p1[1] - p2[1]) < 5:  # horizontal
        for x, y in (p1, p2):
            dr.line([(x, y - 9), (x, y + 9)], fill=color, width=3)
    else:  # vertical
        for x, y in (p1, p2):
            dr.line([(x - 9, y), (x + 9, y)], fill=color, width=3)
    mx = (p1[0] + p2[0]) // 2 + text_offset[0]
    my = (p1[1] + p2[1]) // 2 + text_offset[1]
    tb = dr.textbbox((mx, my), label, font=F_H3)
    dr.rounded_rectangle([tb[0] - 6, tb[1] - 3, tb[2] + 6, tb[3] + 3], radius=4, fill=(255, 255, 255), outline=color, width=1)
    dr.text((mx, my), label, font=F_H3, fill=color)


# =============================================================================
# PAGE 1: INFOGRAFIS FASAD DEPAN & TOKO
# =============================================================================
def page_1():
    img, dr = new_page(
        1, 6,
        "01. SPESIFIKASI MATERIAL FASAD DEPAN & TOKO",
        "Bangunan Minimalis Modern 1 Lantai Siap Tumbuh  •  Palet Krem Hangat, Charcoal, Kayu WPC & Batu Andesit"
    )
    rect = paste_fit(img, os.path.join(R_V2, "v2_hero_front.png"), (420, 150, 1500, 980))

    # Left column callouts (4 items)
    draw_callout(dr, (36, 150), 348, 1, "Tangga Servis Belakang",
                 ["Baja UNP/Hollow 50x100 + pijakan kayu", "Lebar hemat 0,80m, akses toren & siap L2"],
                 rel_pt(rect, 0.21, 0.39), side="left", color=C_TEAL)

    draw_callout(dr, (36, 330), 348, 2, "Kanopi Parkir Samping",
                 ["Rangka besi hollow galvanis 40x80 & 40x40", "Atap Polycarbonate/SolarFlat 3mm Clear"],
                 rel_pt(rect, 0.31, 0.42), side="left", color=C_TEAL)

    draw_callout(dr, (36, 515), 348, 3, "Pagar Samping & Roster",
                 ["Bata ringan Hebel 10cm + plester aci", "Roster beton 20x20cm + coping charcoal"],
                 rel_pt(rect, 0.34, 0.54), side="left", color=C_ARROW)

    draw_callout(dr, (36, 705), 348, 4, "Akses Motor & Paving",
                 ["Jalur masuk lurus bebas halangan (1,8m)", "Paving block K-300 abu gelap + rabat beton"],
                 rel_pt(rect, 0.53, 0.87), side="left", color=C_ARROW)

    # Right column callouts (5 items)
    draw_callout(dr, (1536, 130), 348, 5, "Mahkota Parapet & Cat",
                 ["Hebel 10cm + Cat Eksterior Weatherproof", "Warna Warm Cream + Frame Charcoal RAL 7016"],
                 rel_pt(rect, 0.67, 0.28), side="right", color=C_ARROW)

    draw_callout(dr, (1536, 295), 348, 6, "Kisi-Kisi Kayu Fasad (WPC)",
                 ["Wood Plastic Composite 5x10cm, jarak 14cm", "Warna Warm Teak (anti hujan, panas & rayap)"],
                 rel_pt(rect, 0.55, 0.33), side="right", color=C_ACCENT)

    draw_callout(dr, (1536, 465), 348, 7, "Papan Nama Toko LED",
                 ["Hollow 40x40 + ACP Charcoal + Akrilik", "Lampu LED Strip 12V Warm White (~18W total)"],
                 rel_pt(rect, 0.79, 0.40), side="right", color=C_ACCENT)

    draw_callout(dr, (1536, 635), 348, 8, "Kaca Etalase & Pintu Toko",
                 ["Kusen Aluminium Hitam 3 inch Powder Coat", "Kaca Polos/Tempered 8mm (jernih & aman)"],
                 rel_pt(rect, 0.74, 0.58), side="right", color=C_TEAL)

    draw_callout(dr, (1536, 805), 348, 9, "Plinth Batu Alam & Planter",
                 ["Batu Andesit Bakar 30x30cm + coating", "Lampu kanopi: 5x LED Downlight 5W 3000K"],
                 rel_pt(rect, 0.75, 0.73), side="right", color=C_ARROW)

    # Bottom material swatch strip
    y_bar = 1030
    dr.rounded_rectangle([36, y_bar, W - 36, 1275], radius=10, fill=C_CARD, outline=C_LINE, width=2)
    dr.text((58, y_bar + 14), "PALET WARNA & MATERIAL UTAMA FASAD (REKOMENDASI MUDAH DIDAPAT DI TOKO BANGUNAN)", font=F_H3, fill=C_DARK)
    swatches = [
        ((232, 224, 210), "Cat Eksterior Utama", "Warm Cream / Off-White", "Dulux Weathershield / Nippon Weatherbond"),
        ((38, 43, 49),    "Cat Frame & Coping", "Charcoal Matte (RAL 7016)", "Eksterior Weatherproof / Cat Besi Doff"),
        ((148, 88, 42),   "Kisi-Kisi & Plafon", "WPC Motif Kayu Jati", "Tahan cuaca, tanpa pernis ulang"),
        ((72, 74, 78),    "Plinth Bawah Kaca",  "Batu Andesit Bakar", "Ukuran 30x30cm + coating bening"),
        ((205, 224, 228), "Kaca Depan Toko",    "Kaca Polos / Tempered 8mm", "Kusen Aluminium Hitam 3 inch"),
    ]
    sx = 58
    for col, t1, t2, t3 in swatches:
        dr.rounded_rectangle([sx, y_bar + 54, sx + 345, y_bar + 220], radius=8, fill=C_BG, outline=C_LINE, width=1)
        dr.rounded_rectangle([sx + 14, y_bar + 68, sx + 74, y_bar + 128], radius=6, fill=col, outline=(120, 120, 120), width=1)
        dr.text((sx + 88, y_bar + 68), t1, font=F_H3, fill=C_DARK)
        dr.text((sx + 88, y_bar + 94), t2, font=F_SMALL, fill=C_ARROW)
        for idx, wl in enumerate(textwrap.wrap(t3, 36)):
            dr.text((sx + 14, y_bar + 144 + idx * 20), wl, font=F_SMALL, fill=C_MUTED)
        sx += 362

    out = os.path.join(OUT_DIR, "01_Infografis_Fasad_Depan.png")
    img.save(out, quality=95)
    return img, out


# =============================================================================
# PAGE 2: DENAH UKURAN METERAN, TITIK LAMPU HEMAT DAYA & LISTRIK
# =============================================================================
def page_2():
    img, dr = new_page(
        2, 6,
        "02. DENAH UKURAN METERAN, TITIK LAMPU HEMAT DAYA & LISTRIK",
        "Lahan 20,0m × 7,0m  •  5 Kamar (3×4m + KM Dalam) + Toko Depan (4,5×5,2m) + Parkir Motor Samping + Token PLN & Kartu Hotel"
    )
    rect = paste_fit(img, os.path.join(R_LENGKAP, "01_denah_atas.png"), (60, 155, 1340, 895))

    # Crisp dimension lines right on the orthographic floor plan
    # Building spans approx rx=0.075..0.925 (20m), ry=0.25..0.75 (7m)
    bx0, by0 = rel_pt(rect, 0.08, 0.255)
    bx1, by1 = rel_pt(rect, 0.925, 0.745)
    draw_dim_line(dr, (bx0, by1 + 26), (bx1, by1 + 26), "PANJANG TOTAL = 20,0 m", color=C_TEAL, text_offset=(-85, 10))
    draw_dim_line(dr, (bx1 + 24, by0), (bx1 + 24, by1), "LEBAR 7,0 m", color=C_TEAL, text_offset=(-54, 95))

    # Room bay callouts along top & bottom
    draw_callout(dr, (1375, 135), 505, 1, "Toko Warung, Print & ATK (4,5 × 5,2 m)",
                 ["Lampu: 4x LED Panel 12W 6500K (48W, terang merata)", "Listrik: 1 Meteran PLN 1.300–2.200 VA + kabel 3x2,5mm2"],
                 rel_pt(rect, 0.18, 0.56), side="right", color=C_ACCENT)

    draw_callout(dr, (1375, 295), 505, 2, "5 Kamar Kos Modular (3,0 × 4,0 m)",
                 ["Lampu kamar: 1x LED Downlight 9W 6500K (~900 lm)", "Token PLN 900/1.300 VA + Saklar Kartu Hotel 40A RFID"],
                 rel_pt(rect, 0.58, 0.58), side="right", color=C_ARROW)

    draw_callout(dr, (1375, 455), 505, 3, "5 Kamar Mandi Dalam (1,25 × 1,50 m)",
                 ["Lampu: 1x LED Downlight Waterproof IP44 5W 4000K", "Kloset + shower + floor drain + boven kaca es belakang"],
                 rel_pt(rect, 0.45, 0.69), side="right", color=C_TEAL)

    draw_callout(dr, (1375, 615), 505, 4, "Koridor (1,5 m) & Parkir Motor (1,5 m)",
                 ["Koridor: 5x Downlight 5W + 5x Sconce 4W Warm 3000K", "Parkir samping: 2x LED Batten 9W (bebas halangan 15,8m)"],
                 rel_pt(rect, 0.55, 0.33), side="right", color=C_TEAL)

    draw_callout(dr, (1375, 775), 505, 5, "Tangga Ramping Pojok Belakang (0,80 m)",
                 ["Posisi ujung belakang agar jalur motor lurus lega", "Akses servis toren air & siap sambung ke Lantai 2"],
                 rel_pt(rect, 0.82, 0.30), side="right", color=C_ARROW)

    # Bottom Lighting Power & Efficiency Table
    yt = 935
    dr.rounded_rectangle([40, yt, W - 40, 1280], radius=10, fill=C_CARD, outline=C_LINE, width=2)
    dr.rectangle([40, yt, W - 40, yt + 42], fill=C_DARK)
    dr.text((58, yt + 10), "RENCANA LAMPU MINIMALIS HEMAT DAYA (TOTAL SELURUH BANGUNAN HANYA ~224 WATT JIKA SEMUA MENYALA!)", font=F_H3, fill=(255, 255, 255))

    headers = [("Area / Ruangan", 58), ("Jenis Lampu Minimalis", 350), ("Daya / Unit", 740), ("Warna Cahaya", 900), ("Jml", 1140), ("Total Daya", 1225), ("Fungsi & Keterangan", 1375)]
    for h, hx in headers:
        dr.text((hx, yt + 52), h, font=F_H3, fill=C_TEAL)
    dr.line([(50, yt + 78), (W - 50, yt + 78)], fill=C_LINE, width=2)

    rows = [
        ("5 Kamar Kos (3×4 m)",     "LED Downlight Inbow 4 inch",        "9 Watt",  "Cool Daylight 6500K", "5 bh",  "45 W", "Terang bersih (~900 lm/kamar), hemat token"),
        ("5 Kamar Mandi Dalam",     "LED Downlight IP44 Waterproof",     "5 Watt",  "Neutral White 4000K", "5 bh",  "25 W", "Tahan uap air, cukup terang utk 1,25×1,5m"),
        ("Toko Warung & Print/ATK", "LED Panel / Downlight 6 inch",      "12 Watt", "Cool Daylight 6500K", "4 bh",  "48 W", "Terang merata utk etalase, kasir & print"),
        ("Koridor + Dinding Kamar", "Downlight 5W (5) + Sconce 4W (5)",  "4–5 W",   "Warm White 3000K",    "10 bh", "45 W", "Nuansa minimalis modern & hangat malam hari"),
        ("Kanopi Depan + Parkir",   "Downlight 5W (5) + Batten 9W (2)",  "5–9 W",   "Warm / Neutral",      "7 bh",  "43 W", "Menerangi teras warung & area parkir motor"),
        ("Papan Nama Toko",         "LED Strip 12V SMD 2835 Waterproof", "18 Watt", "Warm Gold 3000K",     "1 set", "18 W", "Menarik perhatian pembeli dari jalan raya"),
    ]
    ry = yt + 88
    for idx, r in enumerate(rows):
        if idx % 2 == 1:
            dr.rectangle([50, ry - 4, W - 50, ry + 32], fill=(246, 245, 241))
        for val, (_, hx) in zip(r, headers):
            dr.text((hx, ry), val, font=F_BODY, fill=C_TEXT)
        ry += 40

    out = os.path.join(OUT_DIR, "02_Infografis_Denah_Ukuran_Listrik.png")
    img.save(out, quality=95)
    return img, out


# =============================================================================
# PAGE 3: STRUKTUR BETON, BAJA RINGAN, KANOPI & TANGGA
# =============================================================================
def page_3():
    img, dr = new_page(
        3, 6,
        "03. SPESIFIKASI STRUKTUR, ATAP BAJA RINGAN, KANOPI & TANGGA",
        "Struktur Siap 2 Lantai (Kos Tumbuh)  •  Detail Besi Tulangan, Baja Ringan, Hollow Galvanis & Toren Air"
    )
    r1 = paste_fit(img, os.path.join(R_V2, "v2_side_parking.png"), (420, 145, 1490, 680))
    r2 = paste_fit(img, os.path.join(R_LENGKAP, "06_tampak_atas.png"), (420, 720, 1490, 1255))

    # Left callouts
    draw_callout(dr, (36, 150), 350, 1, "Toren Air 1.000L & Dak",
                 ["Toren PE 1.000L anti lumut + otomatis radar", "Dak beton 12cm (K-225, besi Ø10-150)"],
                 rel_pt(r1, 0.03, 0.28), side="left", color=C_TEAL)

    draw_callout(dr, (36, 340), 350, 2, "Kanopi Parkir Motor",
                 ["Rangka Besi Hollow Galvanis 40x80 & 40x40", "Tebal 1,4mm + Epoxy + Cat Hitam Doff", "Atap Polycarbonate/SolarFlat 3mm Clear"],
                 rel_pt(r1, 0.30, 0.48), side="left", color=C_ARROW)

    draw_callout(dr, (36, 560), 350, 3, "Pondasi Siap 2 Lantai",
                 ["12 titik Footplat 80x80x25cm (besi Ø12 ulir)", "Batu kali menerus + Sloof 15x25cm (6Ø12)"],
                 rel_pt(r1, 0.25, 0.72), side="left", color=C_ACCENT)

    draw_callout(dr, (36, 780), 350, 4, "Atap Spandek Pasir",
                 ["Rangka Baja Ringan Kanal C 75.75 + Reng 0,45", "Spandek Pasir 0,35mm (peredam suara hujan)", "Bisa dibongkar & dipakai ulang saat naik L2!"],
                 rel_pt(r2, 0.42, 0.52), side="left", color=C_TEAL)

    draw_callout(dr, (36, 1025), 350, 5, "Talang & Pembuangan Hujan",
                 ["Talang galvalum/PVC di sisi koridor kanan", "Pipa tegak PVC 3 inch AW ke saluran depan"],
                 rel_pt(r2, 0.50, 0.35), side="left", color=C_ARROW)

    # Right callouts
    draw_callout(dr, (1530, 150), 354, 6, "Parapet Penutup Atap",
                 ["Dinding Hebel 10cm setinggi 75–95cm", "Menyembunyikan atap miring agar tampak kotak"],
                 rel_pt(r1, 0.72, 0.34), side="right", color=C_ARROW)

    draw_callout(dr, (1530, 345), 354, 7, "Kolom & Balok Siap L2",
                 ["Kolom struktur 20x20cm (4Ø12 ulir + Ø8-150)", "Ring balok 15x20cm + stek besi siap sambung"],
                 rel_pt(r1, 0.78, 0.48), side="right", color=C_ACCENT)

    draw_callout(dr, (1530, 540), 354, 8, "Pagar Roster Ventilasi",
                 ["Roster beton 20x20cm di atas dinding 1,85m", "Sirkulasi udara & cahaya alami ke area parkir"],
                 rel_pt(r1, 0.80, 0.57), side="right", color=C_TEAL)

    draw_callout(dr, (1530, 760), 354, 9, "Tangga Ramping Belakang",
                 ["Stringer Baja UNP 100 / Hollow 50x100 (1,8mm)", "15 pijakan Kayu Kamper/GRC 20mm (lebar 0,8m)", "Handrail Hollow 40x40 cat hitam doff"],
                 rel_pt(r2, 0.83, 0.31), side="right", color=C_ARROW)

    draw_callout(dr, (1530, 1020), 354, 10, "Waterproofing Dak Belakang",
                 ["Lapisan Aquaproof / SikaTop Seal 107 + serat", "Mencegah rembes di bawah area toren air"],
                 rel_pt(r2, 0.89, 0.52), side="right", color=C_TEAL)

    out = os.path.join(OUT_DIR, "03_Infografis_Struktur_Atap_Baja.png")
    img.save(out, quality=95)
    return img, out


# =============================================================================
# PAGE 4: INTERIOR KAMAR KOS (3x4m) & KAMAR MANDI DALAM (1,25x1,50m)
# =============================================================================
def page_4():
    img, dr = new_page(
        4, 6,
        "04. SPESIFIKASI MATERIAL INTERIOR KAMAR KOS (3×4m) & KM DALAM",
        "Desain Modular 5 Kamar Identik  •  Hemat Perawatan, Terang Alami, Listrik Token PLN & Saklar Kartu Hotel"
    )
    r_kamar = paste_fit(img, os.path.join(R_LENGKAP, "07_interior_kamar.png"), (420, 145, 1140, 680))
    r_km = paste_fit(img, os.path.join(R_LENGKAP, "08_interior_km_dalam.png"), (1170, 145, 1880, 680))

    # Labels above images
    dr.rounded_rectangle([420, 112, 760, 142], radius=5, fill=C_DARK)
    dr.text((434, 117), "INTERIOR KAMAR KOS (3,0 × 4,0 m)", font=F_SMALL, fill=(255, 255, 255))
    dr.rounded_rectangle([1170, 112, 1560, 142], radius=5, fill=C_TEAL)
    dr.text((1184, 117), "INTERIOR KAMAR MANDI DALAM (1,25 × 1,50 m)", font=F_SMALL, fill=(255, 255, 255))

    # Left callouts for Kamar
    draw_callout(dr, (36, 150), 350, 1, "Boven Ventilasi Belakang",
                 ["Kusen aluminium hitam + Kaca 5mm", "Sirkulasi silang agar kamar tidak pengap"],
                 rel_pt(r_kamar, 0.58, 0.08), side="left", color=C_TEAL)

    draw_callout(dr, (36, 315), 350, 2, "Dinding & Cat Interior",
                 ["Hebel 10cm + plester aci halus", "Cat Interior Warm Cream (Vinilex/Catylac)", "1 lapis sealer + 2 lapis cat (mudah dibersihkan)"],
                 rel_pt(r_kamar, 0.25, 0.35), side="left", color=C_ARROW)

    draw_callout(dr, (36, 515), 350, 3, "Lantai Keramik 40×40 cm",
                 ["Keramik polos cream KW1 + nat 2mm", "Ekonomis, kuat & membuat kamar terasa luas"],
                 rel_pt(r_kamar, 0.30, 0.86), side="left", color=C_ACCENT)

    # Bottom callouts pointing up to both Kamar & KM
    draw_callout(dr, (40, 745), 430, 4, "Pintu Kamar, Listrik & Kartu Hotel",
                 ["Pintu HPL/Engineering Wood 85x210cm + kusen aluminium", "Di dekat pintu: Saklar Kartu Hotel 40A RFID + MCB + Token PLN", "Lampu utama: 1x LED Downlight 9W 6500K (plafon gypsum 9mm)"],
                 rel_pt(r_kamar, 0.72, 0.58), side="bottom", color=C_ARROW)

    draw_callout(dr, (505, 745), 430, 5, "Area Tidur & Meja Kerja (Opsional Isi)",
                 ["Dipan single/queen 120x200cm + meja belajar di bawah jendela", "Stopkontak 2 titik (dekat kasur & meja) + 1 titik khusus AC", "Kabel NYM 3x2,5mm2 (stopkontak) & 2x1,5mm2 (lampu)"],
                 rel_pt(r_kamar, 0.45, 0.65), side="bottom", color=C_ACCENT)

    draw_callout(dr, (970, 745), 445, 6, "Sanitasi & Keramik KM Dalam",
                 ["Lantai: Keramik 30x30cm Anti-Slip (miring ke floor drain)", "Dinding: Keramik 30x60cm setinggi 1,8–2,0m + nat anti jamur", "Kloset duduk/jongkok ekonomis + shower + kran + floor drain"],
                 rel_pt(r_km, 0.30, 0.42), side="bottom", color=C_TEAL)

    draw_callout(dr, (1450, 745), 430, 7, "Pintu KM, Lampu & Pipa Air",
                 ["Pintu KM: PVC tebal / Aluminium 65x200cm (anti air/lapuk)", "Lampu KM: 1x LED Downlight IP44 Waterproof 5W 4000K", "Pipa air bersih PVC 1/2\" AW, air kotor 3\" & 4\" ke septic tank"],
                 rel_pt(r_km, 0.56, 0.62), side="bottom", color=C_TEAL)

    # Bottom summary strip
    dr.rounded_rectangle([40, 1065, W - 40, 1275], radius=10, fill=C_CARD, outline=C_LINE, width=2)
    dr.text((60, 1082), "RINGKASAN MATERIAL PER 1 KAMAR KOS (× 5 UNIT UNTUK VERSI 2):", font=F_H3, fill=C_DARK)
    bullets = [
        "• Dinding bata ringan ±34 m²/kamar (termasuk sekat KM) → ±3,4 m³ Hebel per kamar.",
        "• Lantai keramik 40×40: 10,5 m²/kamar  |  Keramik lantai KM 30×30 anti-slip: 2 m²  |  Keramik dinding KM 30×60: 10–11 m².",
        "• Plafon gypsum 9mm + rangka hollow: 12 m²/kamar  |  Pintu kamar 1 unit + Jendela aluminium kaca 5mm 1 unit + Pintu KM PVC 1 unit.",
        "• Listrik per kamar: 1× LED 9W (kamar), 1× LED 5W IP44 (KM), 1× Saklar Kartu Hotel 40A, 1× Meteran Token PLN, 3× Stopkontak.",
    ]
    by = 1118
    for b in bullets:
        dr.text((64, by), b, font=F_BODY, fill=C_TEXT)
        by += 36

    out = os.path.join(OUT_DIR, "04_Infografis_Interior_Kamar_KM.png")
    img.save(out, quality=95)
    return img, out


# =============================================================================
# PAGE 5: INTERIOR TOKO WARUNG SEMBAKO, PRINT & ATK
# =============================================================================
def page_5():
    img, dr = new_page(
        5, 6,
        "05. SPESIFIKASI MATERIAL TOKO WARUNG SEMBAKO, PRINT & ATK",
        "Area Komersial Depan (4,5m × 5,2m = 23,4 m²)  •  Pencahayaan Terang Hemat Daya & Kaca Etalase Aman"
    )
    r_in = paste_fit(img, os.path.join(R_LENGKAP, "09_interior_warung.png"), (420, 150, 1260, 760))
    r_out = paste_fit(img, os.path.join(R_V2, "v2_warung_detail.png"), (1290, 150, 1880, 760))

    # Left callouts
    draw_callout(dr, (36, 155), 350, 1, "Lampu Toko Hemat & Terang",
                 ["4x LED Panel/Downlight 12W 6500K", "Total hanya 48 Watt (~4.800 lumen)", "Cahaya putih jernih utk print & etalase"],
                 rel_pt(r_in, 0.45, 0.04), side="left", color=C_ACCENT)

    draw_callout(dr, (36, 360), 350, 2, "Rak Kertas HVS & ATK",
                 ["Rangka besi siku/hollow 30x30mm", "Ambalan multipleks 18mm finishing HPL", "Kuat menahan beban tumpukan rim kertas"],
                 rel_pt(r_in, 0.25, 0.42), side="left", color=C_TEAL)

    draw_callout(dr, (36, 565), 350, 3, "Meja Kasir, PC & Printer",
                 ["Multipleks 18mm + HPL motif kayu oak", "Stopkontak khusus kabel 3x2,5mm2 (aman", "untuk komputer, printer & kulkas minuman)"],
                 rel_pt(r_in, 0.12, 0.72), side="left", color=C_ARROW)

    # Bottom callouts
    draw_callout(dr, (40, 810), 430, 4, "Rak Sembako Dinding Kiri",
                 ["Rangka besi hollow 30x30 cat hitam doff + ambalan 18mm", "Tinggi 2,10m (4–5 susun) memaksimalkan stok sembako", "Tahan beban minyak goreng, beras & air galon di rak bawah"],
                 rel_pt(r_in, 0.72, 0.50), side="bottom", color=C_ARROW)

    draw_callout(dr, (505, 810), 430, 5, "Etalase Kaca ATK (Tengah)",
                 ["Kaca polos 5mm + rangka aluminium silver + dasar HPL", "Tinggi 1,05m agar pembeli mudah melihat pulpen/buku", "Lantai toko: Keramik/Granit 60x60cm warna terang"],
                 rel_pt(r_in, 0.50, 0.72), side="bottom", color=C_TEAL)

    draw_callout(dr, (970, 810), 445, 6, "Fasad Kaca Depan & Pintu Toko",
                 ["Kaca Polos/Tempered 8mm + Kusen Aluminium Hitam 3 inch", "Opsi hemat budget: bisa pakai Rolling Door + jendela kaca", "Plafon kanopi WPC + 5x LED Downlight 5W Warm White"],
                 rel_pt(r_out, 0.58, 0.55), side="bottom", color=C_ACCENT)

    draw_callout(dr, (1450, 810), 430, 7, "Papan Nama & Jalur Samping",
                 ["Neon box / huruf timbul akrilik LED Strip 12V (~18W)", "Jalur masuk kos & parkir motor terpisah di samping kanan", "Jendela servis samping memudahkan kontrol parkir kos"],
                 rel_pt(r_out, 0.65, 0.16), side="bottom", color=C_ARROW)

    # Bottom note
    dr.rounded_rectangle([40, 1115, W - 40, 1275], radius=10, fill=C_CARD, outline=C_LINE, width=2)
    dr.text((60, 1132), "TIPS LISTRIK & KEAMANAN TOKO:", font=F_H3, fill=C_DARK)
    dr.text((60, 1166), "• Meteran PLN Toko dipisah dari 5 kamar kos (disarankan 1.300 VA atau 2.200 VA jika memakai kulkas showcase + mesin fotokopi/printer besar).", font=F_BODY, fill=C_TEXT)
    dr.text((60, 1200), "• Pasang 1 CCTV WiFi kecil di pojok plafon depan & 1 di jalur parkir motor samping (~Rp 350 rb/unit) untuk keamanan kos & warung 24 jam.", font=F_BODY, fill=C_TEXT)
    dr.text((60, 1234), "• Tambahkan layanan jual token listrik PLN & pulsa di meja kasir agar penghuni 5 kamar kos otomatis bertransaksi di warung Anda.", font=F_BODY, fill=C_TEXT)

    out = os.path.join(OUT_DIR, "05_Infografis_Interior_Warung.png")
    img.save(out, quality=95)
    return img, out


# =============================================================================
# PAGE 6: LEMBAR REFERENSI CEPAT (CAT, KACA, BAJA, LAMPU & RINGKASAN RAB V2)
# =============================================================================
def page_6():
    img, dr = new_page(
        6, 6,
        "06. RINGKASAN LENGKAP MATERIAL (CAT, KACA, BAJA, LAMPU) & RAB",
        "Panduan Belanja & Cek Kualitas untuk Pemilik & Mandor  •  Versi 2 (1 Lantai Siap Tumbuh, ~Rp 304,85 Juta)"
    )

    def draw_spec_card(box, header_col, title, items):
        x0, y0, x1, y1 = box
        dr.rounded_rectangle([x0, y0, x1, y1], radius=10, fill=C_CARD, outline=C_LINE, width=2)
        dr.rectangle([x0, y0, x1, y0 + 44], fill=header_col)
        dr.text((x0 + 18, y0 + 10), title, font=F_H3, fill=(255, 255, 255))
        cy = y0 + 58
        for k, v in items:
            dr.ellipse([x0 + 18, cy + 7, x0 + 27, cy + 16], fill=header_col)
            dr.text((x0 + 34, cy), k, font=F_H3, fill=C_DARK)
            cy += 24
            for ln in textwrap.wrap(v, width=int((x1 - x0 - 46) / 7.8)):
                dr.text((x0 + 34, cy), ln, font=F_SMALL, fill=C_TEXT)
                cy += 20
            cy += 8

    # 4 Master Specification Cards (2x2 grid)
    draw_spec_card((40, 130, 945, 555), C_ARROW, "A. SPESIFIKASI CAT & FINISHING DINDING", [
        ("Dinding Bata Ringan (Hebel)", "Ukuran 60×20×10 cm (±26 m³ / ~2.160 buah) + 26 sak mortar perekat + plester & aci halus."),
        ("Cat Eksterior Utama (Warm Cream)", "Tipe Weatherproof tahan panas/hujan (Dulux Weathershield / Nippon Weatherbond), 2–3 pail 20kg + sealer alkali."),
        ("Cat Aksen Frame (Charcoal RAL 7016)", "Warna abu tua/charcoal doff eksterior, 1 pail 5–20kg untuk frame parapet, kolom & coping."),
        ("Cat Interior Kamar & Toko", "Warna Warm White/Cream (Nippon Vinilex / Dulux Catylac), 3 pail 20kg + 2 pail cat dasar/sealer."),
        ("Cat Besi & Waterproofing", "Zinc chromate/epoxy primer + cat besi hitam doff (kanopi & tangga); Aquaproof/Sika + serat untuk dak toren."),
    ])

    draw_spec_card((975, 130, 1880, 555), C_TEAL, "B. SPESIFIKASI MATERIAL KACA & KUSEN", [
        ("Kaca Fasad & Pintu Toko (8 mm)", "Kaca Polos 8 mm atau Tempered 8–10 mm + Kusen Aluminium Hitam 3 inch (powder coating). Aman & jernih."),
        ("Kaca Jendela Kamar Kos (5 mm)", "Kaca Polos bening 5 mm + Kusen Aluminium Hitam 3 inch (ukuran jendela 1,20 × 1,45 m × 5 unit)."),
        ("Kaca Boven / Ventilasi KM (5 mm)", "Kaca Es / Buram (frosted) 5 mm agar cahaya alami masuk namun privasi kamar mandi tetap terjaga."),
        ("Kaca Etalase ATK (5 mm)", "Kaca Polos 5 mm gosok pinggir halus + rangka aluminium silver (untuk display alat tulis di dalam toko)."),
        ("Atap Kanopi Parkir (3 mm)", "Polycarbonate Twinwall / SolarFlat 3 mm Clear — tahan benturan, meredam panas, tetap terang di siang hari."),
    ])

    draw_spec_card((40, 580, 945, 995), C_DARK, "C. SPESIFIKASI MATERIAL BAJA, BESI & ATAP", [
        ("Besi Tulangan Struktur (Siap 2 Lantai)", "Footplat 80×80×25cm & Kolom 20×20cm: Besi Ulir Ø12 mm (SNI full); Begel/Sengkang: Besi Polos Ø8 mm jarak 15 cm."),
        ("Atap Utama (Hemat & Bisa Dipakai Lagi)", "Rangka Baja Ringan Kanal C 75.75 (AZ100) + Reng 0,45 mm + Atap Spandek Pasir 0,35 mm (tidak berisik saat hujan)."),
        ("Rangka Kanopi Parkir Motor", "Besi Hollow Galvanis 40×80 mm (balok utama) & 40×40 mm (usuk), ketebalan 1,4–1,6 mm, las penuh + cat anti karat."),
        ("Tangga Servis / Siap-Tumbuh (0,80 m)", "Stringer Baja UNP 100 / Hollow 50×100 (1,8 mm), pijakan kayu kamper/GRC 20 mm, handrail Hollow 40×40 mm."),
        ("Fasad Kisi Kayu", "WPC (Wood Plastic Composite) 5×10 cm warna Warm Teak — anti rayap & tahan hujan dibanding kayu asli."),
    ])

    draw_spec_card((975, 580, 1880, 995), C_ACCENT, "D. SPESIFIKASI LAMPU, TOKEN & KARTU HOTEL", [
        ("Prinsip Lampu Minimalis Hemat Daya", "Gunakan LED berkualitas (Philips / Hannochs / Panasonic, efikasi ≥100 lm/W): terang maksimal tapi watt sangat rendah."),
        ("Kombinasi Warna Cahaya (Kelvin)", "6500K Putih (Kamar & Toko agar fokus/terang), 4000K Netral (KM & Parkir), 3000K Warm (Koridor & Fasad agar mewah)."),
        ("Total Daya Seluruh Bangunan", "5 Kamar (45W) + 5 KM (25W) + Toko (48W) + Koridor (45W) + Kanopi/Parkir (43W) + Sign (18W) = hanya ~224W total!"),
        ("Token Listrik & Saklar Kartu Hotel", "5 Meteran Token PLN 900/1.300 VA + 5 Saklar Kartu Hotel 40A RFID (listrik kamar otomatis mati saat kartu dicabut)."),
        ("Kabel & Pengaman (Standar SNI)", "Kabel NYM Supreme/Eterna: 2×1,5 mm² (lampu), 3×2,5 mm² (stopkontak/AC/toko) + MCB Schneider/ABB tiap kamar."),
    ])

    # Bottom Summary RAB Bar
    dr.rounded_rectangle([40, 1020, W - 40, 1275], radius=10, fill=C_DARK)
    dr.text((64, 1036), "RINGKASAN ESTIMASI BUDGET VERSI 2 (1 LANTAI SIAP TUMBUH — 108 m² + TOKEN PLN & KARTU HOTEL)", font=F_H2, fill=(255, 215, 140))

    cols = [
        ("Struktur & Pondasi Siap 2 Lt", "Rp 70,0 jt"),
        ("Dinding Hebel + Atap Spandek", "Rp 55,0 jt"),
        ("Keramik + Pintu/Jendela + Cat", "Rp 62,5 jt"),
        ("Plumbing + Listrik/Token/Kartu", "Rp 41,75 jt"),
        ("Upah Borongan (108 m²)", "Rp 75,6 jt"),
        ("TOTAL ESTIMASI RAB V2", "Rp 304,85 jt"),
    ]
    cx = 64
    for idx, (lbl, val) in enumerate(cols):
        fill_c = C_ACCENT if idx == len(cols) - 1 else (42, 50, 60)
        dr.rounded_rectangle([cx, 1082, cx + 286, 1185], radius=8, fill=fill_c)
        dr.text((cx + 14, 1096), lbl, font=F_SMALL, fill=(235, 232, 226))
        dr.text((cx + 14, 1130), val, font=F_H2, fill=(255, 255, 255))
        cx += 300

    dr.text((64, 1212), "Estimasi Balik Modal (5 Kamar + Warung Sembako/Print/ATK):  Konservatif ~5,8 thn  |  Menengah ~3,4 thn  |  Lokasi Ramai ~2,5 thn", font=F_BODY, fill=(220, 224, 230))
    dr.text((64, 1242), "Catatan: Harga mengacu rata-rata Jawa/Jabodetabek; lakukan survei tanah & cek harga material lokal sebelum eksekusi.", font=F_SMALL, fill=(170, 176, 184))

    out = os.path.join(OUT_DIR, "06_Infografis_Ringkasan_Material_Lampu.png")
    img.save(out, quality=95)
    return img, out


def main():
    pages = []
    for fn in (page_1, page_2, page_3, page_4, page_5, page_6):
        im, path = fn()
        print(f"[saved] {path}")
        pages.append(im)

    pdf_path = os.path.join(PROJ_DIR, "Buku_Spesifikasi_Material_Kos_V2.pdf")
    pages[0].save(pdf_path, "PDF", resolution=150.0, save_all=True, append_images=pages[1:])
    print(f"[saved PDF book] {pdf_path}")


if __name__ == "__main__":
    main()
