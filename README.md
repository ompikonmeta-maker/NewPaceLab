# NewPaceLab

Dashboard marathon Taofik & Reza: satu file HTML offline dari data Garmin Personal API dan program latihan Excel.

## Pakai

Paling mudah: klik dua kali **`Update Dashboard.bat`**. Data ditarik, dashboard dibuat, lalu terbuka di browser.
Baru mengubah file Excel saja? Simpan Excel, lalu klik dua kali **`Bangun Ulang.bat`**: dashboard dibuat ulang dari data
yang sudah ada (tanpa internet, tanpa key). Dashboard tidak membaca Excel sendiri; isinya diambil saat dibuat.

**Tab Sesi mencatat semua aktivitas** (RENCANA 26). Excel tetap acuan: setiap hari dari Excel tampil, termasuk latihan
kekuatan dan istirahat. Aktivitas kekuatan dari Garmin (strength / HIIT / cardio) dicocokkan ke hari kekuatan di Excel;
tidak ada = "kekuatan tidak tercatat". Aktivitas lain (jalan kaki, sepeda, renang, kekuatan di hari lain) tampil sebagai pil
kuning **tambahan** di harinya dan tidak dihitung ke km lari. Kepala minggu: km · lari x/y · kekuatan x/y (dokumen §10) ·
+tambahan. Kartu lari menampilkan RPE yang diisi di jam (Garmin `directWorkoutRpe`, dibaca sekali per lari). Di bawah daftar:
file Excel yang dipakai dan jam simpannya. Sync mengunduh aktivitas selain lari ke `data/<ID>/acts.json` (ringkasan saja,
tanpa data per detik); `pacelab.py inspect` melaporkan jenis aktivitas yang terbaca. Kalau Garmin menolak, hari kekuatan
berstatus "belum diketahui". "Simpan untuk Claude" ikut menulis aktivitas lain hari itu dan RPE.

**Analisa satu hari di Claude chat**
- Cepat: di tab Sesi buka harinya → **Simpan untuk Claude** → file `.md` (kedua pelari / satu pelari) atau salin teks.
  Isi: konteks program, rencana sel Excel, profil (zona, pace, cadence), kondisi pagi, ringkasan Garmin, lap jam, per km,
  zona HR, decoupling, penilaian pelatih dashboard, minggu itu. Tanpa key, akun Garmin, atau GPS.
- Semua data: di menu yang sama **Semua data (.zip)** → `NewPaceLab_<tanggal>.zip` berisi `ringkasan.md`,
  `<nama>_per_detik.csv` (detik, jarak, HR, kecepatan, pace, cadence, elevasi, suhu, jalan), `<nama>_per_km.csv`,
  `<nama>_lap.csv`, `<nama>_garmin.json` (semua field ringkasan Garmin) dan `data_hari_ini.json` (rencana, profil,
  kondisi pagi, penilaian, minggu itu). Dibuat di browser, juga di HP. Data per detik hanya ikut untuk lari
  **10 minggu terakhir** (`config.json` → `per_detik_minggu`), karena dibawa di dalam dashboard.html (file bertambah
  ±3–8 MB). Lari lebih lama: pakai Ekspor Sesi. **Ditambah file FIT asli…** menyalin perintah `"Ekspor Sesi.bat" <tanggal>`
  untuk dijalankan di folder NewPaceLab di laptop (browser tidak bisa mengambil file dari Garmin).
- Lengkap: klik dua kali **`Ekspor Sesi.bat`**, isi tanggal (atau `"Ekspor Sesi.bat" 2026-10-31`) → `ekspor\NewPaceLab_<tanggal>.zip` berisi `ringkasan.md`,
  CSV per detik (tanpa GPS, kolom `jalan` = kecepatan ≤ `coach.walk_mps`), CSV lap, dan file FIT asli dari jam (berisi GPS; bisa dilewati). Butuh internet + key
  untuk FIT asli; tanpa itu dipakai salinan lokal. Penilaian pelatih hanya ada di file dari tombol dashboard.

**Versi portable** (Python sudah di dalamnya, tidak perlu install): unduh
`NewPaceLab-portable-win-amd64.zip` (Intel/AMD) atau `-win-arm64.zip` (Windows ARM) dari
halaman *Releases → portable*. Dibuat otomatis oleh GitHub Actions (`tools/make_portable.py`).

Lewat PowerShell:

```
python pacelab.py            # tarik data Garmin kedua atlet, lalu buat dist/dashboard.html
python pacelab.py build      # buat ulang dashboard dari data yang sudah ada
python pacelab.py check      # cek field Garmin yang terbaca (hanya jumlah & nama field) + daftar lari tanpa data per detik
python pacelab.py demo       # dashboard dari data rekaan, tanpa key/internet
python pacelab.py inspect    # struktur respons Garmin (nama field & tipe, tanpa nilai); untuk lari terakhir: kepadatan data per detik, boleh/tidaknya unduh file FIT (jumlah lap)
python pacelab.py ekspor 2026-10-27   # lari satu hari untuk Claude chat → ekspor\NewPaceLab_2026-10-27.zip (--tanpa-fit)
```

Opsi: `--who TAOFIK|REZA|ALL`, `--since 2026-03-23`.

Python 3.8+ saja, tanpa `pip install`.

## Siapkan sekali

1. **Key Garmin** (Garmin Connect → Account Settings → Personal API) disimpan sebagai file teks:
   `keys/TAOFIK.key`, `keys/REZA.key`. Bisa juga lewat env `GARMIN_KEY_TAOFIK`, `GARMIN_KEY_REZA`.
2. **Program latihan** ditaruh di `programs/`:
   `Program_Marathon_TAOFIK.xlsx`, `Program_Marathon_PRAMANA.xlsx` (nama file bisa diubah di `config.json`).

`keys/`, `programs/*.xlsx`, `data/`, `.token_cache/`, `dist/` dan `ekspor/` tidak pernah di-commit.

## Isi dashboard

**Alarm volume dan defisit** (dokumen §4, §9): kartu Jarak per minggu dan Berat bersebelahan dengan blok sejajar. Jarak:
"ACWR x,xx" = km minggu terakhir ÷ rata-rata 4 minggu sebelumnya (alarm > 1,3, `coach.acwr_max`) dan kenaikan 2 minggu
(waspada > 30%, `coach.vol2_max`), plus deret ACWR 6 minggu. Berat: "Defisit boleh / stop" (stop saat fase
`coach.no_deficit` = Absorb, Ramadan, Marathon, Taper, lampu merah, atau status HRV Low/Poor/Unbalanced), fase tanpa defisit
berikutnya, dan deret perubahan berat per minggu (turun > 0,5 kg ditandai, `coach.wt_loss_max`).

**Gulir dan pegas** (ala iPhone): semua jendela bergulir (jadwal, detail sesi, decoupling, linimasa, kalkulator) memakai
scrollbar tipis sendiri yang muncul saat menggulir dan hilang setelah 1 detik diam. Di ujung, isi tertarik seperti karet
(rumus iOS), kembali begitu dorongan melemah (sisa luncuran touchpad diabaikan) dengan pegas tanpa lewat titik awal
(±0,45 dtk), dan meluncur menabrak ujung = pantulan kecil. "Kurangi animasi" di Windows → tanpa pegas.

**Kalkulator target lomba** (dokumen §3b): klik chip lomba di header (atau "Target lomba"). Pilih lomba, pelari dan
dasar hitungan: hanya lomba / tes **utuh** (jarak lomba itu sendiri, bukan potongan dari lari yang lebih panjang). Riegel
T2 = T1 × (D2/D1)^1,06, lalu panas (28–30 °C +3%, 30–32 °C +5%, > 32 °C +8%; start setelah 06:00 memakai suhu km
terakhir: isi sendiri, kosong = suhu start + 1 °C per 30 menit), lalu kelelahan (+2% bila ada long run ≥ 18 km kurang
dari 7 hari sebelumnya, dari lari atau rencana). Hasil ditulis sebagai rentang ±1,5% dibulatkan ke menit
[keputusan dashboard], plus batas HR per km dari LTHR (km 1 ≤ LTHR − 15, km 2 ≤ LTHR − 6, km 3–5 ≤ LTHR − 2; pace naik
setelah km 5 hanya bila HR ≤ LTHR − 4). Tombol "Salin untuk Claude chat". Angka di `config.json` (`coach.heat`,
`coach.fatigue_*`, `coach.target_band`, `lthr`).

**Film pembuka** (gaya anime, 47 detik): halaman membesar di sekitar kedua pelari, mereka melompat masuk ke dunia lukis, melewati
menara minggu program, cincin lampu harian, duel sesi terakhir, hitungan km minggu ini, gerbang lomba, jalan Jakarta, sampai finish,
lalu putih dan konfeti membuka halaman utama lagi. Diputar otomatis **sekali** di tiap browser (tidak kalau Windows diatur "kurangi
gerakan" atau halaman sudah dipakai), lalu kapan saja lewat footer: **▶ Tentang PaceLab Duo** atau **ringkas · 25 dtk** (film yang sama,
dipercepat). **Lewati** / Esc langsung kembali. Layar tegak memutar versi 9:16.
- Videonya tidak berisi angka dari data; `film/film.js` menulisnya di atas video mengikuti kamera film, jadi selalu ikut data terbaru: tanggal,
  hari lagi, HRV, tidur, Body Battery dan warna tiap cincin (hijau = aman, oranye = kurang, merah = buruk, abu = belum ada data), pace, detak,
  cadence, km minggu ini, dan estimasi maraton.
- Duel = hari terakhir keduanya lari (lari terpanjang hari itu); tanpa hari bersama, lari terakhir masing-masing **[keputusan dashboard]**.
- Yang tergambar di video dan tidak ikut data: tinggi isi menara (km per minggu, **dari data demo**), posisi "Hari ini" di garis (23 Des 2026),
  gerbang berikutnya, serta posisi pelari di duel (Taofik selalu di depan). Karena itu film ini berlaku sampai **23 Jan 2027** (Half). Sesudahnya,
  atau kalau tanggal lomba di Excel berubah, `pacelab.py` memberi tahu dan intro lama di bawah ini yang diputar **[keputusan dashboard]**.
  Cara merender ulang: `tools/film/README.md`.
- Berkasnya (±40 MB) disalin ke `dist/film/`. Kalau `dashboard.html` dikirim sendirian (WA, HP), semuanya tetap jalan; yang diputar intro lama.
- Sumber gedung Jakarta, tertulis di film: © OpenStreetMap contributors, Overture Maps Foundation.

**Intro lama "PaceLab Duo · Road to 42K"** (cadangan film di atas): film animasi ±40 detik, 7 babak, dengan kedua ikon pelari sebagai tokoh utama:
Mulai → Tujuan (hitung mundur, tonggak lomba) → Rencana (minggu dan fase program) → Pagi (lampu tiap pelari) →
Duel sesi (lap terbesar 4 minggu terakhir, jalan kaki, penilaian pelatih) → Progres (PB 5K, estimasi maraton vs target) →
42K. Semua angka diambil dari data saat diputar. Diputar otomatis **sekali** di tiap browser (tidak diputar otomatis bila
Windows diatur "kurangi gerakan"), lalu kapan saja lewat footer: **▶ Tentang PaceLab Duo** (penuh) atau **ringkas · 25 dtk**
(film yang sama, dipercepat). **Lewati** / Esc / **Masuk dashboard**: layar gelap melipat menjadi garis program, kedua
pelari mendarat di awal garis, lalu pelari dashboard berlari sampai "Hari ini" dan angka hari lagi menghitung naik.
Layar tegak (tinggi > lebar, mis. HP) memutar versi 9:16 dengan isi, angka dan durasi yang sama; layar mendatar versi 16:9.
Pelari di film sama persis dengan pelari di garis program (ikon diam, tiga garis angin, bergantian memimpin).
Mockup: `docs/mockup/intro-film.html` (16:9) dan `docs/mockup/intro-film-hp.html` (9:16).

Urutan dari atas: hitung mundur dan **lintasan program** (22 Jun → hari maraton, satu garis per minggu,
tanda lomba, kedua pelari berdiri di tanggal hari ini). Di bawahnya **batang target km mingguan** kedua pelari
dan **kurung fase** bertanggal (km & long run per fase, titik progres fase berjalan). Arahkan kursor ke batang
untuk ringkasan; klik batang untuk **jadwal harian** minggu itu (Senin–Minggu dari sheet Kalender, ✓ km aktual,
catatan coaching; ←/→ pindah minggu, Esc tutup). Saat lintasan ter-scroll ke atas, kedua pelari melompat melengkung
ke tepi kiri (Taofik) dan kanan (Reza) lalu parkir; scroll ke atas membuat mereka lompat pulang. Saat ada data di belakangnya,
ikon pelari memudar. Lalu dua tab: **Ringkasan** (head-to-head,
**Latihan**, **Pemulihan**, **Progres terbaik**, **Badge**) dan **Sesi** (lihat di bawah). Saat header besar sudah
ter-scroll, header ringkas melekat di atas (hitung mundur, progres, tab). Tab terakhir diingat browser.
Tombol di kanan atas menyalakan/mematikan tiap pelari.

| Bagian | Sumber |
|---|---|
| Hitung mundur, minggu program, fase, tanda lomba | Excel: Kalender, Checkpoint |
| Ringkasan head-to-head | lampu hari ini, est. maraton, km & long run minggu ini, **aturan 110%** (batas long run = 1,1 × lari terpanjang 30 hari sebelum hari long run, dibanding rencana; dokumen §4), HRV, Body Battery, tidur, RHR, gerbang long run |
| Est. maraton | Riegel (eksponen 1.06): prediksi tercepat dari usaha terbaik 5K, 10K dan Half dalam 120 hari terakhir; ditampilkan juga + koreksi panas 5% |
| Menuju 42K | long run terpanjang sejak awal program |
| Skor minggu lalu | % target km, % target long run, rata tidur vs target minimum masing-masing, jumlah hari hijau |
| Latihan (filter 4 / 12 minggu / semua) | km, long run, decoupling, berat vs target per minggu yang sudah selesai; sumbu = tanggal awal minggu |
| Pemulihan (filter 7 / 14 / 30 / 60 hari) | lampu harian; tiga kartu seragam dengan blok sejajar (judul · kesimpulan tiap pelari · blok tiap pelari · catatan): **Tidur** (semalam, rata-rata periode, target min + garis target), **HRV** (semalam, rata-rata 7 hari dan rentang normal pribadi dari Garmin + grafik pita; status = rata-rata 7 hari dibanding rentang, bukan angka semalam; dokumen §7b), **Body Battery** (pagi ini, rata-rata, terendah + garis 50 dan 40) |
| 5K / 10K / Half | segmen tercepat di dalam setiap lari (data per detik): satu titik per lari. Lari yang jarak GPS-nya sedikit kurang (≥ 98%, `config.json` `effort.min_frac`) dan lari terpanjang di hari tes Checkpoint (≥ 80%, `effort.test_min_frac`) ikut dihitung: waktunya disetarakan ke jarak penuh dengan pace rata-rata, ditandai ≈ [keputusan omPik; 80% keputusan dashboard]. Klik kartu = jendela detail (grafik besar, hover ke titik terdekat, 4 mgg / 12 mgg / semua, ringkasan per pelari, 5 tercepat, ←/→ pindah jarak); garis tipis bertangga = rekor berjalan sampai hari ini, titik bercincin = tercepat. Belum ada data: grafik bayangan + tanggal tes berikutnya |
| Full | estimasi per akhir bulan, di atas pita target B; status target per pelari sebagai chip (batas, + panas, saran saat disentuh). Keempat kartu sama tinggi, grafik mengisi sisa ruang |
| Badge | 21/25/30/35K, 100 km/bulan, streak 7 & 14 minggu ≥90% target km, PR 5K/10K selama program |

### Tab Sesi

- **Linimasa cermin**: Taofik kiri, tanggal di tengah, Reza kanan; terbaru di atas; dikelompokkan per minggu program,
  dalam kotak setinggi 10 minggu: minggu yang terbuka penuh + 9 minggu tertutup (satu baris tipis), tidak lebih tinggi dari
  sisa layar di bawah header ringkas. Begitu kotak dipakai (klik / scroll), halaman bergeser sampai judul "Linimasa sesi" pas di
  bawah header ringkas, dengan kotak tepat di bawahnya. Minggu aktif terbuka; membuka satu minggu menutup yang lain. Yang tidak sedang dibuka jadi abu-abu pudar dan sedikit mengecil. Warna kartu sesi memudar dari tepi
  luar: makin pekat = makin patuh rencana. Rencana yang belum dijalani = satu baris tipis.
- **Klik hari** = duel sesi: jarak, pace, HR rata, **cadence lari** (tanpa jalan kaki) dan **cadence Garmin** (termasuk
  jalan, pembanding), **jalan kaki** (total), meter per detak; penilaian pelatih per jenis sesi (✓ / !);
  **Lap jam** (utama, dari file FIT): tiap lap jadi blok setinggi jaraknya dan selebar kecepatannya, kedua pelari sejajar
  per km; lap manual / sisa akhir lebih pudar; sentuh blok untuk pace, jarak, waktu, HR, cadence, jalan kaki, asal lap.
  Bagian jalan kaki diarsir (garis miring kuning) di ujung blok / batang dekat sumbu tengah, sepanjang porsi waktunya.
  **Per km** (cadangan, dari data per detik): batang = kecepatan. Pita = rentang pace rencana; garis HR / cadence / elevasi
  bisa dinyalakan/dimatikan, ditumpuk di jalur luar. Waktu di zona HR; kesimpulan + saran tiap pelari.
  **Efek latihan** dan **Data Garmin** (apa adanya, ditandai GARMIN): efek latihan aerobik / anaerobik (0–5) + label + beban
  latihan, lalu tabel cermin: waktu bergerak / total, HR maks, ambang laktat, cadence, panjang langkah, kontak tanah,
  osilasi & rasio vertikal, power, elevasi, suhu, kalori, langkah, perkiraan keringat, jumlah lap. Yang tidak dikirim
  jam salah satu pelari ditulis "–".
  Penilaian tempo dan pemanasan memakai lap bila ada (lap yang tengahnya di rentang rencana ± 300 m) [keputusan dashboard].
- **Tukar sesi**: lari yang dijalani di hari lain dalam minggu program yang sama dinilai dengan rencana hari aslinya.
  Tebakan otomatis: hari lari terencana yang sudah lewat tanpa lari mengambil lari di minggu itu yang jaraknya paling dekat
  dengan rencananya (selisih ≤ 30%, `coach.swap_tol`) dan lebih cocok daripada rencana hari lari itu sendiri. Di linimasa:
  tanda "dipindah dari Sabtu" di hari lari, "dipindah ke Minggu" di hari yang dilewati. Di detail hari: tombol
  **⇄ Nilai sebagai…** per pelari untuk memilih rencana hari lain di minggu itu atau kembali ke tebakan otomatis; pilihan
  manual disimpan di browser (tidak ikut `config.json` dan tidak ikut `Ekspor Sesi`). Penilaian pelatih, kepatuhan, jenis
  sesi di Arah dan ekspor .md mengikuti tukar sesi. Hitungan "x/y sesi" minggu: hari terencana dihitung dijalani bila ada
  lari yang dinilai dengannya; rencana asli hari lari yang dipindah (mis. pemulihan Minggu) tetap "tidak dijalani"
  [keputusan dashboard]. Hari lomba / tes tidak pernah ditebak pindah.
- **`overrides.json`** (dokumen §1, di folder tool, contoh: `overrides.example.json`): sesi yang diatur manual dan
  dibaca juga oleh ekspor .md / `Ekspor Sesi`, jadi Claude project melihat rencana yang sama. Satu baris per pelari:
  `{"date": "2026-11-01", "athlete": "TAOFIK", "session": "long_run", "km": 22, "note": "dipindah dari Sabtu"}`.
  `session`: `long_run`, `easy`, `recovery`, `tempo`, `interval`, `race`, `rest`; tambahan `tempo_km`. Urutan yang
  dipakai: `overrides.json` → pilihan "⇄ Nilai sebagai…" di browser → tebakan otomatis. Di linimasa ditandai
  "dari overrides.json". Setelah file diubah: jalankan `Update Dashboard.bat` (atau `pacelab.py build`).
- **Tooltip dengan pena / sentuhan**: muncul di kiri-atas ujung pena (kanan-atas untuk tangan kiri) supaya tidak tertutup
  tangan; mouse tetap kanan-bawah. Pilih tangan di footer ("Pena di tangan kanan / kiri"), disimpan di browser.
- **Rincian hitungan** (tombol ⓘ di kartu Pace di zona 2 dan Meter per detak): tiap minggu, setiap sesi dan lap yang
  dipakai atau dicoret (dengan alasannya), jumlahnya, hasilnya, dan rumusnya, untuk dicocokkan dengan Garmin Connect.
- **Arah** (8 minggu terakhir vs sekarang; angka biru = Taofik, oranye = Reza; ▲▼ dijelaskan saat disentuh):
  pace di zona 2, meter per detak, jarak per minggu, long run terjauh menuju 42K, decoupling, cadence vs target.
- Rencana per hari dibaca dari teks sel Kalender Excel: `Total X km` (atau `X km` pertama), rentang pace `m:ss - m:ss/km`
  ("3 km pertama" = rentang pembukaan), "Detak jantung lo - hi" atau "di bawah X", "Pemanasan X km", "Tempo X km".
- Sync juga mengunduh **file FIT asli dari jam** untuk setiap lari (sekali): lap persis seperti di jam, dan **data per
  detik dari file FIT** (jarak, HR, cadence, elevasi sama dengan detail Garmin; ditambah kecepatan dari jam
  `enhanced_speed` dan suhu). Detail Garmin dipakai hanya bila file FIT tidak ada (detail juga menyimpan `directSpeed`
  bila dikirim). Kecepatan dari jam dipakai untuk decoupling, jalan kaki, cadence lari dan deteksi strides (dokumen §5,
  §6); tanpa kecepatan jam: selisih jarak. **Update pertama setelah versi ini mengunduh ulang file FIT semua lari sekali
  dan membaca ulang riwayat HRV** (rata-rata 7 hari dan rentang normal pribadi). Ringkasan Garmin per lari (HR maks,
  cadence, elevasi, training effect, beban, power, suhu, langkah, jumlah lap) disimpan apa adanya.
- **RUMUS 15 Nov.** Decoupling **tidak berlaku (banyak jalan kaki)** kalau waktu di bawah 1,5 m/s (kecepatan jam) lebih dari
  10% waktu bergerak Garmin (`coach.dec_walk_frac`, dokumen §6); aturan HR long run B lalu memakai cadangan A.
  **Lari bareng** (§5b): start beda < 2 menit dan rencana kedua pelari long run / lari santai / pemulihan → pelari yang HR-nya
  di atas batas atas rencananya sendiri di lebih dari 25% km ditandai "terbawa pace partner, ikuti HR pelari yang lebih lambat"
  (`coach.pair_hr_frac`) [keputusan dashboard: angka 25% dari omPik 15 Nov, dokumen hanya memberi contoh 12 dari 16 km].
  Lari tanpa kecepatan jam (data lama) memakai selisih jarak dan ditandai **perkiraan** di jalan kaki dan decoupling.
  Gerbang lampu merah ditulis "+x km" seperti gerbang lain.
- **`python pacelab.py uji`**: uji data asli RENCANA 23 (4a kecepatan jam vs FIT asli, 4b strides 10 Nov, 4c decoupling 1 Nov,
  4d jalan kaki 15 Nov, 4e lari bareng 15 Nov, 4f gerbang Reza 15 Nov), dicetak LULUS / GAGAL dengan angka aktual.
  FIT 4a diambil dari `ekspor\NewPaceLab_2026-11-10.zip`, kalau tidak ada diunduh (butuh key + internet).
- **Strides** (dokumen §5): kecepatan jam > 2,6 m/s minimal 6 detik (`coach.stride_mps`, `coach.stride_min_s`). Di detail
  hari yang rencananya menyebut strides: "x dari y terdeteksi", durasi dan pace puncak (setelah 90% jarak dasar).
- `Ekspor Sesi`: CSV per detik mendapat kolom `suhu_c`, dan `kecepatan_m_s` memakai kecepatan jam bila ada.
- `pacelab.py inspect` juga mencoba data Garmin "Strained" (training status / readiness). **Hasil 10 Nov: 404 untuk kedua
  pelari** (jalur itu tidak terbuka untuk key pribadi). Sesuai dokumen §7b, Merah hanya dihitung dari status HRV.
- Cadence dan elevasi per detik ikut diunduh. **Update berikutnya mengunduh ulang semua lari sekali** (lebih lama);
  setelah itu kembali inkremental. Kalau cadence kosong pada data asli: `python pacelab.py inspect`.

| Hitungan | Rumus | Dasar |
|---|---|---|
| Pace di zona 2 | pace berbobot waktu (total waktu ÷ total km) dari **lap jam** (file FIT, ≥ 0,5 km) yang HR rata-ratanya di zona 2 (`zones[0] ≤ HR < zones[1]`, `config.json`), dari lari santai, long run, pemulihan; lari tanpa file FIT: potongan per km dari data per detik | [keputusan dashboard]; lap jam: keputusan omPik |
| Meter per detak | (jarak ÷ waktu) ÷ (HR ÷ 60), rata-rata lari selain latihan keras per minggu | [keputusan dashboard] |
| Cadence lari (sesi, kartu Arah, cek "cadence bertahan", per km) | rata-rata berbobot waktu dari detik dengan kecepatan > 1,5 m/s (`coach.walk_mps`, kecepatan dihaluskan ±2 sampel) saat jam berjalan; per minggu = rata-rata sesi. Lari tanpa data per detik: angka Garmin | 1,5 m/s [keputusan omPik] |
| Cadence Garmin | `averageRunningCadenceInStepsPerMinute` per lari, apa adanya (langkah jalan kaki ikut); juga cadence per lap jam | keputusan omPik |
| Jalan kaki | jumlah detik dengan kecepatan ≤ 1,5 m/s (`coach.walk_mps`) saat jam berjalan; per km, per lap (lap dibagi menurut waktu timer) dan total sesi | [keputusan omPik] |
| Tukar sesi (tebakan otomatis) | selisih jarak ≤ 30% dari rencana hari yang dilewati (`coach.swap_tol`), dalam minggu program yang sama | [keputusan dashboard] |
| Per km | km dipotong per 1000 m dari data per detik; HR rata berbobot waktu; potongan terakhir < 300 m dibuang | [keputusan dashboard] |

Semua angka penilaian diambil dari **profil pelari di `config.json`**, bukan dari kode: blok `coach` (berlaku untuk semua,
bisa ditimpa per pelari dengan `"coach"` di data pelari), `zones`, dan `pace` (rentang dari dokumen §3). Rentang pace/HR dari
sel Excel hari itu dipakai lebih dulu; profil jadi cadangan.

| Penilaian pelatih | Aturan (kunci `config.json`) | Dasar |
|---|---|---|
| Jarak | 95–110% rencana (`coach.km`). Sel yang menyebut strides: +0,15 km per stride (`coach.stride_km`). Long run yang dipotong gerbang pagi dihitung patuh | dokumen §4, §5 |
| Gerbang pagi | baris terpisah di samping Jarak. Long run: batas = yang paling ketat dari §7 (tidur + Body Battery) dan lampu §7b (Kuning −20%, Oranye −40%, Merah lari santai ≤ 8 km, `coach.red_easy_km`); lebih dari 110% batas → "gerbang dilewati (+x km)". Latihan keras saat lampu Kuning/Oranye/Merah → "gerbang dilewati" | dokumen §5b, §7, §7b |
| Lomba / tes | hari lomba (sel "Lomba"/"Tes" atau tanggal Checkpoint): jarak < 90% → "tidak selesai" (`coach.dnf_frac`); km 1 > 10 dtk lebih cepat dari batas lambat rencana → "start terlalu cepat" (`coach.start_fast_s`; hanya bila sel memuat rentang pace); HR km 1 ≤ LTHR − 15, km 2 ≤ LTHR − 6, km 3–5 ≤ LTHR − 2 (`lthr`, `coach.lthr_off`), HR sama dengan batas masih boleh; paruh 2 > 5% lebih lambat → "pace ambruk" (`coach.fade_pct`); jalan kaki ≥ 10 dtk total → ditandai beserta km-nya (`coach.walk_flag_s`). Kepatuhan lomba = bagian cek yang lolos | dokumen §3b, §5b |
| Berhenti | waktu total − waktu bergerak (Garmin), ditampilkan, tidak dinilai | dokumen §5b |
| Cek pacing berdua | hari keduanya lari: "kemungkinan terbawa" bila jam mulai beda < 2 menit, km 1 beda < 15 dtk, dan km 1 salah satu > 30 dtk lebih cepat dari batas lambat rencananya sendiri (`coach.pair_*`); juga di ekspor .md kedua pelari | dokumen §5b |
| HR lari santai / pemulihan | hanya km di **atas** batas atas yang dihitung, maksimal 20% km (`coach.hr_over_max`); di bawah rentang aman | [keputusan omPik] |
| HR long run | boleh lewat batas atas hanya di 25% bagian akhir (`coach.lr_tail`) dan decoupling < 8% (`coach.dec_max`). Kalau decoupling tidak ada: ≥ 75% km tidak lewat batas (`coach.lr_hr_in`) | [keputusan omPik] |
| Pace lari santai / long run | tidak dinilai; km yang lebih cepat dari batas cepat ditandai, lebih lambat tidak apa-apa | [keputusan omPik], dokumen §3 "HR mengalahkan pace" |
| Long run: buka 3 km pelan | pace 3 km pertama tidak lebih cepat dari batas cepat pembukaan − 10 dtk (`coach.open_tol_s`) | dokumen §6; 10 dtk [keputusan dashboard] |
| Long run: decoupling | < 8%; dinilai hanya ≥ 20 km dan bukan minggu lomba | dokumen §6 |
| Long run: cadence bertahan | turun < 5 spm dari paruh 1 ke paruh 2 (`coach.cad_drop`) | dokumen §6 |
| Long run: durasi | ≤ 210 menit (`coach.lr_max_min`) | dokumen §4 |
| Tempo: pace per km | tiap km tempo di rentang ± 5 dtk (`coach.tol_s`); "sedikit terlalu cepat" / "terlalu lambat". Reza: HR jadi patokan (`pace.hr_leads`), pace tidak dinilai kalau HR aman | [keputusan omPik], dokumen §3 |
| Tempo: HR | HR per km ≤ batas atas; km pertama tempo tidak dihitung | [keputusan omPik] |
| Tempo: start, melambat, jalan kaki | km/lap 1 tempo > 10 dtk lebih cepat dari batas lambat → "start terlalu cepat"; km/lap terakhir > 15 dtk lebih lambat dari yang tercepat → "melambat di akhir" (`coach.slow_end_s`); jalan kaki ≥ 10 dtk di segmen tempo | dokumen §5b |
| Decoupling tempo / interval / lomba / lari dengan strides | "tidak berlaku" (di kartu linimasa, tabel detail, kartu Arah, ekspor .md) | dokumen §6 |
| Interval: pace | tidak dinilai: data per km tidak memisahkan repetisi | [keputusan dashboard] |
| Pemanasan | pace ≥ batas cepat pace santai (`pace.easy`) dan HR rata ≤ batas atas Z2 (`zones[1]`) | [keputusan omPik] |
| Kepatuhan (cincin, warna kartu) | rata-rata: skor jarak (1 di dalam jendela), % km pace sesuai aturan di atas, % km HR tidak lewat batas atas | rumus disetujui omPik, disesuaikan aturan di atas |

### Kesimpulan di tiap grafik

Rumus, batas angka, dan sumbernya ada di **[docs/RUMUS-BATAS-SUMBER.md](docs/RUMUS-BATAS-SUMBER.md)** (acuan tunggal).
Batas bertanda **[keputusan dashboard]** tidak diatur dokumen itu.

| Metrik | Baik | Perlu perhatian | Buruk | Dasar |
|---|---|---|---|---|
| km / long run vs target | ≥ 90% | 75–90% | < 75% | [keputusan dashboard] |
| Decoupling (tanpa 3 km pertama, long run ≥ 20 km, bukan minggu lomba) | < 5% bagus, 5–8% sesuai target | ≥ 8% | – | dokumen §6 |
| Berat | turun ≤ 0,5 kg/minggu, rata 4 minggu di atas batas bawah | turun > 0,5 kg/minggu | rata 4 minggu < batas bawah (65 / 73 kg, `config.json`) | dokumen §9 |
| Tidur (rata-rata periode) | ≥ target minimum | sampai 30 mnt kurang | lebih dari 30 mnt kurang | target dari Excel; 30 mnt [keputusan dashboard] |
| HRV | status terakhir Balanced, ≤ 1 hari rendah | lainnya | ≥ 3 hari rendah | status Garmin; 3 hari [keputusan dashboard] |
| Body Battery (rata-rata) | ≥ 50 | 40–49 | < 40 | dokumen §7 (gerbang pagi) |
| Est. maraton | masuk target A atau B | masuk target C | di luar target C | zona target A/B/C di Excel; dinilai dari estimasi tanpa koreksi panas |

Status selalu ditampilkan sebagai warna + ikon + kata. Animasi mati otomatis bila perangkat diatur "kurangi gerakan".

### Tafsiran aturan Excel

Tabel di Excel ditulis untuk manusia; ini cara program membacanya.

- **Status HRV**: `BALANCED` normal; `UNBALANCED` tidak seimbang; `LOW`/`POOR` rendah. Status `NONE` = tidak ada data malam itu. **HRV semalam di bawah normal** = angka semalam di bawah batas bawah normal pribadi dari Garmin.
- **Detak istirahat naik** = dibanding rata-rata 7 hari sebelumnya; kurang dari 7 hari data: RHR profil (`rhr` di `config.json`, Taofik 55, Reza 61). RHR diambil dari ringkasan harian; kalau kosong, dari data tidur.
- **Lampu** (dokumen §7b, satu sebab cukup, yang paling ketat menang): MERAH = status LOW/POOR 3 hari berturut-turut → ORANYE = tidur < 5 jam dan BB < 40, RHR +7, atau UNBALANCED 3 hari → KUNING = tidur < 6 jam atau BB < 50, HRV semalam di bawah normal, UNBALANCED, RHR +5, atau LOW/POOR 1–2 hari [keputusan dashboard: belum "semua lolos"] → selain itu HIJAU. Garmin "Strained" tidak dipakai (inspect 10 Nov: 404, data tidak tersedia).
- **Kenapa lampu tidak hijau**: di bawah kalimat ringkasan tertulis syarat yang kurang; klik lampunya untuk rincian
  empat syarat (HRV, Body Battery, tidur, detak istirahat) beserta nilai hari itu dan batasnya.
- **Body Battery harian** = nilai tertinggi hari itu (setelah tidur).
- **Long run minggu ini** (kartu Ringkasan): dinilai dari data pagi di hari long run itu sendiri (dokumen §7): yang paling ketat dari §7 (tidur < 5 jam + BB < 40 → *Potong 40%*; tidur ≥ 6 jam + BB ≥ 50 → *Jalankan*; selain itu *Potong 20%*) dan lampu (Kuning −20%, Oranye −40%, Merah *lari santai ≤ 8 km atau istirahat*). Hari lain: "dinilai Sabtu pagi". Baris lama "ganti easy 8 km" dihapus (tidak ada di §7).
- **Decoupling** (dokumen §6) = record dengan HR > 80 dan kecepatan > 0,6 m/s, dibagi dua menurut jumlah record;
  rasio tiap paruh = kecepatan rata-rata ÷ HR rata-rata; (rasio 1 − rasio 2) ÷ rasio 1. Dua versi: data penuh dan
  tanpa 3 km pertama (yang dinilai). Dihitung pada lari terpanjang tiap minggu (≥ 10 km); dinilai hanya bila ≥ 20 km
  dan bukan minggu lomba. Tombol ⓘ di kartu Decoupling menampilkan hitungan lengkap kedua versi dan cara memperbaikinya.
- **Saran**: setiap status kuning/merah diberi satu saran singkat dari dokumen (juga di rincian lampu).
- **Minggu ringan/lomba** dibaca dari warna baris Kalender (abu-abu / oranye muda).

## Struktur

```
pacelab.py            CLI
pacelab/garmin.py     client Personal API (token 24 jam, retry, key tidak pernah dicetak)
pacelab/sync.py       sync inkremental → data/<ATLET>/
pacelab/program.py    pembaca Excel program (xlsx.py: pembaca .xlsx tanpa library)
pacelab/metrics.py    semua perhitungan
pacelab/export.py     ekspor lari satu hari (zip untuk Claude chat)
pacelab/fit.py        pembaca file FIT Garmin (lap, sesi, data per detik, kecepatan jam, suhu) tanpa library
pacelab/overrides.py  overrides.json: sesi yang diatur manual (dokumen §1)
tools/fitgen.py       penulis file FIT kecil untuk server tiruan dan tes
pacelab/build.py      data → dist/dashboard.html (web/template.html) + dist/film/ (web/film/, film pembuka)
tools/mock_garmin.py  server Garmin tiruan untuk tes & demo
tests/                python -m unittest discover -s tests
```
