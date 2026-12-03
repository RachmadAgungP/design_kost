"""
Export Daftar Belanja Material Lengkap + Harga Patokan Marketplace (Tokopedia/Shopee)
+ Subtotal Otomatis & Grand Total untuk Kos-Kosan Versi 2 (108 m2)
ke format Markdown (.md) dan Excel-ready CSV (.csv).
"""
import csv
import os
import urllib.parse

PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# (Kategori, Nama Material, Ukuran / Spesifikasi, Qty_num, Satuan Toko, Bentuk Kemasan, Keterangan, Harga_Satuan_Rp)
ROWS = [
    # 1. PONDASI & BETON STRUKTUR (SIAP 2 LANTAI)
    ("1. Pondasi & Beton Struktur", "Batu Kali Belah", "Batu belah pondasi", 14, "m3 (kubik)", "2 Truk Dump / Colt Diesel (@ ~7 m3)", "Pondasi menerus keliling & sekat ~70 m1", 280_000),
    ("1. Pondasi & Beton Struktur", "Pasir Pasang / Urug", "Pasir ayakan / pasang", 16, "m3 (kubik)", "2–3 Truk Colt Diesel (@ ~6–7 m3)", "Adukan pondasi, pasang keramik & plester", 275_000),
    ("1. Pondasi & Beton Struktur", "Pasir Beton (Cor)", "Pasir kasar hitam (Cor)", 9, "m3 (kubik)", "1,5 Truk Colt Diesel / 3 Engkel", "Cor 12 footplat, sloof, kolom & balok", 320_000),
    ("1. Pondasi & Beton Struktur", "Batu Split / Kerikil Cor", "Ukuran 1/2 (10–20 mm)", 11, "m3 (kubik)", "2 Truk Colt Diesel (@ ~6 m3)", "Campuran cor beton K-225 struktur L1", 310_000),
    ("1. Pondasi & Beton Struktur", "Semen Portland (PC)", "Sak 50 kg (Tiga Roda/Gresik/Holcim)", 145, "sak", "Sak kertas 50 kg (atau ~180 sak @ 40 kg)", "Pondasi, cor beton, plester & pasang keramik", 78_000),
    ("1. Pondasi & Beton Struktur", "Besi Beton Ulir D12", "Diameter 12 mm, panjang 12 m (SNI Full)", 68, "batang", "Batangan 12 m (ditekuk U saat kirim)", "Tulangan utama 12 footplat, sloof, 12 kolom & ring balok", 145_000),
    ("1. Pondasi & Beton Struktur", "Besi Beton Polos Ø10", "Diameter 10 mm, panjang 12 m (SNI Full)", 28, "batang", "Batangan 12 m", "Tulangan dak toren belakang & balok praktis", 98_000),
    ("1. Pondasi & Beton Struktur", "Besi Beton Polos Ø8", "Diameter 8 mm, panjang 12 m (SNI Full)", 55, "batang", "Batangan 12 m", "Begel / sengkang kolom, sloof & ring balok (jarak 15 cm)", 62_000),
    ("1. Pondasi & Beton Struktur", "Kawat Bendrat (Ikat Besi)", "Kawat baja lunak BWG 21", 18, "kg", "Kiloan / 1 roll utuh (~20 kg)", "Pengikat rangkaian besi tulangan", 24_000),
    ("1. Pondasi & Beton Struktur", "Triplek Bekisting", "Tebal 9 mm, ukuran 122 × 244 cm", 14, "lembar", "Lembaran 122 × 244 cm", "Cetakan cor kolom, sloof & ring balok", 115_000),
    ("1. Pondasi & Beton Struktur", "Kayu Kaso Bekisting", "Ukuran 4 × 6 cm, panjang 4 m", 45, "batang", "Batangan 4 m (~7–8 ikat @ 6 btg)", "Penopang & rangka cetakan cor", 32_000),
    ("1. Pondasi & Beton Struktur", "Paku Campuran", "Ukuran 5 cm, 7 cm & 10 cm", 12, "kg", "Kiloan / dus kecil per ukuran", "Bekisting, bowplank & kerja kayu", 22_000),

    # 2. DINDING BATA RINGAN, PLESTER & ACI
    ("2. Dinding & Plester", "Bata Ringan / Hebel", "60 × 20 × 10 cm (1 m3 = 83 buah)", 26, "m3 (kubik)", "2 DO Pabrik (25,2 m3) + 1 m3 ecer (~2.160 bh)", "Seluruh dinding L1, sekat 5 kamar, 5 KM, parapet & pagar", 600_000),
    ("2. Dinding & Plester", "Mortar Perekat Hebel", "Sak 40 kg (MU-380 / Drymix)", 26, "sak", "Sak 40 kg (1 sak utk ~10 m2 dinding)", "Lem tipis pemasangan bata ringan", 92_000),
    ("2. Dinding & Plester", "Mortar Acian Instan (Opsional)", "Sak 40 kg (MU-200 / Aplus)", 22, "sak", "Sak 40 kg (bisa diganti semen PC biasa)", "Acian dinding halus 2 sisi (~435 m2)", 98_000),
    ("2. Dinding & Plester", "Roster Beton Minimalis", "Ukuran 20 × 20 × 10 cm", 100, "buah", "Satuan per buah (palet / eceran)", "Ventilasi bagian atas pagar samping kanan", 16_000),
    ("2. Dinding & Plester", "Batu Alam Andesit Bakar", "Ukuran 30 × 30 cm, tebal 1,5 cm", 3, "m2", "Per m2 / 3 dus (isi 11 keping/m2)", "Plinth bawah kaca depan toko", 165_000),

    # 3. ATAP BAJA RINGAN, KANOPI & TANGGA
    ("3. Atap, Baja & Tangga", "Baja Ringan Kanal C 75.75", "Tebal 0,75 mm, panjang 6 m (AZ100)", 48, "batang", "Batangan panjang 6 m", "Kuda-kuda & rangka atap utama (~115 m2)", 110_000),
    ("3. Atap, Baja & Tangga", "Reng Baja Ringan", "Tebal 0,45 mm, panjang 6 m", 55, "batang", "Batangan panjang 6 m", "Dudukan lembar atap spandek", 48_000),
    ("3. Atap, Baja & Tangga", "Atap Spandek Pasir", "Tebal 0,35 mm, lebar 1 m × panjang 6 m", 21, "lembar", "Lembaran panjang 6 m (~Rp 60rb/m)", "Atap utama di balik parapet (bisa dipakai ulang di L2)", 360_000),
    ("3. Atap, Baja & Tangga", "Sekrup Baja Ringan & Roofing", "Self-drilling 10×16 & Roofing karet 5 cm", 3, "kotak", "Kotak / dus (@ 500–1.000 pcs)", "Pengikat rangka baja ringan & spandek", 165_000),
    ("3. Atap, Baja & Tangga", "Talang Air PVC / Galvalum", "Lebar 15–20 cm, panjang 4 m", 6, "batang", "Batangan 4 m (+ 2 corong & 18 gantungan)", "Saluran air hujan tepi kanan atap", 115_000),
    ("3. Atap, Baja & Tangga", "Besi Hollow Galvanis 40×80", "Tebal 1,4 mm, panjang 6 m", 8, "batang", "Batangan panjang 6 m", "Balok utama kanopi parkir motor samping", 255_000),
    ("3. Atap, Baja & Tangga", "Besi Hollow Galvanis 40×40", "Tebal 1,4 mm, panjang 6 m", 12, "batang", "Batangan panjang 6 m", "Usuk kanopi parkir, gerbang samping & handrail tangga", 155_000),
    ("3. Atap, Baja & Tangga", "Polycarbonate / SolarFlat Clear", "Tebal 3 mm, lebar 2,1 m (atau 1,22 m)", 15, "m2", "Per m2 / 1 roll (2,1 × 11,8 m)", "Penutup atap kanopi parkir motor (~14 m2)", 230_000),
    ("3. Atap, Baja & Tangga", "Baja UNP 100 / Hollow 50×100", "Tebal 1,8 mm, panjang 6 m", 3, "batang", "Batangan panjang 6 m", "Stringer (rangka miring) tangga servis belakang", 420_000),
    ("3. Atap, Baja & Tangga", "Papan Tangga Kayu / GRC 20mm", "Kayu kamper / GRC Board 20 mm", 15, "pcs", "Potongan 80 × 25 cm (atau 2 lbr GRC utuh)", "15 anak tangga servis belakang (lebar 0,8 m)", 85_000),
    ("3. Atap, Baja & Tangga", "Kisi-Kisi Kayu WPC Outdoor", "Profil 5 × 10 cm, panjang 2,9 m (Warm Teak)", 14, "batang", "Batangan panjang 2,9 m", "Aksen kisi fasad depan & plafon bawah kanopi", 165_000),

    # 4. LANTAI KERAMIK, KM DALAM & PAVING
    ("4. Lantai & Keramik", "Keramik Lantai Kamar & Koridor", "40 × 40 cm Cream (1 dus = 6 kpg = 0,96 m2)", 92, "dus", "Kardus / dus (+5% cadangan potong)", "5 kamar (60 m2) + koridor (23,3 m2)", 68_000),
    ("4. Lantai & Keramik", "Keramik / Granit Lantai Toko", "60 × 60 cm Terang (1 dus = 4 kpg = 1,44 m2)", 18, "dus", "Kardus / dus (+5% cadangan)", "Lantai toko warung/print/ATK (23,4 m2)", 145_000),
    ("4. Lantai & Keramik", "Keramik Lantai KM Anti-Slip", "30 × 30 cm Kasar (1 dus = 11 kpg = 0,99 m2)", 12, "dus", "Kardus / dus", "Lantai 5 kamar mandi dalam (~10 m2)", 65_000),
    ("4. Lantai & Keramik", "Keramik Dinding KM Dalam", "30 × 60 cm (1 dus = 5–6 kpg ≈ 1 m2)", 58, "dus", "Kardus / dus", "Dinding 5 KM dalam setinggi 1,8–2,0 m (~55 m2)", 75_000),
    ("4. Lantai & Keramik", "Tepung Nat Keramik", "Kemasan 1 kg (AM / Sika, anti jamur)", 14, "bungkus", "Plastik / bungkus 1 kg", "Pengisi celah keramik lantai & dinding KM", 20_000),
    ("4. Lantai & Keramik", "Paving Block (Opsional Rabat)", "Tebal 6 cm K-300 (1 m2 = 44 buah)", 35, "m2", "Per m2 (~1.540 buah) kirim truk", "Area parkir motor samping & apron depan", 95_000),

    # 5. PLAFON, PINTU, JENDELA & KACA
    ("5. Plafon, Pintu & Kaca", "Papan Gypsum 9 mm", "Ukuran 120 × 240 cm (2,88 m2/lembar)", 40, "lembar", "Lembaran 120 × 240 cm (Knauf/Elephant)", "Plafon seluruh ruangan L1 (~108 m2)", 68_000),
    ("5. Plafon, Pintu & Kaca", "Hollow Galvalum Plafon 2×4 & 4×4", "Panjang 4 m, tebal 0,30 mm", 75, "batang", "Batangan panjang 4 m (per ikat)", "Rangka gantung plafon gypsum", 24_000),
    ("5. Plafon, Pintu & Kaca", "Kompon Gypsum + Kasa + Sekrup", "Kompon 20 kg + Kasa 45 m + Sekrup", 4, "sak", "Sak 20 kg (+ 3 roll kasa + 2 kotak sekrup)", "Penutup sambungan plafon agar mulus", 115_000),
    ("5. Plafon, Pintu & Kaca", "Pintu Kamar Kos + Kusen", "85 × 210 cm (Daun HPL + Kusen Alum Hitam)", 5, "unit", "Set jadi pabrikasi (+ engsel & kunci)", "5 pintu utama kamar kos", 1_550_000),
    ("5. Plafon, Pintu & Kaca", "Jendela Kamar Kos + Kaca 5mm", "120 × 145 cm (Alum Hitam 3 inch + Kaca 5mm)", 5, "unit", "Unit jadi bengkel aluminium", "5 jendela depan kamar kos", 950_000),
    ("5. Plafon, Pintu & Kaca", "Pintu KM Dalam + Boven Kaca Es", "Pintu PVC 65×200 + Boven 80×45 Kaca Es 5mm", 5, "set", "Set pintu PVC tebal + boven aluminium", "5 kamar mandi dalam (anti air & privasi terjaga)", 720_000),
    ("5. Plafon, Pintu & Kaca", "Fasad Kaca Depan & Pintu Toko", "Alum Hitam 3 inch + Kaca Polos/Tempered 8mm", 1, "set (~11 m2)", "Pabrikasi bengkel kaca (4,9 × 2,6 m)", "Etalase kaca & pintu kaca depan toko", 11_500_000),
    ("5. Plafon, Pintu & Kaca", "Jendela Samping Toko", "200 × 115 cm (Alum Hitam + Kaca 5mm)", 1, "unit", "Unit jadi bengkel aluminium", "Kontrol area parkir dari dalam toko", 1_450_000),

    # 6. CAT & WATERPROOFING
    ("6. Cat & Pelapis", "Cat Dasar / Alkali Sealer", "Kemasan Pail 20 kg (Catylac / Nippon)", 2, "pail (20 kg)", "Ember / Pail besar 20 kg", "1 lapis dasar seluruh dinding sebelum cat warna", 680_000),
    ("6. Cat & Pelapis", "Cat Interior Warm Cream", "Pail 20 kg (Dulux Catylac / Nippon Vinilex)", 3, "pail (20 kg)", "Ember / Pail besar 20 kg", "Dinding dalam 5 kamar, toko & plafon", 780_000),
    ("6. Cat & Pelapis", "Cat Eksterior Warm Cream", "Pail 20 kg (Catylac Eksterior / Weatherbond)", 2, "pail (20 kg)", "Ember / Pail besar 20 kg", "Dinding luar fasad, koridor & pagar samping", 1_250_000),
    ("6. Cat & Pelapis", "Cat Eksterior Charcoal Matte", "Galon 5 kg (RAL 7016 / Abu Tua)", 2, "galon (5 kg)", "Galon plastik 5 kg (total 10 kg)", "Frame fasad depan, kolom & coping parapet", 340_000),
    ("6. Cat & Pelapis", "Cat Dasar Besi + Hitam Doff", "Kaleng 1 kg (Zinc Chromate + Cat Besi)", 4, "kaleng (1 kg)", "2 kaleng primer + 2 kaleng hitam doff + thinner", "Kanopi parkir, tangga belakang & gerbang", 85_000),
    ("6. Cat & Pelapis", "Waterproofing Dak + Serat", "Pail 20 kg (Aquaproof / Sika) + Serat Fiber", 1, "pail (20 kg)", "1 Pail 20 kg + 1 roll membran/serat", "Pelapis anti bocor dak toren & talang beton", 1_150_000),

    # 7. PLUMBING, SANITASI & AIR BERSIH
    ("7. Plumbing & Sanitasi", "Kloset (Jongkok/Duduk Ekonomis)", "Toto / Ina / Volk", 5, "unit", "Unit keramik (+ jet shower / gayung)", "5 kamar mandi dalam", 950_000),
    ("7. Plumbing & Sanitasi", "Shower, Kran & Floor Drain", "Stainless / Kuningan + Saringan Anti Kecoa", 5, "set", "Set aksesoris KM (5 shower, 5 kran, 5 drain)", "5 kamar mandi dalam", 320_000),
    ("7. Plumbing & Sanitasi", "Pipa PVC Air Bersih 1/2\" & 3/4\"", "Tipe AW (Rucika/Wavin), panjang 4 m", 22, "batang", "Batangan 4 m (14 btg 1/2\" + 8 btg 3/4\")", "Distribusi air dari toren ke 5 KM & toko", 38_000),
    ("7. Plumbing & Sanitasi", "Pipa PVC Air Kotor 3\" & 4\"", "Tipe D / AW, panjang 4 m", 18, "batang", "Batangan 4 m (10 btg 3\" + 8 btg 4\")", "Pembuangan air sabun & kloset ke septic tank", 115_000),
    ("7. Plumbing & Sanitasi", "Fitting PVC (Elbow/Tee/Lem)", "Ukuran 1/2\" s/d 4\" + Lem Isarplas", 1, "paket", "Eceran toko (~60 elbow/tee + 3 kaleng lem)", "Sambungan seluruh instalasi pipa", 950_000),
    ("7. Plumbing & Sanitasi", "Toren Air + Otomatis Radar", "Kapasitas 1.000 Liter (Penguin TB 110)", 1, "unit", "Tangki PE utuh + pelampung otomatis", "Di atas dak beton belakang", 2_700_000),
    ("7. Plumbing & Sanitasi", "Pompa Air + Bio Septic Tank", "Pompa Shimizu + Bio Septic 1.500–2.000L", 1, "set", "1 unit pompa + 1 tangki bio septic/bata", "Kebutuhan air & limbah 5 kamar + toko", 4_800_000),

    # 8. LISTRIK, LAMPU HEMAT DAYA, TOKEN & KARTU HOTEL
    ("8. Listrik, Lampu & Token", "Kabel NYM 2×1,5 mm2 (Lampu)", "SNI (Supreme / Eterna), roll 50 m", 3, "roll (50 m)", "Gulungan / roll 50 meter (total 150 m)", "Jalur seluruh titik lampu kamar, koridor & toko", 820_000),
    ("8. Listrik, Lampu & Token", "Kabel NYM 3×2,5 mm2 (Stopkontak)", "SNI (Supreme / Eterna), roll 50 m", 4, "roll (50 m)", "Gulungan / roll 50 meter (total 200 m)", "Jalur stopkontak kamar, AC, printer & kulkas toko", 1_250_000),
    ("8. Listrik, Lampu & Token", "Pipa Conduit Listrik 20 mm", "Clipsal / Boss, panjang 2,9 m", 55, "batang", "Batangan 2,9 m (+ klem, T-dos & inbow dus)", "Pelindung kabel tanam di dinding & plafon", 16_000),
    ("8. Listrik, Lampu & Token", "Lampu LED Downlight 9W (Kamar)", "Philips Meson 9W 4 inch 6500K", 5, "buah", "Kotak satuan (Official Store)", "Lampu utama 5 kamar 3×4m (~900 lumen, hemat)", 85_000),
    ("8. Listrik, Lampu & Token", "Lampu LED Downlight 5W IP44", "Waterproof 4000K Neutral White", 5, "buah", "Kotak satuan (5 KM dalam)", "Tahan uap air kamar mandi", 75_000),
    ("8. Listrik, Lampu & Token", "Lampu LED Panel/Downlight 12W", "Philips 12W 6 inch 6500K Cool Daylight", 4, "buah", "Kotak satuan (Toko depan)", "Penerangan terang merata utk toko & print", 115_000),
    ("8. Listrik, Lampu & Token", "Lampu Downlight 5W & Sconce 4W", "Warm White 3000K (Koridor & Kanopi)", 15, "buah", "10 downlight 5W + 5 lampu dinding 4W", "Koridor depan kamar & kanopi depan toko", 75_000),
    ("8. Listrik, Lampu & Token", "LED Batten 9W & LED Strip 12V", "2× Batten 9W (Parkir) + 1 set Strip 18W", 3, "set", "2 batang Batten 60 cm + 1 roll Strip 5 m + trafo", "Parkir motor samping & papan nama toko", 140_000),
    ("8. Listrik, Lampu & Token", "Saklar Kartu Listrik Hotel 40A", "Keycard Switch RFID 40A + 2 Kartu/kamar", 5, "set", "Set kotak (saklar + kartu RFID)", "Dipasang di tiap kamar dekat pintu masuk", 210_000),
    ("8. Listrik, Lampu & Token", "MCB, Box MCB, Saklar & Stopkontak", "Schneider / Panasonic (6 MCB + 18 stopkontak)", 1, "paket", "Satuan / kotak di toko listrik", "Pengaman per kamar & toko", 1_850_000),
    ("8. Listrik, Lampu & Token", "Pasang Baru Token PLN (Resmi)", "5× 1.300 VA (Kamar) + 1× 1.300 VA (Toko)", 6, "titik", "Pendaftaran PLN Mobile (+ SLO & NIDI)", "Meteran prabayar terpisah tiap kamar & toko", 1_850_000),
]


def rp(v):
    return f"Rp {v:,.0f}".replace(",", ".")


def mk_links(name):
    n = name.lower()
    kw_map = {
        "batu kali": "batu kali belah pondasi 1 truk",
        "pasir pasang": "pasir pasang cor bangunan 1 rit",
        "pasir beton": "pasir beton cor hitam 1 rit",
        "batu split": "batu split 1/2 cor beton",
        "semen portland": "semen tiga roda 50kg",
        "besi beton ulir": "besi beton ulir 12mm sni full 12m",
        "besi beton polos ø10": "besi beton polos 10mm sni full 12m",
        "besi beton polos ø8": "besi beton polos 8mm sni full 12m",
        "kawat bendrat": "kawat bendrat ikat besi 1kg",
        "triplek bekisting": "triplek 9mm 122x244",
        "kayu kaso": "kayu kaso 4x6 panjang 4m",
        "paku campuran": "paku kayu bangunan 5cm 7cm 10cm 1kg",
        "bata ringan": "bata ringan hebel 10cm 1 m3",
        "mortar perekat": "mortar perekat hebel mu 380 40kg",
        "mortar acian": "mortar acian instan mu 200 40kg",
        "roster beton": "roster beton minimalis 20x20",
        "batu alam andesit": "batu alam andesit bakar 30x30",
        "baja ringan kanal c": "baja ringan kanal c 75 0.75mm 6m",
        "reng baja ringan": "reng baja ringan 0.45mm 6m",
        "atap spandek pasir": "atap spandek pasir 0.35mm",
        "sekrup baja ringan": "sekrup baja ringan roofing 1000pcs",
        "talang air": "talang air pvc kotak 4m",
        "besi hollow galvanis 40×80": "besi hollow galvanis 40x80 1.4mm 6m",
        "besi hollow galvanis 40×40": "besi hollow galvanis 40x40 1.4mm 6m",
        "polycarbonate": "atap solarflat polycarbonate clear 3mm",
        "baja unp 100": "baja kanal unp 100 6m",
        "papan tangga": "grc board 20mm papan tangga",
        "kisi-kisi kayu wpc": "wpc kisi kisi outdoor 5x10 wood",
        "keramik lantai kamar": "keramik lantai 40x40 cream polos",
        "keramik / granit lantai toko": "granit lantai 60x60 cream polos",
        "keramik lantai km": "keramik lantai kamar mandi 30x30 anti slip",
        "keramik dinding km": "keramik dinding kamar mandi 30x60",
        "tepung nat keramik": "nat keramik am 50 1kg anti jamur",
        "paving block": "paving block k300 tebal 6cm",
        "papan gypsum": "papan gypsum 9mm knauf 120x240",
        "hollow galvalum plafon": "besi hollow galvalum plafon 2x4 4m",
        "kompon gypsum": "kompon gypsum aplus 20kg",
        "pintu kamar kos": "pintu kamar hpl kusen aluminium 85x210",
        "jendela kamar kos": "jendela aluminium hitam kaca 5mm 120x145",
        "pintu km dalam": "pintu kamar mandi pvc tebal 65x200",
        "fasad kaca depan": "pintu kaca aluminium hitam 8mm toko",
        "jendela samping toko": "jendela aluminium hitam kaca 5mm",
        "cat dasar / alkali": "cat dasar alkali sealer 20kg dulux catylac",
        "cat interior warm cream": "cat tembok interior 20kg cream dulux catylac",
        "cat eksterior warm cream": "cat eksterior 20kg cream dulux catylac weatherbond",
        "cat eksterior charcoal": "cat eksterior abu tua charcoal 5kg",
        "cat dasar besi": "cat besi hitam doff zinc chromate 1kg",
        "waterproofing dak": "aquaproof sika waterproofing 20kg",
        "kloset": "kloset duduk jongkok toto ina",
        "shower, kran": "set shower kamar mandi kran floor drain",
        "pipa pvc air bersih": "pipa pvc rucika aw 1/2 3/4 4m",
        "pipa pvc air kotor": "pipa pvc rucika 3 inch 4 inch 4m",
        "fitting pvc": "elbow tee pvc rucika lem isarplas",
        "toren air": "toren tangki air penguin 1000 liter tb 110",
        "pompa air": "pompa air shimizu bio septic tank 1500l",
        "kabel nym 2×1,5": "kabel nym 2x1.5 supreme eterna 50m",
        "kabel nym 3×2,5": "kabel nym 3x2.5 supreme eterna 50m",
        "pipa conduit": "pipa conduit listrik 20mm clipsal boss",
        "lampu led downlight 9w": "lampu led downlight philips meson 9w 6500k",
        "lampu led downlight 5w": "lampu led downlight waterproof ip44 5w",
        "lampu led panel/downlight 12w": "lampu led downlight philips 12w 6500k",
        "lampu downlight 5w & sconce": "lampu dinding outdoor sconce 4w warm white",
        "led batten 9w": "lampu led batten 9w led strip 12v warm",
        "saklar kartu listrik hotel": "saklar kartu hotel keycard switch rfid 40a",
        "mcb, box mcb": "mcb schneider stopkontak saklar panasonic",
        "pasang baru token pln": "meteran token listrik pln prabayar",
    }
    kw = name
    for k, v in kw_map.items():
        if k in n:
            kw = v
            break
    q = urllib.parse.quote(kw)
    return f"https://shopee.co.id/search?keyword={q}", f"https://www.tokopedia.com/search?q={q}"


def main():
    cat_totals = {}
    total_mat = 0
    for r in ROWS:
        sub = r[3] * r[7]
        cat_totals[r[0]] = cat_totals.get(r[0], 0) + sub
        total_mat += sub

    upah = 108 * 700_000  # 108 m2 x Rp 700.000/m2
    grand_total = total_mat + upah

    # 1. Write Excel-ready CSV with exact numeric prices & totals
    csv_path = os.path.join(PROJ, "Daftar_Belanja_Material_Toko_V2.csv")
    with open(csv_path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["Kategori", "Nama Material", "Ukuran / Spesifikasi", "Jumlah", "Satuan Toko", "Bentuk Kemasan", "Harga Satuan (Rp)", "Subtotal (Rp)", "Keterangan Pemakaian", "Link Shopee", "Link Tokopedia"])
        for cat, name, spec, qty, unit, pack, note, price in ROWS:
            sh, tp = mk_links(name)
            w.writerow([cat, name, spec, qty, unit, pack, price, qty * price, note, sh, tp])
        w.writerow([])
        w.writerow(["RINGKASAN", "Total Belanja Material (66 Item)", "", "", "", "", "", total_mat, "Patokan harga pasar Tokopedia & Shopee", "", ""])
        w.writerow(["RINGKASAN", "Upah Borongan Tenaga Kerja (108 m2)", "Rp 700.000 / m2", 108, "m2", "Borongan tukang", 700_000, upah, "Belum termasuk furnitur kamar/toko", "", ""])
        w.writerow(["RINGKASAN", "GRAND TOTAL ESTIMASI (MATERIAL + UPAH)", "", "", "", "", "", grand_total, f"~Rp {grand_total/108:,.0f} / m2", "", ""])

    # 2. Write Markdown with prices, category subtotals & grand total
    md_lines = [
        "# Daftar Belanja Material, Harga Marketplace & Total — Kos-Kosan Versi 2",
        "",
        "Rincian **66 item material** untuk **Kos-Kosan 20m × 7m Versi 2** (*1 Lantai Siap Tumbuh, `108 m²`, 5 kamar `3×4m` + 5 KM dalam + 1 toko warung/print/ATK + parkir motor samping + token PLN & kartu hotel*), lengkap dengan **harga patokan pasar Tokopedia & Shopee**, **subtotal otomatis**, dan **link klik langsung**.",
        "",
        "> **File Excel / Spreadsheet (siap edit harga lokal):** [Daftar_Belanja_Material_Toko_V2.csv](file:///C:/Users/Intel%20Pc%20Gaming/.gemini/antigravity/scratch/kos-kosan-20x7/Daftar_Belanja_Material_Toko_V2.csv)",
        "",
        "## Ringkasan Total Biaya (Berdasarkan Harga Patokan Marketplace)",
        "| Kategori | Subtotal (Rp) |",
        "|---|---:|",
    ]
    for cat, sub in cat_totals.items():
        md_lines.append(f"| {cat} | {rp(sub)} |")
    md_lines.extend([
        f"| **TOTAL BELANJA MATERIAL (66 ITEM)** | **{rp(total_mat)}** |",
        f"| **Upah Borongan Tenaga Kerja** (`108 m² × Rp 700.000`) | **{rp(upah)}** |",
        f"| **GRAND TOTAL ESTIMASI KESELURUHAN** | **{rp(grand_total)}** |",
        f"| *Rata-rata biaya per m² (`108 m²`)* | *{rp(grand_total / 108)} / m²* |",
        "",
        "> [!NOTE]",
        "> Harga satuan di bawah mengacu pada **kisaran rata-rata pasaran Tokopedia & Shopee (Jawa/Jabodetabek)**. Untuk barang berat (pasir, batu, split, semen, besi, hebel), harga di toko bangunan lokal terdekat sering bisa lebih hemat **5–10%** karena bebas ongkir jarak jauh.",
        "",
    ])

    cur_cat = None
    for cat, name, spec, qty, unit, pack, note, price in ROWS:
        if cat != cur_cat:
            if cur_cat is not None:
                md_lines.append(f"| **Subtotal {cur_cat}** | | | | | **{rp(cat_totals[cur_cat])}** | |")
                md_lines.append("")
            cur_cat = cat
            md_lines.append(f"## {cat}")
            md_lines.append("| Nama Material | Ukuran / Kemasan Toko | Jml | Satuan | Harga Satuan | Subtotal | Link Marketplace |")
            md_lines.append("|---|---|---:|---|---:|---:|---|")
        sh, tp = mk_links(name)
        md_lines.append(f"| **{name}** | {spec} *(Kemasan: {pack})* | **{qty}** | {unit} | {rp(price)} | **{rp(qty * price)}** | [Shopee]({sh}) • [Tokopedia]({tp}) |")
    md_lines.append(f"| **Subtotal {cur_cat}** | | | | | **{rp(cat_totals[cur_cat])}** | |")

    md_text = "\n".join(md_lines)
    md_proj = os.path.join(PROJ, "Daftar_Belanja_Material_Toko_V2.md")
    with open(md_proj, "w", encoding="utf-8") as f:
        f.write(md_text)

    print(f"Total Material: {rp(total_mat)}")
    print(f"Upah Tenaga   : {rp(upah)}")
    print(f"GRAND TOTAL   : {rp(grand_total)} ({rp(grand_total/108)}/m2)")
    for k, v in cat_totals.items():
        print(f"  {k}: {rp(v)}")


if __name__ == "__main__":
    main()
