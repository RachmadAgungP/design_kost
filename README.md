# Desain 3D, Denah 2D & RAB — Kos-Kosan Minimalis Modern 20m × 7m

Dokumentasi lengkap proyek arsitektur **Kos-Kosan Minimalis Modern + Toko Warung Sembako, Print & ATK** di lahan **`20,0 m × 7,0 m` (`140 m²`)**, dibuat secara prosedural dengan **Blender 5.3 (Python)** dan dilengkapi RAB, katalog belanja material bergambar, link marketplace, denah 2D CAD, serta rencana manajemen konstruksi 12 minggu.

![Tampak Depan Versi 2](renders_v2/v2_hero_front.png)

## 1. Dua Versi Desain
| Versi | Konsep | Luas Bangunan | Unit | Estimasi Budget | File Blender |
|---|---|---:|---|---:|---|
| **Versi 1** | 2 Lantai Penuh | `224,2 m²` | 11 Kamar (`3×4 m` + KM dalam) + 1 Toko Depan | `~Rp 949 Jt` *(Hemat ~Rp 750–820 Jt)* | [`kos_kosan_20x7.blend`](kos_kosan_20x7.blend) |
| **Versi 2** *(Aktif)* | **1 Lantai Siap Tumbuh** (Pondasi & Kolom Siap 2 Lantai) | `108,7 m²` | 5 Kamar (`3×4 m` + KM dalam) + 1 Toko / 2 Kios Depan + Parkir Motor Berkanopi + Tangga Belakang | **`Rp 275,24 Jt`** *(Cadangan Rp 24,76 Jt dari budget Rp 300 Jt)* | [`kos_kosan_20x7_v2.blend`](kos_kosan_20x7_v2.blend) |

---

## 2. Buku & Dokumen Utama (Siap Cetak / Edit Excel)
- **Buku Spesifikasi & Katalog Belanja Material (11 Halaman PDF + 132 Link Klik Shopee/Tokopedia):**  
  [`Buku_Spesifikasi_Material_Kos_V2.pdf`](Buku_Spesifikasi_Material_Kos_V2.pdf)
- **Daftar Belanja 66 Item Material + Harga Patokan Marketplace + Link (Excel / CSV):**  
  [`Daftar_Belanja_Material_Toko_V2.csv`](Daftar_Belanja_Material_Toko_V2.csv) | [`Daftar_Belanja_Material_Toko_V2.md`](Daftar_Belanja_Material_Toko_V2.md)
- **Jadwal Konstruksi 12 Minggu, Pekerja & Cashflow (Excel / CSV):**  
  [`Jadwal_Cashflow_Pekerja_V2.csv`](Jadwal_Cashflow_Pekerja_V2.csv)
- **Ringkasan RAB:**  
  [`RAB_Kos_Kosan_20x7.md`](RAB_Kos_Kosan_20x7.md) (Versi 1) | [`RAB_Versi2_Budget_300jt.md`](RAB_Versi2_Budget_300jt.md) (Versi 2)

---

## 3. Denah Arsitektur 2D CAD & Grafik Cashflow (12 Minggu)
### Denah 2D Revisi 2 Kios (Warung/Print/ATK + Laundry/Kuliner Take-Away)
![Denah 2D 2 Kios](renders_v2/Denah_Arsitektur_2D_Kos_V2_2Kios.png)

### Denah 2D Versi 1 Toko Penuh
![Denah 2D 1 Toko](renders_v2/Denah_Arsitektur_2D_Kos_V2.png)

### Gantt Chart 12 Minggu, Komposisi Pekerja & Kurva-S Cashflow
![Gantt Chart dan Cashflow](renders_v2/Gantt_Cashflow_Kos_V2.png)

---

## 4. Struktur Folder
- `scripts/` — Script Python generator Blender 3D (`build.py`, `build_v2.py`, `render_views_v2.py`), generator infografis & PDF (`make_infographics_v2.py`, `make_material_catalog_v2.py`), denah 2D (`make_arch_plan_and_schedule_v2.py`, `make_denah_2kios_v2.py`), dan exporter CSV (`export_material_list_v2.py`).
- `renders/` — 4 render HD Versi 1 (2 Lantai).
- `renders_v2/` — Render HD Versi 2 (1 Lantai), `lengkap/` (9 tampak ortografis & interior), `infografis/` (11 lembar A4), serta Denah 2D & Gantt Chart.
