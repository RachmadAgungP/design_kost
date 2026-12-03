"""
Generator Katalog Visual Bergambar — 66 Item Belanja Material Toko Bangunan (5 Halaman A4 Landscape)
Menggambar ilustrasi teknis berwarna yang rapi & mudah dikenali untuk setiap material,
lalu menggabungkan Halaman 1–6 (Infografis 3D) + Halaman 7–11 (Katalog Belanja Bergambar)
menjadi 1 buku PDF lengkap 11 halaman: Buku_Spesifikasi_Material_Kos_V2.pdf
"""
import math
import os
import sys
import textwrap
from PIL import Image, ImageDraw

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import export_material_list_v2 as EM
import make_infographics_v2 as MI

PROJ = MI.PROJ_DIR
OUT_DIR = MI.OUT_DIR
W, H = MI.W, MI.H


# =============================================================================
# CLEAN TECHNICAL VECTOR-STYLE ILLUSTRATIONS FOR EACH MATERIAL TYPE
# =============================================================================
def draw_material_icon(dr, box, name, spec):
    """Draw a clear, recognizable color illustration of the building material inside box=(x0,y0,x1,y1)."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    n = (name + " " + spec).lower()

    # Soft studio card background
    dr.rounded_rectangle([x0, y0, x1, y1], radius=8, fill=(242, 240, 235), outline=(215, 210, 202), width=1)

    if "batu kali" in n or "split" in n:
        # Pile of stones / gravel
        col = (118, 122, 128) if "kali" in n else (135, 138, 142)
        for dx, dy, rx, ry, dc in [(-22, 14, 18, 12, -12), (4, 16, 20, 13, 0), (24, 14, 15, 11, -18),
                                   (-10, 2, 17, 12, 10), (14, 2, 16, 11, -6), (0, -9, 15, 10, 15)]:
            c = tuple(max(0, min(255, v + dc)) for v in col)
            dr.ellipse([cx + dx - rx, cy + dy - ry, cx + dx + rx, cy + dy + ry], fill=c, outline=(70, 72, 76), width=2)

    elif "spandek" in n:
        # Corrugated sand-coated metal roof sheet
        pts = []
        for i in range(7):
            px = x0 + 12 + i * 13
            py = cy - 16 if i % 2 == 0 else cy - 6
            pts.append((px, py))
        dr.polygon(pts + [(x1 - 12, cy + 22), (x0 + 12, cy + 22)], fill=(78, 84, 92), outline=(42, 46, 52))

    elif "pasir" in n:
        # Sand mound
        col = (182, 158, 122) if "pasang" in n else (98, 94, 88)
        dr.polygon([(x0 + 10, y1 - 12), (cx - 10, y0 + 22), (cx + 12, y0 + 24), (x1 - 10, y1 - 12)], fill=col, outline=(70, 62, 52))
        for dx, dy in [(-18, 14), (-4, 8), (12, 16), (0, 20), (20, 22), (-10, 22)]:
            dr.ellipse([cx + dx - 2, cy + dy - 2, cx + dx + 2, cy + dy + 2], fill=(60, 52, 44))

    elif "semen" in n or "mortar" in n or "kompon" in n:
        # Paper sack (40kg / 50kg)
        col = (214, 184, 138) if "semen" in n else (225, 222, 214) if "kompon" in n else (206, 198, 186)
        stripe = (192, 54, 42) if "semen" in n else (42, 110, 145) if "mortar" in n else (54, 135, 78)
        dr.rounded_rectangle([cx - 26, y0 + 14, cx + 26, y1 - 12], radius=8, fill=col, outline=(90, 76, 60), width=2)
        dr.rectangle([cx - 26, cy - 8, cx + 26, cy + 10], fill=stripe)
        lbl = "50kg" if "50" in n else "40kg" if "40" in n else "20kg"
        dr.text((cx - 15, cy - 6), lbl, font=MI.F_TINY, fill=(255, 255, 255))

    elif "besi beton" in n:
        # Bundled steel rebar rods
        col = (82, 88, 96) if "ulir" in n else (105, 112, 120)
        for i in range(-2, 3):
            y_off = i * 9
            dr.line([(x0 + 12, cy + y_off + 14), (x1 - 12, cy + y_off - 14)], fill=col, width=5)
            dr.ellipse([x1 - 15, cy + y_off - 17, x1 - 9, cy + y_off - 11], fill=(160, 166, 172))
        if "ulir" in n:
            for t in range(5):
                px = x0 + 22 + t * 14
                py = cy + 10 - t * 5
                dr.line([(px - 3, py - 8), (px + 3, py + 8)], fill=(45, 48, 52), width=2)

    elif "kawat bendrat" in n:
        # Wire coil
        for r in (28, 22, 16):
            dr.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(78, 82, 88), width=4)

    elif "triplek" in n or "gypsum" in n or "papan tangga" in n:
        # Stacked flat boards/sheets
        col = (208, 174, 128) if "triplek" in n else (238, 236, 232) if "gypsum" in n else (168, 112, 66)
        for k in range(3):
            dy = k * 8
            dr.polygon([(x0 + 14, cy + 6 + dy), (cx + 12, cy - 16 + dy), (x1 - 10, cy - 4 + dy), (cx - 12, cy + 18 + dy)],
                       fill=col, outline=(95, 82, 68))

    elif "kayu kaso" in n or "kisi-kisi" in n:
        # Stacked timber / WPC slats
        col = (196, 148, 92) if "kaso" in n else (146, 84, 38)
        for i in range(4):
            rx = x0 + 14 + i * 20
            dr.rectangle([rx, y0 + 14, rx + 13, y1 - 14], fill=col, outline=(85, 52, 24), width=2)

    elif "paku" in n or "sekrup" in n:
        # Nails / screws
        for dx in (-20, 0, 20):
            dr.rectangle([cx + dx - 8, y0 + 18, cx + dx + 8, y0 + 24], fill=(95, 102, 110))
            dr.polygon([(cx + dx - 3, y0 + 24), (cx + dx + 3, y0 + 24), (cx + dx, y1 - 16)], fill=(125, 132, 140), outline=(60, 64, 70))

    elif "hebel" in n or "bata ringan" in n:
        # White AAC lightweight brick block (3D isometric)
        dr.polygon([(cx - 32, cy - 4), (cx + 2, cy - 22), (cx + 34, cy - 8), (cx, cy + 10)], fill=(248, 247, 244), outline=(140, 142, 145))
        dr.polygon([(cx - 32, cy - 4), (cx, cy + 10), (cx, cy + 28), (cx - 32, cy + 14)], fill=(230, 228, 224), outline=(140, 142, 145))
        dr.polygon([(cx, cy + 10), (cx + 34, cy - 8), (cx + 34, cy + 10), (cx, cy + 28)], fill=(212, 210, 206), outline=(140, 142, 145))

    elif "roster" in n:
        # Minimalist ventilation concrete block
        dr.rectangle([cx - 28, cy - 28, cx + 28, cy + 28], fill=(228, 225, 220), outline=(120, 118, 114), width=2)
        dr.rectangle([cx - 18, cy - 18, cx - 4, cy + 18], fill=(90, 96, 104))
        dr.rectangle([cx + 4, cy - 18, cx + 18, cy + 18], fill=(90, 96, 104))

    elif "andesit" in n or "paving" in n:
        # Stone tiles / paving blocks
        col = (72, 75, 80) if "andesit" in n else (112, 114, 118)
        for r in range(2):
            for c in range(2):
                bx = x0 + 16 + c * 36
                by = y0 + 16 + r * 32
                dr.rectangle([bx, by, bx + 32, by + 28], fill=col, outline=(220, 220, 220), width=2)

    elif "baja ringan" in n or "reng" in n or "hollow" in n or "unp" in n:
        # Metal C-channel / hollow steel profile
        col = (165, 174, 182) if ("baja ringan" in n or "reng" in n or "galvalum" in n) else (62, 68, 76)
        dr.polygon([(x0 + 14, cy + 18), (x1 - 24, cy - 24), (x1 - 10, cy - 16), (x0 + 28, cy + 26)], fill=col, outline=(36, 40, 46))
        dr.rectangle([x0 + 14, cy + 6, x0 + 32, cy + 26], fill=(235, 238, 240), outline=(36, 40, 46), width=3)

    elif "spandek" in n:
        # Corrugated sand-coated metal roof sheet
        pts = []
        for i in range(7):
            px = x0 + 12 + i * 13
            py = cy - 16 if i % 2 == 0 else cy - 6
            pts.append((px, py))
        dr.polygon(pts + [(x1 - 12, cy + 22), (x0 + 12, cy + 22)], fill=(78, 84, 92), outline=(42, 46, 52))

    elif "polycarbonate" in n:
        # Translucent clear sheet with twinwall ribs
        dr.rectangle([x0 + 14, y0 + 18, x1 - 14, y1 - 18], fill=(208, 232, 240), outline=(85, 140, 160), width=2)
        for rx in range(x0 + 24, x1 - 14, 12):
            dr.line([(rx, y0 + 18), (rx, y1 - 18)], fill=(150, 198, 214), width=1)

    elif "nat keramik" in n:
        # Grout pouch 1 kg
        dr.rounded_rectangle([cx - 22, y0 + 16, cx + 22, y1 - 14], radius=6, fill=(235, 232, 224), outline=(100, 100, 100), width=2)
        dr.rectangle([cx - 22, cy - 6, cx + 22, cy + 8], fill=(44, 130, 120))
        dr.text((cx - 14, cy - 5), "1 kg", font=MI.F_TINY, fill=(255, 255, 255))

    elif "keramik" in n or "granit" in n:
        # Ceramic tile box / grid
        col = (232, 224, 210) if "40" in n else (244, 242, 236) if "60" in n else (182, 196, 202)
        dr.rectangle([cx - 28, cy - 26, cx + 28, cy + 26], fill=col, outline=(120, 118, 114), width=2)
        dr.line([(cx, cy - 26), (cx, cy + 26)], fill=(160, 158, 154), width=2)
        dr.line([(cx - 28, cy), (cx + 28, cy)], fill=(160, 158, 154), width=2)

    elif "nat keramik" in n:
        # Grout pouch 1 kg
        dr.rounded_rectangle([cx - 22, y0 + 16, cx + 22, y1 - 14], radius=6, fill=(235, 232, 224), outline=(100, 100, 100), width=2)
        dr.rectangle([cx - 22, cy - 6, cx + 22, cy + 8], fill=(44, 130, 120))
        dr.text((cx - 14, cy - 5), "1 kg", font=MI.F_TINY, fill=(255, 255, 255))

    elif "pintu" in n and "fasad kaca" not in n:
        # Door with frame & handle
        col = (146, 92, 50) if "kamar" in n else (228, 232, 236)
        dr.rectangle([cx - 20, y0 + 10, cx + 20, y1 - 10], fill=(40, 44, 50))
        dr.rectangle([cx - 16, y0 + 14, cx + 16, y1 - 12], fill=col, outline=(70, 50, 35), width=1)
        dr.ellipse([cx + 7, cy - 2, cx + 13, cy + 4], fill=(210, 214, 220))

    elif "jendela" in n or "fasad kaca" in n:
        # Black aluminum frame + clear glass window
        dr.rectangle([cx - 30, cy - 24, cx + 30, cy + 24], fill=(198, 226, 236), outline=(36, 40, 46), width=4)
        dr.line([(cx, cy - 24), (cx, cy + 24)], fill=(36, 40, 46), width=3)
        dr.line([(cx - 22, cy - 12), (cx - 8, cy - 2)], fill=(255, 255, 255), width=2)
        dr.line([(cx + 8, cy - 12), (cx + 22, cy - 2)], fill=(255, 255, 255), width=2)

    elif "cat " in n or "waterproofing" in n:
        # Paint pail / gallon / tin with actual paint color!
        swatch = (232, 224, 210) if "cream" in n else (48, 52, 58) if ("charcoal" in n or "besi" in n) else (62, 132, 168) if "water" in n else (240, 240, 240)
        dr.rounded_rectangle([cx - 24, y0 + 18, cx + 24, y1 - 12], radius=6, fill=(248, 248, 248), outline=(90, 94, 100), width=2)
        dr.rectangle([cx - 26, y0 + 14, cx + 26, y0 + 22], fill=(60, 64, 70))
        dr.rectangle([cx - 22, cy - 6, cx + 22, cy + 16], fill=swatch, outline=(140, 140, 140), width=1)
        lbl = "20kg" if "20" in n else "5kg" if "5 kg" in n else "1kg"
        txt_col = (255, 255, 255) if swatch[0] < 100 else (30, 34, 40)
        dr.text((cx - 14, cy - 2), lbl, font=MI.F_TINY, fill=txt_col)

    elif "kloset" in n:
        # Ceramic toilet
        dr.rounded_rectangle([cx - 16, y0 + 14, cx + 16, cy - 2], radius=4, fill=(250, 250, 252), outline=(120, 126, 132), width=2)
        dr.rounded_rectangle([cx - 18, cy, cx + 18, y1 - 14], radius=10, fill=(250, 250, 252), outline=(120, 126, 132), width=2)

    elif "shower" in n:
        # Shower head + water drops
        dr.line([(cx - 16, y1 - 16), (cx - 16, y0 + 22), (cx + 6, y0 + 22)], fill=(110, 118, 126), width=4)
        dr.ellipse([cx - 4, y0 + 18, cx + 20, y0 + 28], fill=(165, 174, 182), outline=(80, 86, 92), width=2)
        for dx in (0, 8, 16):
            dr.line([(cx + dx, y0 + 32), (cx + dx + 3, y0 + 46)], fill=(66, 154, 206), width=2)

    elif "pipa" in n or "talang" in n or "fitting" in n:
        # PVC / Conduit pipes
        col = (224, 228, 232) if "conduit" in n else (150, 164, 174)
        for i in range(-1, 2):
            dy = i * 14
            dr.rounded_rectangle([x0 + 14, cy + dy - 5, x1 - 14, cy + dy + 5], radius=4, fill=col, outline=(74, 84, 92), width=2)
            dr.ellipse([x1 - 20, cy + dy - 5, x1 - 12, cy + dy + 5], fill=(95, 108, 118))

    elif "toren" in n:
        # Blue 1000L water tank
        dr.rounded_rectangle([cx - 22, y0 + 18, cx + 22, y1 - 12], radius=10, fill=(32, 92, 168), outline=(20, 56, 108), width=2)
        dr.rectangle([cx - 10, y0 + 12, cx + 10, y0 + 20], fill=(24, 68, 128))
        dr.text((cx - 18, cy - 2), "1000L", font=MI.F_TINY, fill=(255, 255, 255))

    elif "pompa" in n or "septic" in n:
        # Water pump / bio tank
        dr.rounded_rectangle([cx - 26, cy - 16, cx + 26, cy + 20], radius=12, fill=(46, 128, 110), outline=(28, 82, 70), width=2)
        dr.rectangle([cx - 10, cy - 24, cx + 10, cy - 14], fill=(70, 76, 84))

    elif "kabel" in n:
        # Cable roll
        col = (242, 242, 240) if "nym" in n else (48, 52, 58)
        dr.ellipse([cx - 28, cy - 28, cx + 28, cy + 28], fill=col, outline=(80, 86, 92), width=3)
        dr.ellipse([cx - 12, cy - 12, cx + 12, cy + 12], fill=(242, 240, 235), outline=(80, 86, 92), width=2)

    elif "lampu" in n or "led" in n:
        # LED Downlight / Panel / Batten with warm/cool glow
        glow = (255, 230, 160) if ("warm" in n or "3000" in n) else (228, 246, 255)
        dr.ellipse([cx - 26, cy - 26, cx + 26, cy + 26], fill=(245, 245, 248), outline=(90, 96, 104), width=3)
        dr.ellipse([cx - 18, cy - 18, cx + 18, cy + 18], fill=glow, outline=(190, 175, 130), width=1)
        lbl = "12W" if "12w" in n else "9W" if "9w" in n else "5W"
        dr.text((cx - 12, cy - 7), lbl, font=MI.F_TINY, fill=(40, 44, 50))

    elif "kartu" in n:
        # Hotel RFID Keycard Switch
        dr.rounded_rectangle([cx - 20, y0 + 16, cx + 20, y1 - 12], radius=5, fill=(248, 248, 250), outline=(80, 86, 94), width=2)
        dr.rounded_rectangle([cx - 13, y0 + 8, cx + 13, cy + 4], radius=3, fill=(186, 122, 54), outline=(120, 74, 28), width=2)
        dr.text((cx - 11, cy + 12), "40A", font=MI.F_TINY, fill=(40, 44, 50))

    elif "token" in n or "mcb" in n:
        # PLN Prepaid kWh Meter / MCB Box
        dr.rounded_rectangle([cx - 22, y0 + 12, cx + 22, y1 - 12], radius=5, fill=(236, 238, 242), outline=(72, 78, 86), width=2)
        dr.rectangle([cx - 15, y0 + 20, cx + 15, cy - 4], fill=(175, 212, 185), outline=(70, 90, 76), width=1)
        for r in range(2):
            for c in range(3):
                dr.rectangle([cx - 13 + c * 10, cy + 4 + r * 9, cx - 6 + c * 10, cy + 10 + r * 9], fill=(80, 86, 94))
    else:
        dr.rounded_rectangle([cx - 22, cy - 22, cx + 22, cy + 22], radius=6, fill=(180, 184, 190))


def build_catalog_pages(total_pages=11):
    """Split 66 items into 5 clean pages (up to 14 cards/page in a 2-column x 7-row grid)."""
    groups = [
        (7,  "07. KATALOG BELANJA MATERIAL (1/5): PONDASI, BETON & DINDING",
         "Satuan Asli Toko Bangunan  •  Pondasi Siap 2 Lantai, Besi Tulangan SNI, Bata Ringan Hebel & Plester",
         [r for r in EM.ROWS if r[0].startswith("1.") or r[0].startswith("2.")][:14]),
        (8,  "08. KATALOG BELANJA MATERIAL (2/5): DINDING, ATAP BAJA RINGAN & TANGGA",
         "Satuan Asli Toko Bangunan  •  Hebel, Roster, Baja Ringan C75, Spandek Pasir, Hollow Kanopi & Tangga",
         [r for r in EM.ROWS if r[0].startswith("1.") or r[0].startswith("2.")][14:] + [r for r in EM.ROWS if r[0].startswith("3.")]),
        (9,  "09. KATALOG BELANJA MATERIAL (3/5): KERAMIK LANTAI, PLAFON, PINTU & KACA",
         "Satuan Asli Toko Bangunan  •  Keramik Dus, Paving, Gypsum, Pintu Kamar/KM & Kaca Aluminium",
         [r for r in EM.ROWS if r[0].startswith("4.") or r[0].startswith("5.")]),
        (10, "10. KATALOG BELANJA MATERIAL (4/5): CAT, WATERPROOFING & PLUMBING SANITASI",
         "Satuan Asli Toko Bangunan  •  Pail Cat 20kg, Galon 5kg, Kloset, Pipa PVC 4m, Toren 1.000L & Septic Tank",
         [r for r in EM.ROWS if r[0].startswith("6.") or r[0].startswith("7.")]),
        (11, "11. KATALOG BELANJA MATERIAL (5/5): LISTRIK, LAMPU HEMAT DAYA, TOKEN & KARTU HOTEL",
         "Satuan Asli Toko Bangunan  •  Kabel NYM Roll 50m, LED Minimalis Hemat Watt, Token PLN & Saklar Kartu Hotel",
         [r for r in EM.ROWS if r[0].startswith("8.")]),
    ]

    saved_pages = []
    page_links = {}  # page_index (0-based) -> list of (rect_px, url)
    for pno, title, sub, items in groups:
        img, dr = MI.new_page(pno, total_pages, title, sub)
        links_this_page = []

        # 2 columns x 7 rows card grid
        margin_x = 40
        top_y = 122
        gap_x = 24
        gap_y = 14
        card_w = (W - 2 * margin_x - gap_x) // 2  # 908 px
        card_h = 152

        for idx, (cat, name, spec, qty, unit, pack, note, price) in enumerate(items):
            col = idx % 2
            row = idx // 2
            cx0 = margin_x + col * (card_w + gap_x)
            cy0 = top_y + row * (card_h + gap_y)
            cx1 = cx0 + card_w
            cy1 = cy0 + card_h
            sub = qty * price

            # Card container
            dr.rounded_rectangle([cx0, cy0, cx1, cy1], radius=10, fill=MI.C_CARD, outline=MI.C_LINE, width=2)

            # Left material illustration box (104 x 104)
            draw_material_icon(dr, (cx0 + 14, cy0 + 24, cx0 + 118, cy0 + 128), name, spec)

            # Right-side quantity + marketplace price + subtotal badge
            q_box_w = 215
            dr.rounded_rectangle([cx1 - q_box_w - 14, cy0 + 12, cx1 - 14, cy1 - 12], radius=8, fill=(246, 241, 234), outline=MI.C_ACCENT, width=2)
            dr.text((cx1 - q_box_w - 2, cy0 + 18), f"BELI: {qty} {unit}", font=MI.F_H3, fill=MI.C_ARROW)
            dr.text((cx1 - q_box_w - 2, cy0 + 44), f"@ {EM.rp(price)}", font=MI.F_SMALL, fill=MI.C_MUTED)
            dr.line([(cx1 - q_box_w - 4, cy0 + 68), (cx1 - 24, cy0 + 68)], fill=MI.C_LINE, width=1)
            dr.text((cx1 - q_box_w - 2, cy0 + 74), "SUBTOTAL:", font=MI.F_TINY, fill=MI.C_MUTED)
            dr.text((cx1 - q_box_w - 2, cy0 + 93), EM.rp(sub), font=MI.F_H2, fill=MI.C_DARK)

            # Middle text details + clickable Shopee & Tokopedia pills
            tx = cx0 + 134
            max_tw = card_w - 134 - q_box_w - 28
            dr.text((tx, cy0 + 12), name, font=MI.F_H2, fill=MI.C_DARK)
            dr.text((tx, cy0 + 40), f"Ukuran/Spek : {spec}", font=MI.F_SMALL, fill=MI.C_TEXT)
            dr.text((tx, cy0 + 62), f"Bentuk Toko : {pack}", font=MI.F_SMALL, fill=MI.C_TEAL)
            note_lines = textwrap.wrap(f"Pakai: {note}", width=int(max_tw / 7.5))[:1]
            if note_lines:
                dr.text((tx, cy0 + 84), note_lines[0], font=MI.F_SMALL, fill=MI.C_MUTED)

            # Clickable Marketplace Pills (Shopee Orange + Tokopedia Green)
            sh_url, tp_url = EM.mk_links(name)
            btn_y0, btn_y1 = cy0 + 112, cy0 + 140
            sh_rect = (tx, btn_y0, tx + 132, btn_y1)
            tp_rect = (tx + 144, btn_y0, tx + 296, btn_y1)
            dr.rounded_rectangle(sh_rect, radius=6, fill=(238, 77, 45))
            dr.text((tx + 18, btn_y0 + 6), "Cek Shopee >", font=MI.F_TINY, fill=(255, 255, 255))
            dr.rounded_rectangle(tp_rect, radius=6, fill=(3, 152, 24))
            dr.text((tx + 160, btn_y0 + 6), "Cek Tokopedia >", font=MI.F_TINY, fill=(255, 255, 255))
            links_this_page.append((sh_rect, sh_url))
            links_this_page.append((tp_rect, tp_url))

        # On Page 11 (last page, 11 items = 6 rows, leaving bottom row free), add the Grand Total summary banner!
        if pno == 11:
            total_mat = sum(r[3] * r[7] for r in EM.ROWS)
            upah = 108 * 700_000
            grand = total_mat + upah
            cadangan = 300_000_000 - grand
            by0 = top_y + 6 * (card_h + gap_y) + 4
            dr.rounded_rectangle([margin_x, by0, W - margin_x, H - 72], radius=10, fill=MI.C_DARK)
            dr.text((margin_x + 24, by0 + 14), "TOTAL KESELURUHAN BELANJA MATERIAL (66 ITEM) + UPAH BORONGAN — VERSI 2 (108 m²)", font=MI.F_H2, fill=(255, 215, 140))
            cards = [
                ("Total Belanja Material (66 Item)", EM.rp(total_mat), (42, 50, 60)),
                ("Upah Borongan (108 m² × Rp 700rb)", EM.rp(upah), (42, 50, 60)),
                ("GRAND TOTAL (MATERIAL + UPAH)", EM.rp(grand), MI.C_ACCENT),
                ("Sisa Cadangan dari Budget 300 Jt", EM.rp(cadangan), MI.C_TEAL),
            ]
            bx = margin_x + 24
            bw = 432
            for lbl, val, bgc in cards:
                dr.rounded_rectangle([bx, by0 + 54, bx + bw, by0 + 146], radius=8, fill=bgc)
                dr.text((bx + 16, by0 + 66), lbl, font=MI.F_SMALL, fill=(235, 232, 226))
                dr.text((bx + 16, by0 + 96), val, font=MI.F_TITLE, fill=(255, 255, 255))
                bx += bw + 18

        fname = f"{pno:02d}_Katalog_Material_Bagian_{pno-6}.png"
        out_path = os.path.join(OUT_DIR, fname)
        img.save(out_path, quality=95)
        print(f"[saved] {out_path} ({len(items)} items)")
        saved_pages.append((img, out_path))
        page_links[pno - 1] = links_this_page

    return saved_pages, page_links


def main():
    # Update page badges on pages 1-6 to "HALAMAN X / 11" so the whole 11-page book is numbered seamlessly!
    orig_new_page = MI.new_page

    def patched_new_page(page_no, _total_pages, title, subtitle):
        return orig_new_page(page_no, 11, title, subtitle)

    MI.new_page = patched_new_page

    pages_1_6 = []
    for fn in (MI.page_1, MI.page_2, MI.page_3, MI.page_4, MI.page_5, MI.page_6):
        im, p = fn()
        pages_1_6.append(im)

    MI.new_page = orig_new_page
    catalog_res, page_links = build_catalog_pages(total_pages=11)
    catalog_pages = [im for im, _ in catalog_res]

    all_pages = pages_1_6 + catalog_pages
    pdf_path = os.path.join(PROJ, "Buku_Spesifikasi_Material_Kos_V2.pdf")
    tmp_pdf = os.path.join(PROJ, "_tmp_book.pdf")
    all_pages[0].save(tmp_pdf, "PDF", resolution=150.0, save_all=True, append_images=all_pages[1:])

    # Inject real clickable PDF URI link annotations on Pages 7–11 using pypdf
    from pypdf import PdfReader, PdfWriter
    from pypdf.annotations import Link

    reader = PdfReader(tmp_pdf)
    writer = PdfWriter()
    scale = 72.0 / 150.0
    total_links = 0
    for pidx, page in enumerate(reader.pages):
        writer.add_page(page)
        for (x0, y0, x1, y1), url in page_links.get(pidx, []):
            pdf_rect = (x0 * scale, (H - y1) * scale, x1 * scale, (H - y0) * scale)
            writer.add_annotation(page_number=pidx, annotation=Link(rect=pdf_rect, url=url))
            total_links += 1

    with open(pdf_path, "wb") as f:
        writer.write(f)
    os.remove(tmp_pdf)
    print(f"[saved 11-page interactive PDF book] {pdf_path} ({total_links} clickable marketplace links)")


if __name__ == "__main__":
    main()
