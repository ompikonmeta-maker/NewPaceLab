# Rencana yang belum diputuskan

Diperbarui 29 Okt 2026 (sore). Tidak ada yang dikerjakan sebelum omPik memilih dan bilang "gas".
Setiap rencana punya mockup dulu (lihat CLAUDE.md).

## 9. Per km vs lap Garmin — **ditutup** (lap asli dari file FIT, rencana 11)

Hasil `inspect` (29 Okt, kedua pelari): splits / typedsplits / split_summaries = 404 untuk key pribadi; details hanya berisi
metricDescriptors (data per detik), tanpa daftar lap. Pengganti yang mungkin: B1 segmen dari rencana Excel (pemanasan /
tempo / pendinginan, per km di dalamnya); B2 lap ditebak dari perubahan kecepatan di data per detik; cek dulu nama metrik
di `python pacelab.py check` (baris "stream keys") — bila ada indeks lap, lap asli bisa dibangun ulang.
Hasil `check` (29 Okt): tidak ada metrik lap. Saran: B1 utama, per km cadangan — menunggu pilihan omPik.

## 9b. Contoh file FIT dari omPik (27 Okt, Taofik) — lap lengkap ada di FIT

Dibaca dengan pembaca FIT Python standar (uji coba di scratchpad): 12 lap, 3976 record per detik, sesi 8,49 km.
Lap 1–2 auto-lap 1 km (8:42, 8:40), lap 3–5 lap manual ±160 m, lap 6–8 tempo 1 km (6:11, 5:54, 5:50),
lap 9–11 auto-lap 1 km, lap 12 sisa 14 m (akhir sesi). Jadi lap asli tersedia di FIT. Langkah berikut:
cek apakah key pribadi boleh mengunduh FIT (`/download-service/files/activity/<id>`); kalau tidak, FIT diekspor
manual ke folder lokal dan dibaca dashboard.

## 9c. Hasil `inspect` 29 Okt — FIT boleh diunduh

- File FIT lari terakhir BOLEH diunduh dengan key pribadi: Taofik 12 lap / 3976 record, Reza 6 lap / 4190 record.
- Data per detik tidak dipadatkan: baris diterima = metricsCount (3976 / 4190); measurementCount = jumlah jenis metrik (25 / 16).
- Daftar aktivitas juga memberi lapCount, maxHR, averageRunningCadenceInStepsPerMinute, elevationGain, training effect;
  ringkasan aktivitas memberi splitSummaries (ringkasan per jenis split).
- Rencana: sync mengunduh FIT tiap lari sekali, menyimpan lap; tampilan lap jadi utama, per km cadangan (mockup dulu).

## 10. Lari tanpa data per detik — penyebab ditemukan

`check` 29 Okt: semua lari tanpa data per detik bertanggal 5 Apr – 28 Jun (Taofik 19, Reza 24); semua sesudah itu lengkap.
Garmin menjawab details kosong untuk lari lebih tua ±120 hari dari sync pertama (±28 Okt − 120 hari = 30 Jun).
Termasuk minggu MS1 (23–28 Jun). Perbaikan: ambil data per detik dari file FIT (record per detik) bila details kosong;
FIT juga memberi lap. Perlu dicek: apakah FIT lari April–Juni masih boleh diunduh.

## 30. Celana Reza di film: legging + celana pendek (C2) — terpasang di dashboard (24 Des)

omPik 24 Des: "Coba render Reza memakai celana panjang atau legging". Mockup: [lembar perbandingan](mockup/film-rute/celana-reza.jpg)
(duel, finish, terjun dari langit): **C1** legging hitam; **C2** legging hitam dengan celana pendek di atasnya; **C3** celana panjang
longgar biru tua. omPik: "Gas, pakai legging + celana pendek". C2 sekarang bawaan `tools/film/gaya/rangka.py` (`CELANA=pendek`
mengembalikan yang lama). Taofik, gerakan, kamera, dan letak angka tidak berubah.
Kedua film (mendatar dan tegak, masing-masing 1.409 gambar) sudah dirender ulang dan dipasang: [bukti di laptop dan HP](mockup/film-rute/celana-terpasang.jpg).

## 29. Batang km mingguan hilang saat "kurangi gerakan" aktif — bug, menunggu "gas" (24 Des)

Ditemukan saat memotret halaman untuk mockup 28. Kalau Windows diatur "kurangi gerakan", batang target km mingguan di bawah garis program tidak terlihat sama sekali: `.wkcol i` mulai dari
`scaleY(0)` dan animasi yang menaikkannya dimatikan. Elemen lain di halaman tidak terpengaruh (1.946 elemen dibandingkan). Perbaikan: satu aturan `transform:none` untuk `.wkcol i` di blok `prefers-reduced-motion`.

## 28. Film rute Jakarta "jam empat pagi sampai finish" — opsi C gaya anime: P2 dipasang di dashboard (24 Des)

Storyboard: [`docs/mockup/rencana-film-rute.html`](mockup/rencana-film-rute.html). Permintaan: tidak terlalu berwarna, rute maraton
2026, peta 2D + gedung 3D bertingkat, 12 teknik (procedural noise, normal map, roughness, AO, soft shadow, SSS, planar
reflection, caustics, rim light, volumetric fog, bloom, ACES). 9 adegan, 48 detik; warna mengikuti jam lomba (04.00 gelap sampai
pagi), hanya biru Taofik dan oranye Reza yang jenuh. Rute = GPX kiriman omPik
([`docs/rute/marathon-btn-jakim-2026.gpx`](rute/marathon-btn-jakim-2026.gpx), 1.514 titik, tanpa ketinggian; terukur 42,82 km, jadi km
di film diskalakan ke 42,195). Dicocokkan dengan peta resmi Marathon 2027 di jakim.id/race (dibuka 23 Des): jalannya sama, selisih
tengah 18 m, terbesar 95 m. Urutan: Monas – Medan Merdeka Selatan – Thamrin – Bundaran HI – Imam Bonjol – Rasuna Said – Mampang
(putar balik) – kembali – Sudirman – Prof. Dr. Satrio (putar balik) – Sudirman – Prapanca (putar balik) – Sisingamangaraja (putar
balik) – Sudirman – GBK. Dengan start 04.00 dan finish 5 jam, matahari terbit di km 17 (lari ke utara, matahari dari timur laut);
adegan 7 dipindah ke km 33 sesudah putar balik karena di situ lari menghadap matahari. Jam start 2027 belum diumumkan.
omPik 23 Des: "Gas, gedung asli" → dirender jadi video, gedung dari denah asli. Peta diambil dari Overture Maps rilis 2026-12-16.0
(OpenStreetMap + Google + Microsoft), tanpa izin akses tambahan. **Tiga gambar uji sudah dibuat** (adegan 1, 3, 6):
[1](mockup/film-rute/adegan-1.jpg) · [3](mockup/film-rute/adegan-3.jpg) · [6](mockup/film-rute/adegan-6.jpg). Skrip: `tools/film/`.
Di tepi rute (150 m) ada 630 gedung besar (>800 m²); 68% punya data tinggi/jumlah lantai, sisanya perkiraan. Adegan 6 dipindah ke
km 17,5 karena di situ sisi timur rendah, jadi matahari terbit terlihat dari jalan. Tinggi gedung ×1,5 hanya di adegan peta.
**[keputusan dashboard]** karangan: jendela, pohon, lampu, wajah pelari (model umum MakeHuman CC0), nomor dada 42.
Wajib dicantumkan di film/Tentang: © OpenStreetMap contributors, Overture Maps Foundation.
Uji kecepatan di mesin sesi ini (4 inti, tanpa kartu grafis): 41–63 detik per gambar 1280×720, jadi 1.150 gambar (48 detik, 24 fps) ±17 jam.
omPik 23 Des: tokoh tidak perlu realistis, pakai stickman dari tool dengan lari yang natural. **Sampel sudah dibuat** dari ikon pelari
dashboard (`tools/film/stick.py`): [klip gerak](mockup/film-rute/gerak-lari.mp4) · [8 fase](mockup/film-rute/stickman-gerak.jpg) ·
[adegan 3](mockup/film-rute/stickman-3.jpg) · [adegan 6](mockup/film-rute/stickman-6.jpg). Gambar pelari realistis (`adegan-3`, `adegan-6`)
diganti arah ini. **[keputusan dashboard]** satu putaran 1,73 m dalam 0,71 detik (±6:50/km, 169 langkah/menit), tumpuan 31%.
omPik 23 Des: "tambahkan plasma cahaya yang mengekor di belakang stickman ketika lari / gas animasi kasar". **Sudah dibuat:**
[animasi kasar](mockup/film-rute/animasi-kasar.mp4), 9 adegan, 45,4 detik (larutan antar-adegan memotong 2,6 detik), 24 fps, gambar kecil
(640×360, peta 512×288, dibesarkan ke 960×540). Skrip: `film.py`, `plasma.py`, `rakit.py`.
**[keputusan dashboard]** plasma = jejak asli tiap sendi, 1,9–3,2 m terakhir (Kuningan 15 m supaya terlihat dari drone); saat berdiri di
Monas tidak ada plasma; di peta plasma menjadi garis biru/oranye di sepanjang rute. Adegan 2 dilihat dari depan, bukan dari belakang,
karena Monas ada di belakang garis start. Adegan 6 gerak lambat 0,45×. Pelari di Bundaran HI berjarak ±2 m supaya keduanya terlihat.
Belum ada: napas, berkas cahaya di sela pohon (adegan 7), pita finish, penonton, nama + estimasi, sumber peta di layar. Bangku stadion
masih pola acak. Di bagian rute yang dilewati dua kali, biru dan oranye bertumpuk jadi ungu.
Uji mutu penuh 1280×720: 69 detik (adegan 3) dan 45 detik (adegan 6) per gambar → 1.152 gambar ±14–22 jam di mesin sesi ini.
omPik 23 Des: "agak kurang menggambarkan tool nya ya". Mockup opsi: [`film-tool.html`](mockup/film-tool.html). **A** linimasa dashboard
menjadi jalan (satu pasang menara = satu minggu, rangka = target Excel, isi = km Garmin, papan jalan = lampu harian, sesi = duel),
±35 dtk · **B** film Jakarta + angka ditempel · **C (saran)** A dulu, gerbang 42K membuka ke Jakarta, berakhir di halaman utama, ±45 dtk.
Bagian linimasa diusulkan digambar langsung di browser (WebGL) supaya angka ikut data terbaru; Jakarta tetap video.
Gambar kunci: `tools/film/dunia.py` (data demo). omPik 23 Des: **pilih C**. Render penuh hanya untuk bagian Jakarta (±13 detik = ±312 gambar, ±4–6 jam di mesin sesi).
Animasi kasar C jadi (23 Des, 48 dtk): [`film-c.html`](mockup/film-c.html) (digambar langsung, WebGL) dan
[`opsi-c-kasar.mp4`](mockup/film-rute/opsi-c-kasar.mp4) (rekamannya). Kode: `tools/film/linimasa/`.
Belum: versi tegak HP, render halus Jakarta (adegan 2, 3, 6, 9), lampu/sesi/estimasi dari DATA (sekarang diketik dari halaman demo),
gambar halaman dari dashboard asli, versi ringkas, uji kelancaran di laptop omPik. Menunggu: alur dan tempo disetujui.
omPik minta gaya visual Your Name (Shinkai). Mockup: [`film-gaya.html`](mockup/film-gaya.html), kode `tools/film/gaya/`.
Siang + senja, Jakarta digambar langsung (render Blender tidak perlu lagi). **P1 pelari anime dipilih.** Wajah: Taofik berkacamata + janggut tipis, Reza berjenggot penuh, tanpa topi (rambut masih tebakan). Wajah tanpa mata, alis, dan mulut; area mulut Reza tanpa rambut. Plasma 16 garis (kepala: mengalir di atas rambut), 1,6× lebih panjang, berkilau. Menunggu: "gas" animasi kasar. **Gerbang jarak:** gerbang kotak ditolak (24 Des); **G2 umbul-umbul bambu dipilih** (G1 balon lomba dan G3 lengkung cahaya tidak dipakai). Fase yang mulai tepat setelah lomba ditulis di kain lomba itu ("23 Jan · lalu Absorb") [keputusan dashboard]. **"Gas" animasi kasar (24 Des):** [`gaya-kasar.mp4`](mockup/film-rute/gaya-kasar.mp4), 48 dtk 720p, semua digambar WebGL termasuk Jakarta (km 5, 17,5, 33, dan finish). Halaman berubah jadi dunia lukis dari kaki pelari; gerbang 42K jadi pintu ke Jakarta; tangan terangkat di finish [keputusan dashboard].
**Masukan omPik (24 Des)** atas animasi kasar: label km/pace/nama jalan terlalu polos; papan lampu terlalu standar; stickman awal kehilangan
satu kaki; perpindahan 2D ke 3D, masuk hari lomba, dan finish kurang dramatis; tempo; kamera. Lalu: "aliran plasma yang ada di kepala,
tolong pindahkan ke bahu kanan dan kiri".
Mockup revisi: [`film-gaya-2.html`](mockup/film-gaya-2.html) (gambar diam). Sudah dibetulkan di kode: kaki (stickman terbenam di bawah
halaman) dan plasma (tidak ada lagi yang mulai di kepala). Usulan: label **A** perlengkapan lomba (saran) atau **B** tulisan cahaya; lampu
**L1** lampion (saran), **L2** cincin cahaya, atau **L3** cuaca; halaman pecah lalu jatuh dari langit; hitung mundur 172 ke 0 sebagai awan;
start bersama kerumunan saat matahari terbit; finish dengan penonton, pita, meriam konfeti, balon; tempo baru dengan tiga gerak lambat.
(Sudah dijawab, lihat di bawah.) Menunggu: pilihan label, pilihan lampu, dan "gas" untuk membuat ulang animasi 48 detik. Belum: uji kelancaran di laptop, perkecil data kota dan pelari, versi tegak, data asli. **Belum boleh dipasang di dashboard.**

Jawaban omPik atas revisi pertama (24 Des): label = **B, tulisan cahaya**; lampu = **L2, cincin cahaya**. Permintaan baru:
latar supaya tulisan terbaca, angka dan nama jalan di Rasuna Said dan Prapanca ditembus pelari lalu meledak jadi awan berkilau,
titik latihan tetap tersorot setelah dilewati, semua umbul-umbul berkibar (tidak berlebihan).

Mockup revisi ke-2: [`film-gaya-3.html`](mockup/film-gaya-3.html) (gambar + 4 klip pendek).

| Hal | Pilihan | Saran |
|---|---|---|
| Latar tulisan | ~~K1 asap nila, K2 asap warna lawan, K3 serbuk kilau, K4 jendela malam~~ diganti asap tipis dari video omPik (di bawah) | |
| Titik latihan | T1 rasi bintang pelari (13 titik = 13 sendi, lengkap di 42K), T2 untaian lampu, T3 setahun dari atas | T1, T3 boleh ditambah |
| Muncul dan meledak | mengikuti dua video omPik; di Prapanca lalu muncul estimasi maraton | klip `tembus-rs2`, `tembus-pr2` |
| Umbul-umbul | riak dari tiang ke ujung kain, irama tiap bendera berbeda | klip `tembus-bdr` |

Tempo ikut disesuaikan (total tetap 48 detik, melambat sebentar di tiap gerbang). Bentuk rasi, 13 titik, dan lama perlambatan = [keputusan dashboard].
**Dua video acuan dari omPik (24 Des)**, hanya untuk dipelajari geraknya, tidak disimpan di repo. (1) Benda berubah jadi awan: asap muncul dari dalam,
dalam ±0,1 detik seluruh bentuknya jadi asap, mengembang cepat lalu melambat, tepi terurai, sisa kilau; total ±1,6 detik. (2) Benda muncul dari asap:
gumpalan datang sekaligus, terbuka dari tengah ke tepi dalam ±0,15 detik, asap terdorong keluar, kilau tertinggal. Pesan tambahan omPik: "selalu keluar asap
dan sparkling putih keemasan", "asapnya jangan terlalu tebal, tipis saja". Diterapkan di `kabut.js` (asap bervolume; angkanya sendiri yang jadi asap),
juga untuk latar duel, cincin lampu, dan estimasi. Satu lokasi butuh ±3,7 detik, jadi tempo Rasuna Said dan Prapanca ditambah [keputusan dashboard].
**Revisi ledakan (24 Des):** omPik: ledakan sudah bagus, buat menyebar lebih jauh dan terseret pelari; awan kemunculan terlalu tebal, samakan dengan animasi ledakan.
Diterapkan: kemunculan memakai aliran ledakan yang sama dengan tebal 0,30× [keputusan dashboard]; sebaran per arah berbeda kecepatan (`uSb`); ekor asap berpusar dan kilau per pelari
(`ekor`, `jejakK`); awan terbuka di sekitar pelari; kamera Rasuna Said bergeser ke samping setelah ditembus. Angka utuh ±0,3 detik setelah mulai muncul.
Ikut diperbaiki: asap latar sempat berganti warna mendadak saat fase muncul selesai (ada juga di klip sebelumnya); `loncat.py` sekarang memeriksa klip dari lonjakan seperti itu.
omPik 24 Des: **"Gas dengan T1"** (rasi bintang pelari). **Film 48 detik versi kedua jadi:** [`film-gaya-48.mp4`](mockup/film-rute/film-gaya-48.mp4), 1280×720, 30 fps, tanpa suara;
halaman: [`film-gaya-4.html`](mockup/film-gaya-4.html). Kode: `tools/film/gaya/film3.js`.
Isi: halaman pecah dan mereka jatuh, 4 gerbang yang sudah lewat, cincin lampu, duel sesi, hari ini, 6 gerbang hitung mundur sampai rasi lengkap, gerbang 42K membuka ke start,
Rasuna Said, Prapanca, finish, lalu kembali ke halaman utama. Latihan yang mulai tepat setelah lomba menyala bersama gerbang lombanya (Absorb dengan Half, Marathon dengan Tes 10K).
**[keputusan dashboard]** baru: buram gerak di bagian cepat; ukuran, tempat, dan waktu teks; angka hitung mundur = hari dari tanggal lomba atau awal fase itu ke 13 Juni 2027; jumlah serpihan; posisi kamera.
Angka di film masih data contoh. Menunggu: persetujuan film. Sesudah itu, masing-masing perlu "gas" sendiri: pasang di dashboard (dengan sumber peta), uji kelancaran di laptop, versi tegak HP, data asli.

**Masukan omPik atas film 48 detik (24 Des)**, bagian "Awal, 0–6,5" dan "Lomba, 31–40,8". Mockup: [`film-gaya-5.html`](mockup/film-gaya-5.html).
omPik 24 Des: "coba buat filnya per section, jadi aku bisa revisi bertahap" → film dibagi sembilan klip bernomor, `bagian-1` sampai `bagian-9`:
1 pembuka · 2 jalan latihan · 3 cincin lampu · 4 duel sesi · 5 hitung mundur ke 42K · 6 gerbang Hari lomba · 7 Rasuna Said · 8 Prapanca · 9 finish dan halaman utama.
Revisi menyebut nomor bagian; hanya bagian itu yang dirender ulang. Film utuh digabung setelah semua bagian disetujui.

| Permintaan | Yang dibuat |
|---|---|
| Stickman melompat, jatuh dari langit dengan putaran, menjadi Taofik dan Reza, mendarat bersama bar yang menjadi gedung | satu gerak kamera tanpa potongan sampai detik 4,4; dua salto, satu putaran badan, mendarat di 5,0; bar halaman berdiri satu per satu menjadi gedung minggu yang sama |
| Angka lomba dengan satuan KM | "17,5 KM" dan "33 KM", satuannya 0,46× tinggi angka; ikut meledak |
| Prapanca kosong, tidak ada umbul-umbul | umbul-umbul di dua sisi, bendera kecil melintang, penonton; di Rasuna Said beberapa umbul-umbul |
| Tempo Rasuna Said dan Prapanca lambat | 3,7 → 2,5 detik dan 3,7 → 3,0 detik; film jadi 46,1 detik |
| Cincin lampu harian seperti KM yang ditembus | cincin menjadi asap tipis + kilau putih keemasan, terseret pelari |
| Gerbang Hari lomba polos | tiga pilihan: A pita melengkung, **B terowongan cahaya (saran)**, C layar LED |

**[keputusan dashboard]** jumlah salto, tinggi lompatan, lama tiap bagian, jumlah dan warna umbul-umbul, bentuk gerbang, asap cincin 0,6× tebal ledakan KM.

**Revisi bagian 1 dan 6 (24 Des).** omPik: "pilih 6B, tapi buat lorongnya lebih panjang agar cahaya lampu berjalannya lebih jelas terlihat"; "teknik morphing dari bar
jadwal menjadi gedug lebih smooth lagi dan terlihat jelas"; "berikan tambahan sparkle cahaya ketika morphing dari stickman ke tokoh pelari".

| Permintaan | Yang dibuat |
|---|---|
| Bar menjadi gedung lebih halus dan jelas | tiap bar butuh 1,55 detik (sebelumnya ±0,2 detik): terangkat, berdiri, membesar, lalu garis cahaya mengubahnya jadi gedung dari bawah ke atas; mulai bergiliran; kamera naik dan menunggu; serpihan kertas dan debu dikurangi |
| Kilau saat stickman menjadi tokoh | tiga benang cahaya emas naik bersama garis perubahan, kilau berputar keluar, semburan bintang di akhir; arah langit diganti ke yang biru supaya kilau terbaca |
| Lorong 6B lebih panjang | 42 bingkai sepanjang 53 m (sebelumnya 10 bingkai, 10 m); lampu redup di antara cahaya yang berjalan 22 m/detik; kamera masuk ke lorong |
| Kaca gedung di bagian 1 satu warna, tidak ada yang bercahaya | kaca menyala tadinya hanya mengikuti senja; sekarang ±34% kaca menyala acak juga saat siang, hidup satu per satu setelah garis cahaya lewat. Awal bagian 2 dan 4,5 detik pertama bagian 5 (juga siang) ikut disamakan |

Lama bagian 1: 6,5 → 8,2 detik; bagian 6: 2,4 → 3,5 detik; film jadi 48,9 detik. Di 0,6 detik terakhir bagian 5 lorong baru terlihat di dalam portal.
Gambar bagian 3, 4, dan 7–9 tidak berubah. **[keputusan dashboard]** lama tiap bagian, jumlah bingkai, kecepatan cahaya, jumlah kilau, bagian kaca yang menyala.
**Bagian 1 disetujui** (omPik 24 Des: "Sudah pas"). Menunggu: masukan bagian 2–9 (bagian 6 memakai lorong baru), lalu "gas" untuk menggabung film utuh 1280×720.
Film tetap belum boleh dipasang di dashboard.

**Komet dibatalkan (24 Des).** omPik sempat meminta komet seperti di video acuan; mockup tiga tempat sudah dibuat (commit `5f0bac3`), lalu omPik memutuskan:
"ga usah ada adegan komet, bungkus gas". Mockup dan kodenya dikeluarkan dari repo.

**Film utuh (24 Des).** Sembilan bagian digabung tanpa perubahan isi: [`film-gaya-6.html`](mockup/film-gaya-6.html).

| Bentuk | Berkas | Ukuran |
|---|---|---|
| Landscape | [`film-utuh.mp4`](mockup/film-rute/film-utuh.mp4) | 1280×720, 48,9 detik, 30 fps, tanpa suara |
| Tegak (omPik: "buat juga untuk versi portrait") | [`film-utuh-tegak.mp4`](mockup/film-rute/film-utuh-tegak.mp4) | 720×1280, waktu dan isi sama |

Versi tegak disusun ulang, bukan dipotong: halaman pembuka dan penutup berbentuk HP; stickman bertumpuk atas-bawah saat salto; cincin lampu lebih kecil dengan tulisan di atasnya;
pace Reza dan Taofik bertumpuk; angka hari di atas rasi; nama jalan di atas angka KM; kamera lebih lebar supaya keduanya tetap terlihat.
**[keputusan dashboard]** semua letak dan kamera versi tegak. Belum: pasang di dashboard, data asli, uji kelancaran di laptop dan HP. Masing-masing perlu "gas" sendiri.

**Mockup pemasangan di dashboard (24 Des).** [`film-pasang.html`](mockup/film-pasang.html), klip [`pasang-alur.mp4`](mockup/film-rute/pasang-alur.mp4) dan
[`pasang-angka.mp4`](mockup/film-rute/pasang-angka.mp4). Alurnya: halaman asli membesar ke arah pelari mengikuti kamera film (detik 0–0,7), film berjalan, lalu saat layar putih (detik 46,87)
halaman asli muncul lagi dengan konfeti yang masih jatuh. Pilihannya hanya sumber angka:

| Pilihan | Angka | Gedung dan letak "Hari ini" | Sisa kerja |
|---|---|---|---|
| P1 video apa adanya | contoh | tetap minggu ke-27 | pasang saja |
| **P2 video, angka dari data** (saran) | asli, ditulis dashboard di atas video dengan jejak kamera per gambar | sesuai tanggal render, render ulang tiap lewat satu gerbang | render ulang tanpa angka, tulis lima adegan (cincin lampu, duel, km minggu ini, hari lagi, estimasi) |
| P3 film dibuat di laptop dari data | asli | asli | uji kecepatan di laptop, perkecil bahan (±160 MB) |

Sama di semua pilihan **[keputusan dashboard]**: putar otomatis sekali per browser + tombol Tentang, ringkas = film yang sama dipercepat jadi 25 detik, file di `dist/film/`, film intro lama (17b) jadi cadangan
kalau folder itu tidak ada. Yang perlu dibereskan saat pasang: di HP peralihan masuk berbayang ±0,15 detik karena halaman HP di film (`halaman-tegak.html`) sedikit beda dengan halaman asli.
Contoh P2 di mockup baru untuk Duel landscape.

omPik 24 Des: **"Gas P2"** → **terpasang** ([gambar](mockup/film-rute/p2-di-dashboard.jpg)). Kedua film dirender ulang tanpa angka (1.409 gambar per bentuk, di luar angka sama persis dengan film yang disetujui);
`pacelab/web/film/film.js` menulis angka dari data di atasnya. Peralihan di HP sudah tidak berbayang. Ukuran 39,6 MB, disalin ke `dist/film/`. Isi README bagian "Film pembuka".
**[keputusan dashboard]** duel = hari terakhir keduanya lari; film hanya diputar sampai gerbang berikutnya (23 Jan 2027) dan kalau tanggal lomba di Excel masih sama, selain itu intro lama;
tidak diputar otomatis kalau halaman sudah dipakai; lampu kurang = cincin oranye 72%, buruk = merah 45%, tanpa data = abu.
Belum: isi menara dari km asli (sekarang data demo; perlu `dist/dashboard.html` asli saat render ulang), uji kelancaran di laptop dan HP omPik. **Render ulang berikutnya: sesudah Half, 23 Jan 2027.**

## 27. Film intro alternatif 3D "dari fajar sampai finish" — omPik: terlalu berwarna; diganti arah rencana 28 (23 Des)

Mockup: [`docs/mockup/intro-3d.html`](mockup/intro-3d.html) (satu file, tanpa library dan tanpa internet, WebGL2). 41,6 detik,
8 adegan: Fajar (drone turun ke garis start) · Siap (3-2-1) · Start · Pesisir (kamera mengitari kedua pelari) · Kota (tinggi
gedung = km minggu itu, biru Taofik, oranye Reza) · Senja (gapura 15K–30K, tele melawan matahari) · Finish (gerak lambat,
pita, kembang api) · Duo (judul, lalu lingkaran putih membuka halaman utama). Transisi: whip pan, kibaran bendera, zoom.
Layar tegak ikut menyesuaikan. Angka di mockup = data demo; bila dipakai, diambil dari DATA seperti film 17b.
Belum diuji di kartu grafis asli (di sini hanya perender perangkat lunak); resolusi turun sendiri bila laptop berat, dan bila
WebGL2 tidak ada, film 17b yang dipakai.

## 26. Tab Sesi mencatat semua aktivitas, Excel tetap acuan — **S1 sudah dibuat** (22 Des); perlu cek data asli

Hasil `inspect` 22 Des: key pribadi **boleh** membaca daftar semua aktivitas. Taofik 60 hari: running 23, strength_training 1.
Reza: running 13, **track_running 8**, breathwork 4. RPE/feel ada di ringkasan lari kedua pelari. Tindak lanjut: lari jenis
lain (track_running dst.) yang tidak muncul di daftar "running" ikut diunduh lewat daftar semua aktivitas; breathwork tampil
sebagai "Latihan napas" (tambahan). Catatan: tidur Taofik 20–22 Des kosong di Garmin (sleepTimeSeconds dan HRV semalam null).

Cek 22 Des: Excel dibaca saat build (Update Dashboard.bat / `pacelab.py build`), bukan oleh dashboard.html; sync hanya
mengunduh aktivitas lari; tab Sesi hanya menampilkan hari lari. Mockup:
[`docs/mockup/sesi-semua-aktivitas.html`](mockup/sesi-semua-aktivitas.html). S1 semua hari Excel (kekuatan dan istirahat
ikut; kekuatan dicocokkan ke aktivitas Garmin, tidak ada = "tidak tercatat"), aktivitas di luar Excel = pil "tambahan" di
harinya (tidak dihitung ke km lari); kepala minggu km · lari x/y · kekuatan x/y (§10: 2× seminggu) · +tambahan; RPE dari jam
di kartu lari; kaki halaman "Rencana dari Excel dibaca …" + file baru `Bangun Ulang.bat`. S2 sama, tambahan dikumpulkan
per minggu. Perlu dicek dulu: key pribadi boleh mengunduh aktivitas selain lari (probe lewat `inspect`).
Rencana Google Apps Script (22 Des): **dibatalkan** omPik.

## 25b. Kartu bagian Arah tidak melayang saat hover — dicatat, dikerjakan nanti (omPik 22 Des)

## 25. Bug lampu 16 Nov + kartu tidak melayang (16 Nov) — **sudah dibuat**

1. Alasan Kuning menyebut "HRV Seimbang" padahal penyebabnya HRV semalam di bawah normal → sekarang "HRV semalam 39 (normal ≥41)";
   status LOW/UNBALANCED disebut "Status HRV …" dengan jumlah harinya.
2. Baris lampu di Ringkasan memakai aturan sesi hari ini saja: long run hari ini → gerbang hari itu; hari lain → "latihan keras
   hari ini jadi lari santai" / "hari ini istirahat" / "lari santai hari ini sesuai rencana" + "long run: dinilai <hari> pagi"
   (hari long run setelah overrides.json / tukar sesi). Baris "Long run <hari>" dan aturan 110% memakai hari yang sama.
3. Kartu tidak melayang di build omPik: tidak bisa diulang dengan data demo (semua 16 kartu naik 3 px, juga setelah intro).
   Dugaan: error JavaScript dengan data asli menghentikan sisa halaman. Tiap bagian sekarang dibuat terpisah (satu bagian gagal
   tidak menghentikan yang lain) dan errornya tampil di kotak merah bawah layar untuk dikirim ke Claude.

## 24. Sisa aturan dokumen: alarm volume (§4) dan defisit (§9) — **V2 sudah dibuat** (16 Nov)

Dibuat V2. Supaya seimbang: kartu Berat dipindah ke sebelah Jarak (Long run + Decoupling di baris bawah), keduanya satu
kisi bersama (judul, baris kesimpulan, grafik, deret 6 minggu sejajar); kartu Berat mendapat deret "Perubahan berat per
minggu" (turun > 0,5 kg ditandai, §9) sebagai pasangan deret ACWR. Perbaikan efek mengambang kartu Tidur/HRV/Body Battery:
kelas `sub` bentrok dengan subjudul header (animasi `forwards` menahan posisi kartu), diganti `rg`.


Mockup: [`docs/mockup/alarm-volume-defisit.html`](mockup/alarm-volume-defisit.html). V1 satu baris per pelari: kartu Jarak
"ACWR x,xx" (minggu terakhir ÷ rata 4 minggu sebelumnya, alarm > 1,3) + kenaikan 2 minggu (waspada > 30%); kartu Berat
"Defisit boleh / stop" (stop: fase Absorb, Ramadan, Marathon, Taper, lampu merah, status HRV Low/Unbalanced) + fase tanpa
defisit berikutnya. V2 = V1 + deret ACWR 6 minggu di bawah grafik Jarak.

Dibereskan 16 Nov ("gas semua rencana"): uji 4c memakai id lari dari omPik (Reza 24923290410, Taofik 24923291752);
`garmin_probe.py` disalin ke `tools/` (hasil probe_output/ tidak di-commit); rencana 1, 9, 17 dan 3 ditutup (sudah
digantikan tab Sesi, lap dari FIT, film intro 17b, dan uji decoupling 4c). Arsip sesi lama "Garmin Personal API downloader"
butuh izin omPik. Pull request ke `main` belum dibuat (tunggu perintah eksplisit).

## 23. Lanjutan 19 poin 6 (kecepatan jam + suhu, RUMUS 15 Nov) — **sudah dibuat, uji data asli 10/10 lulus** (15 Nov)

Hasil `pacelab.py uji` di laptop omPik: 4a directSpeed dan kolom sp vs FIT enhanced_speed selisih 0,000 m/s (directSpeed ada
di data detail) · 4b 6 strides 19s/5:49 · 16/5:21 · 20/4:40 · 17/5:15 · 21/4:47 · 23/4:43 · 4c Reza (id 24923290410, 05:56)
2,8 / 4,3 %, Taofik 4,9 / 8,3 % · 4d jalan kaki Taofik 18:20 dari 2:32:17 (12,0 %), Reza 21:17 dari 2:33:20 (13,9 %) → tidak
berlaku · 4e Reza 11 dari 16 km di atas 152 (km 6–16) ditandai, Taofik 0 km di atas 150 · 4f Reza merah (LOW 6 hari),
16 km → gerbang dilewati (+8 km). Catatan: perkiraan omPik 22 / 26 menit jalan kaki dan "12 dari 16 km" sedikit berbeda.

- docs/RUMUS-BATAS-SUMBER.md diganti versi 15 Nov (beda dengan 10 Nov: §5b baris "Lari bareng", §6 aturan jalan kaki > 10%).
- Poin 1–2 sudah ada sejak 10 Nov: kolom `sp` (m/s) dan `tc` (°C) di streams (dari FIT `enhanced_speed`/`temperature`, cadangan
  `directSpeed`/`directAirTemperature`), dipakai untuk strides, jalan kaki, cadence lari, decoupling. Nama kolom tetap `sp`/`tc`.
  Baru: tanda "perkiraan" bila lari tanpa kecepatan jam. "Strained": 404 (inspect 10 Nov).
- Poin 3: decoupling "tidak berlaku (banyak jalan kaki)" (`dec_walk_frac` 0,10); lari bareng (`pair_hr_frac` 0,25
  [keputusan dashboard dari omPik]); gerbang merah "+x km".
- Poin 4: `python pacelab.py uji` menjalankan 4a–4f di laptop omPik (data asli tidak ada di lingkungan Claude).

## 22. Kartu Tidur, HRV, Body Battery — **R1 + blok sejajar sudah dibuat** (11 Nov)

R1 sejajar: tiap kartu enam blok dalam satu kisi bersama (CSS subgrid): judul · kesimpulan Taofik · kesimpulan Reza ·
blok Taofik · blok Reza · catatan. Baris yang meninggi (mis. Saran) ikut meninggikan baris yang sama di kartu lain.
Teks kesimpulan dipendekkan jadi satu baris (Tidur "rata 6:55 · +25 mnt dari target", Body Battery "rata 74 · ≥ 50 hijau").

Masalah: kartu Tidur dan Body Battery banyak ruang kosong karena kartu HRV (angka + grafik per pelari) lebih tinggi.
Mockup: [`docs/mockup/pemulihan-kartu.html`](mockup/pemulihan-kartu.html). R1 tiga kartu seragam (Tidur: semalam /
rata-rata / target min + grafik kecil per pelari dengan garis target; Body Battery: pagi ini / rata-rata / terendah +
garis 50 dan 40) · R2 HRV kiri setinggi dua kartu, Tidur + Body Battery bertumpuk kanan · R3 HRV selebar layar
(Taofik dan Reza berdampingan), Tidur + Body Battery berdampingan di bawah.

## 21. Catatan omPik 10 Nov — **sudah dibuat** (11 Nov)

Mockup: [`docs/mockup/pegas-kalkulator.html`](mockup/pegas-kalkulator.html) (kalkulator sekarang vs baru; pegas lama vs baru
dengan grafik tarikan dan tombol simulasi touchpad: lama tertahan 2,13 dtk, baru 0,37 dtk).

1. **Kalkulator target lomba: jendela tidak mengikuti desain jendela lain.** Penyebab: `#rcx` memakai scrollbar bawaan
   browser (`.rcx .ssx-body{scrollbar-width:thin}`), bukan scrollbar sendiri `ownScroll` yang muncul saat menggulir dan
   hilang saat diam. Isinya juga tidak punya pegas di ujung, karena `bounce()` hanya dipasang lewat `ownScroll`.
   Rencana: samakan dengan jendela detail sesi (`#ssx`): wadah isi + `.sbar` + `ownScroll(...)`.
2. **Pegas di ujung terasa tidak halus, ada jeda beberapa detik.** Penyebab: `bounce()` baru melepas pegas 140 ms setelah
   event wheel terakhir. Touchpad dan Magic Mouse terus mengirim event inersia selama 1–3 detik, jadi isi tertahan tertarik
   sampai inersia habis. Pegas balik juga memakai kurva CSS dengan lewat-titik (overshoot), tidak seperti iPhone.
   Rencana (perilaku iPhone): tarikan makin berat dengan rumus karet iOS `(1 − 1/(x·0,55/d + 1))·d`; event inersia
   setelah mentok tidak menahan isi (pegas langsung balik begitu dorongan melemah); pegas balik pakai fisika pegas teredam
   kritis (tanpa lewat titik nol, ±0,4–0,5 dtk); momentum saat menabrak ujung ikut jadi pantulan kecil. Berlaku untuk semua
   tempat yang memakai `bounce()` (halaman, jadwal, detail sesi, decoupling, feed, kalkulator). `prefers-reduced-motion`
   tetap tanpa pegas.
3. **Decoupling cocok** dengan data asli (dicek omPik setelah Update).

## 20. Perbaikan kecil dari screenshot 7 Nov (10 Nov) — **sudah dibuat** (1–4)

1. Detail hari: blok tengah (tanggal, judul rencana, tanda "dipindah dari…") mengulang baris linimasa tepat di atasnya → hapus
   yang di detail, sisakan tombol "Simpan untuk Claude" (dan tanda tukar sesi cukup di baris linimasa).
2. Temuan dari screenshot yang sama: Reza 7 Nov (lomba 10 km, berhenti di 5 km) ditebak "dipindah dari Selasa". Tebakan otomatis
   tukar sesi tidak boleh memindahkan lari di hari lomba/tes; lomba yang tidak selesai dinilai "tidak selesai" (§5b), bukan
   sesi Selasa. Juga: kepatuhan Taofik 100 karena lomba hanya dinilai jarak (lihat 19, poin 1).

3. Detail hari: bagian "Efek latihan" dan "Data Garmin" dipindah ke urutan terakhir (setelah kesimpulan per pelari).
4. Tombol "Lap jam / Per km" mengubah tinggi grafik (video 10 Nov): Lap jam memakai 18–46 px per km (10 km ≈ 470 px), Per km
   memakai baris tetap 17 px per km (10 km ≈ 170 px). Bukan keputusan desain; dibuat di waktu berbeda. Usul: Per km memakai
   skala jarak yang sama dengan Lap jam, jadi tinggi tetap dan yang berganti hanya batangnya.

## 19. Catatan dari Claude project (10 Nov) — kelompok penilaian **sudah dibuat** (poin 1, 3a, 4, 5, 9 + lampu §7b); data **sudah dibuat** (2 overrides.json, 6 kecepatan jam + suhu + strides, 8 decoupling dari kecepatan jam, 12 data HRV 7 hari); tampilan baru **sudah dibuat** (10 kalkulator target lomba, 11 aturan 110%, 12 kartu HRV, 14 cek pacing berdua)

Update 10 Nov: `docs/RUMUS-BATAS-SUMBER.md` diganti versi 10 Nov dari Claude project (§1 tukar sesi lewat `overrides.json`,
§3 tempo ≤4 / ≥5 km, §3b target lomba, §4 jarak termasuk strides, §5 strides, §6 kecepatan dari jam + "tidak berlaku",
§7 gerbang memakai pagi hari sesi, §7b aturan lampu). Kriteria uji: `docs/KRITERIA-UJI.md`.
Kode belum diubah; perbedaan dokumen ↔ kode dan pertanyaan dilaporkan ke omPik dulu (aturan CLAUDE.md).

Jawaban omPik (10 Nov, dokumen + kriteria uji versi 2): angka baru masuk §5b (pace ambruk >5%, melambat di akhir >15 dtk,
jalan kaki ≥10 dtk, tidak selesai <90%, start terlalu cepat >10 dtk, pacing berdua 2 mnt / 15 dtk / 30 dtk); HR = batas masih
boleh; jarak dan "gerbang dilewati" dua baris; lampu 4 tingkat §7b (RHR +5 Kuning, +7 Oranye, dibanding rata-rata 7 hari;
UNBALANCED Kuning, ≥3 hari Oranye; LOW/POOR ≥3 hari Merah); "Strained" dicek lewat inspect; suhu km terakhir manual
(kosong: suhu start + 1°C per 30 mnt); HRV unduh ulang sekali; pause tidak disimpan, tampil "berhenti x:xx".

Hasil `inspect` 10 Nov (kedua pelari): training status dan training readiness = **404** → "Strained" tidak tersedia;
lampu Merah hanya dari HRV (§7b). Splits tetap 404; FIT tetap BOLEH (Taofik 14 lap, Reza 6 lap). Field yang ada tetapi
belum dipakai (belum direncanakan): `lactateThresholdBpm` per lari (Reza), `directWorkoutRpe`/`directWorkoutFeel` dan
`avgGradeAdjustedSpeed` (Taofik), `baseline.lowUpper` HRV, skor tidur.

Sisa beda dokumen ↔ kode setelah jawaban itu:
- Lampu sekarang: Oranye juga karena Body Battery <40 saja (§7b: itu Kuning), Merah karena RHR +7 (§7b: Oranye), RHR dibanding
  median 28 hari (§7b: rata-rata 7 hari; profil RHR Taofik 55, Reza 61 belum ada di config.json), UNBALANCED belum dibedakan.
- Gerbang di kode punya baris "ganti easy 8 km" (tidur <5, BB <30, HRV rendah) yang tidak ada di §7 → dihapus atau dimasukkan ke dokumen?
- §5b jalan kaki ≥10 dtk: dibaca sebagai total di segmen (Uji 1a menghitung km 7 yang hanya 0:08).
- §3 tempo ≤4 km / ≥5 km: config.json perlu dua rentang tempo.

Keputusan omPik ("ikuti arahan Claude project"): baris "ganti easy 8 km" dihapus (tidak ada di §7); jalan kaki ≥10 dtk = total
di segmen, km yang ada jalan kakinya ditandai. Mockup: [`docs/mockup/penilaian-v3.html`](mockup/penilaian-v3.html) — menunggu "gas".

Hasil cek kode (✔ benar · ◐ sebagian · ✖ sudah ada / tidak tepat):

| # | Catatan | Hasil cek | Keterangan |
|---|---|---|---|
| 1 | Lomba/tempo hanya dinilai dari jarak | ◐ | Lomba: benar, hanya "Jarak" (tidak ada cabang penilaian lomba). Tempo: sudah ada pace & HR per lap/km tempo + pemanasan. Belum ada: pace melambat di akhir, km dengan jalan kaki, target pace lomba |
| 2 | Tidak ada tukar sesi | ✖/◐ | Sudah ada (T3: otomatis + "⇄ Nilai sebagai…"), tapi pilihan manual hanya di browser. `overrides.json` yang dibaca build (dan Claude project) belum ada |
| 3 | Gerbang pagi tidak konsisten | ◐ | "Long run Sabtu" = aturan §7 (tidur + Body Battery) dan sesuai dokumen; lampu merah dari HRV/RHR (tabel Lampu harian) tidak ikut. Dokumen tidak mengatur lampu merah vs long run → keputusan omPik. Juga: "Long run Sabtu" dihitung dari data pagi terakhir, ditampilkan setiap hari |
| 4 | Gerbang dilewati tidak ditandai | ✔ | Gerbang hanya menurunkan batas bawah jarak; lari penuh tetap "patuh" |
| 5 | Alarm >110% karena strides/jalan kaki | ✔ | km rencana = "Total X km" atau "X km" pertama di sel; strides/pendinginan tidak dihitung kalau tidak tertulis |
| 6 | Tidak ada kecepatan jam & suhu per detik | ✔ | stream: t, jarak, HR, cadence, elevasi saja; kecepatan dihitung dari selisih jarak |
| 7 | Detik berhenti tidak tersimpan | ◐ | Stream memakai waktu timer (pause tidak ada); berhenti dengan timer jalan tetap tersimpan. Waktu total vs bergerak ada dari ringkasan Garmin |
| 8 | Decoupling beda (3,6 vs 2,8%) | ◐ | Filter sudah sama dengan §6 (HR>80, >0,6 m/s, bagi dua per jumlah record, buang 3 km menurut jarak). Beda kemungkinan dari sumber kecepatan (selisih jarak vs `enhanced_speed`) dan kerapatan data (detail Garmin vs FIT) |
| 9 | Decoupling untuk tempo/lomba | ✔ | Dinilai hanya untuk long run, tapi angkanya tetap tampil di kartu linimasa dan tabel detail untuk semua sesi; §6 bilang tidak berlaku |
| 10 | Kalkulator target lomba | baru | Riegel & koreksi panas +5% ada di §3; "koreksi kelelahan" dan "§3b" tidak ada di dokumen |
| 11 | Cek aturan 110% sebelum sesi | ✔ | Aturan ada di dokumen, belum ditampilkan di dashboard |
| 12 | Tampilan HRV lebih jelas | ◐ | Grafik HRV semalam ada; rata-rata 7 hari dan rentang normal pribadi (`hrv_low` sudah disimpan) belum tampil |
| 13 | Long run pakai aturan B, A cadangan | ✖ | Sudah dibuat (0c, keputusan omPik) |
| 14 | Cek pacing berdua (km 1) | baru | Belum ada |

## 18. "Simpan untuk Claude" dengan semua data — **D3 sudah dibuat** (11 Nov)

Mockup: [`docs/mockup/simpan-semua-data.html`](mockup/simpan-semua-data.html). D1 zip dari isi dashboard (md + CSV per km +
CSV lap + JSON Garmin + JSON hari itu) · D2 D1 + data per detik 10 minggu terakhir ikut di dashboard.html (±3–8 MB) ·
D3 D2 + pilihan yang menyalin perintah Ekspor Sesi untuk file FIT asli (dengan GPS).

## 17c. Film intro versi HP tegak (9:16) — **sudah dibuat** (layar tegak otomatis 9:16)

Mockup: [`docs/mockup/intro-film-hp.html`](mockup/intro-film-hp.html). Cerita, pelari dan durasi sama; tata letak tegak.
Rencana: layar tegak otomatis memutar versi 9:16. Revisi pelari (**sudah dibuat**): pelari intro sama persis dengan pelari
di garis program (ikon diam, tiga garis angin yang sama, keduanya bergantian memimpin), juga di kedua mockup.

## 17b. Film intro "PaceLab Duo · Road to 42K" — **sudah dibuat** (putar sekali + tombol Tentang; penuh 40 dtk dan ringkas 25 dtk)

Mockup: [`docs/mockup/intro-film.html`](mockup/intro-film.html). Presentasi animasi ±40 dtk, 7 babak, dua ikon pelari
sebagai tokoh utama: Mulai → Tujuan (hitung mundur, tonggak lomba) → Rencana (51 minggu, fase) → Pagi (lampu) →
Duel sesi (lap, jalan kaki, penilaian) → Progres (PB 5K, estimasi) → 42K (nama, 4 fitur, Masuk dashboard).
Dibuat dengan kode, angka dari data saat itu; diputar saat pertama dibuka + tombol "Tentang" di footer; suara opsional.

## 17. Intro dashboard — **ditutup** (digantikan 17b)

Mockup: [`docs/mockup/intro.html`](mockup/intro.html). I1 Garis start (hitung mundur + dua pelari, mendarat jadi header) ·
I2 Dua detak (garis detak jantung) · I3 Kabar pagi (lampu pagi + rencana hari ini + lari baru) · I4 Perjalanan 51 minggu ·
I5 = I1 + I3 (saran). Kapan muncul: setiap buka / sekali sehari (saran) / hanya setelah Update. Selalu bisa dilewati,
tanpa animasi bila "kurangi gerakan".

## 15. Usul Claude chat: cadence saat lari, menit jalan kaki, tukar sesi — **sudah dibuat** (C3 + W2 + T3)

Mockup: [`docs/mockup/usul-cadence-jalan-tukar.html`](mockup/usul-cadence-jalan-tukar.html).
- Cadence: C1 Garmin saja (sekarang) · C2 hanya detik dengan kecepatan > 1,5 m/s · C3 keduanya (lari dipakai untuk penilaian).
- Jalan kaki: detik ≤ 1,5 m/s saat jam berjalan; W1 angka per km + total · W2 + arsir di batang.
- Tukar sesi: T1 otomatis (sesi yang dilewati di minggu yang sama dicocokkan dengan lari berjarak terdekat) · T2 manual
  ("Nilai sebagai…", disimpan di browser + config.json) · T3 otomatis + bisa diubah manual.
- Ambang 1,5 m/s tidak ada di dokumen rumus → [keputusan omPik] (`coach.walk_mps`).
- Hitungan sesi minggu setelah tukar: rencana asli hari lari yang dipindah tetap "tidak dijalani" (3/4, bukan 4/4 seperti
  di mockup) [keputusan dashboard]. Selisih jarak tebakan otomatis ≤ 30% (`coach.swap_tol`) [keputusan dashboard].
- Pilihan manual hanya di browser (localStorage), belum di `config.json`.

## 16. Tooltip tertutup stylus (tablet Windows, tangan kanan) — **sudah dibuat** (P1)

Mockup: [`docs/mockup/tooltip-stylus.html`](mockup/tooltip-stylus.html). Hanya untuk pena/sentuhan (mouse tetap):
P1 tooltip pindah ke kiri-atas ujung pena · P2 papan tetap di atas grafik · P3 ketuk untuk menyematkan di pojok kartu.
Pilihan tangan kanan/kiri (disimpan di browser).

## 14. Simpan aktivitas satu hari untuk Claude chat — **sudah dibuat** (X1 + X2)

Mockup: [`docs/mockup/ekspor-sesi.html`](mockup/ekspor-sesi.html). X1 tombol "Simpan untuk Claude" di detail hari →
file .md (kedua pelari / satu pelari / salin teks): konteks program, rencana Excel, profil, kondisi pagi, ringkasan Garmin,
lap, per km, zona, penilaian pelatih, minggu itu; tanpa key/akun/GPS. X2 `Ekspor Sesi.bat` / `pacelab.py ekspor <tanggal>`
→ zip: ringkasan.md + CSV per detik + CSV lap + FIT asli per pelari (GPS hanya di FIT asli, bisa dimatikan).

## 13. Validasi kartu Arah (pace zona 2, meter per detak) — **sudah dibuat** (V1 + V2)

omPik ragu dengan hasil hitungan. Usulan: V1 jendela "rincian hitungan" di tiap kartu (daftar sesi / km yang dipakai per
minggu + angka + rumus, seperti ⓘ decoupling) supaya bisa dicocokkan dengan Garmin Connect; V2 pace zona 2 memakai lap
jam (apa adanya, sama dengan tab Lap di Garmin Connect) bila lap ±1 km tersedia, per km hitungan sendiri sebagai cadangan.
Cadence: sudah diganti ke angka Garmin per lari (29 Okt).

## 12. Data ringkasan Garmin di detail sesi — **sudah dibuat** (C)

Mockup: [`docs/mockup/data-garmin.html`](mockup/data-garmin.html). Field sudah tersimpan sejak sync FIT (runs.json "g"):
waktu bergerak/total, HR maks, ambang laktat (Reza), cadence rata/maks, panjang langkah, kontak tanah / osilasi / rasio
vertikal / power (jam Taofik), training effect aerobik/anaerobik + label, beban latihan, elevasi, suhu, kalori, langkah,
perkiraan keringat, jumlah lap. Opsi: A tabel cermin berkelompok · B kartu kecil per pelari · C efek latihan di depan + tabel.
Belum dipakai juga: data harian (SpO2, napas, stres, langkah, menit intensitas, kebutuhan tidur) — rencana terpisah.

## 11. Lap asli di detail sesi — **sudah dibuat** (L1, Lap jam utama, Per km cadangan)

Mockup: [`docs/mockup/lap-sesi.html`](mockup/lap-sesi.html). Tombol Lap jam | Per km. L1 sumbu jarak (blok setinggi jarak
lap, kedua pelari sejajar per km) · L2 satu baris per lap · L3 tabel cermin. Penilaian pelatih memakai lap bila ada.

## 8. Kartu Progres terbaik bisa dibuka — **sudah dibuat** (E2, grafik setinggi jendela, titik lebih kecil)

Mockup: [`docs/mockup/progres-detail.html`](mockup/progres-detail.html). Isi detail sama untuk semua opsi: grafik besar
(hover ke titik terdekat dalam 28 px), filter 4 mgg / 12 mgg / semua, ringkasan per pelari (tercepat, pertama, membaik,
median 4 minggu, jumlah, prediksi maraton Riegel), 5 tercepat (sorot titiknya saat disentuh), tab 5K · 10K · Half · Full.
Opsi: E1 membesar di tempat · E2 jendela di tengah (kartu terbang ke tengah, latar redup) · E3 panel dari kanan ·
E4 pita di bawah baris kartu.

## 6. Linimasa ringkas (ide 1 + 2 + 3) — **sudah dibuat**

Mockup: [`docs/mockup/linimasa-ringkas.html`](mockup/linimasa-ringkas.html). Minggu tertutup jadi satu baris tipis (±46 px);
tinggi kotak = 10 minggu (1 terbuka + 9 tertutup) atau sisa layar di bawah header ringkas bila lebih kecil; begitu kotak
dipakai (klik / scroll), halaman bergeser sampai kotak pas di bawah header ringkas.

## 7. Tes 5K 10 Okt tidak ada di grafik 5K — **sudah dibuat** (A + B)

Hasil cek data asli (29 Okt): 10 Okt Reza 4,718 km, Taofik 4,735 km; 11 Okt Reza 4,996 km, Taofik 5,024 km.
Segmen 5K butuh 5000 m penuh, jadi tes 10 Okt (keduanya) dan lari Reza 11 Okt (kurang 4 m) tidak punya titik 5K.
Penyebabnya jarak GPS, bukan sync. Opsi: A toleransi (mis. ≥ 4,9 km dihitung, waktu diskalakan ke 5000 m, ditandai ≈);
B hari tes di Checkpoint Excel selalu dihitung (waktu diskalakan ke 5000 m); C tetap ketat.
Bug terkait yang sudah diperbaiki: tanggal di tooltip grafik (dan akhir minggu) mundur satu hari di WIB karena
`toISOString()` memakai UTC — titik tercepat Taofik kini tertulis 11 Okt.

## Daftar perbaikan 1–5 — **sudah dibuat** (29 Okt): M4, A+B+C, 3a, tanpa bayangan, 10 minggu

1. **Penanda minggu aktif di batang target km mingguan** (kotak panjang di sekeliling batang minggu ini, di bawah
   lintasan) terlalu tegas. Buat lebih tenang, atau beri beberapa opsi garis yang lebih tenang. Sekarang:
   `.wkcol.now{outline:1.5px solid var(--text)}` di `pacelab/web/template.html`.
2. **Kartu Progres terbaik (5K / 10K / Half / Full) banyak ruang kosong.** Tinggi satu baris kartu ikut kartu Full
   (status target, + panas, saran), jadi 5K/10K punya celah besar antara angka dan grafik; kartu Half yang belum ada
   datanya tetap setinggi kartu lain dan hanya berisi "belum ada".
   omPik: **tinggi semua kartu tetap sama.** Usulan solusi (mockup nanti):
   - A. Grafik mengisi sisa tinggi kartu (kartu jadi kolom fleksibel), jadi celah di 5K/10K hilang dan grafik lebih tinggi.
   - B. Isi kartu Full dipadatkan (status + panas + saran jadi satu baris chip, rincian di tooltip) supaya teks semua
     kartu kira-kira sama tinggi; grafik tetap sejajar di bawah.
   - C. Kartu kosong (Half belum ada data) diisi grafik bayangan + info kapan tes Half berikutnya, bukan ruang kosong.
3. **Grafik Reza di 5K / 10K berhenti di Juli.** Sudah dicek: grafik hanya menggambar titik saat rekor membaik
   (`renderPB`, data `pb` di `metrics`). Rekor 5K Reza terakhir membaik akhir Juli, 10K pertengahan Juli; sesudahnya
   belum ada segmen yang lebih cepat, jadi garis berhenti. Garis Taofik sampai Oktober karena ia memecahkan rekor
   di Oktober. Bukan data hilang (perlu dipastikan di data asli: lari Reza Agustus–Oktober ada di Latihan).
   ~~Usulan: garis diteruskan datar sampai hari ini.~~ **omPik memilih:** tampilkan semua data — segmen 5K tercepat
   dari setiap lari (bukan hanya saat rekor membaik) — lalu highlight titik yang tercepat. Sama untuk 10K, Half, dst.
   Perlu: build mengirim usaha terbaik per lari per jarak (sekarang hanya deret rekor).
4. **Bayangan abu-abu saat hari diklik** (kartu sesi yang dibuka, mis. Reza Kamis 29 Okt) dihilangkan. Asalnya dari
   fokus F3: `.ss-box.fx2 .ss-fr.on .ss-sc{box-shadow:0 12px 32px …}`, ditambah warna gradasi kartu yang ikut terlihat
   seperti bayangan di sisi luar.
5. **Linimasa: kotak setinggi 10 minggu** (sebelumnya 8; di HP tetap maksimal 78% layar).

Mockup semua nomor: [`docs/mockup/perbaikan-1.html`](mockup/perbaikan-1.html) — menunggu pilihan dan "gas".

## 0c. Penilaian pelatih v2 + ikon transparan — **sudah dibuat** (29 Okt)

Mockup: [`docs/mockup/penilaian-pelatih-v2.html`](mockup/penilaian-pelatih-v2.html).
Diputuskan 29 Okt: jarak 95–110% (potongan gerbang tidur dihitung patuh, aturan betis diabaikan); HR hanya dinilai
di atas batas atas; long run opsi B (lewat batas hanya di 25% akhir + decoupling < 8%, cadangan A ≥ 75% km bila
decoupling tidak ada); pace santai tidak dinilai, hanya km lebih cepat dari batas cepat ditandai; tempo/interval per km
±5 dtk, km 1 tempo tidak dihitung untuk HR; pemanasan ≥ batas cepat pace santai dan HR ≤ batas atas Z2. Semua angka
dari profil pelari di `config.json`. Dicatat di README sebagai [keputusan omPik]. Ikon pelari memudar saat menutupi data.

## 0d. Linimasa 8 minggu + fokus + gradasi + lompatan pelari — **sudah dibuat** (29 Okt): F2+F3, G4, J3 tanpa pegas

Mockup: [`docs/mockup/linimasa-fokus.html`](mockup/linimasa-fokus.html). Kotak setinggi 8 minggu dengan scrollbar
yang hilang sendiri; buka satu minggu = yang lain tertutup. Fokus dipilih: F2 + F3 (pudar abu-abu + mengecil,
yang aktif terangkat dengan bayangan). Lompatan dipilih: J3 + pegas. Gradasi: G1 cermin (pekat = dekat target km) ·
G2 batang progres + garis target · G3 garis tengah + bingkai (hiasan) · G4 kartu sesi (pekat = kepatuhan); boleh gabung.

## 0b. Tab "Sesi" — T3 + A versi 7, Long run A + Cadence A — **sudah dibuat** (29 Okt)

Sudah ada di dashboard (lihat README, bagian Tab Sesi). Sisa: cek cadence/elevasi pada data Garmin asli
(kalau kosong: `python pacelab.py inspect`).

Versi 7: garis HR / cadence / elevasi ditumpuk jadi satu di jalur luar (batang pace terpisah); angka kartu Arah
opsi B (berwarna biru/oranye); setiap ▲▼ punya penjelasan bahasa sederhana saat disentuh; opsi grafik Long run
(A menuju 42K · B batang per minggu · C garis per minggu) dan Cadence (A pita target · B garis + pita ·
C jarum metronom): dipilih Long run A + Cadence A.


Versi 6 (hanya yang dikomentari): nama hari lengkap; tooltip per km satu baris per pelari; garis HR / cadence /
elevasi bisa ditumpuk langsung di atas batang pace (opsi baru) atau di jalur luar (v5); penanda pemilik angka di
kartu Arah: A nama kecil, B angka berwarna, C pil berwarna, D label langsung di grafik — menunggu pilihan.


Mockup: [`docs/mockup/tab-sesi-T3A.html`](mockup/tab-sesi-T3A.html). Data rekaan.

- T3: header besar tetap; saat di-scroll muncul header ringkas melekat (hitung mundur, progres, tab Ringkasan | Sesi).
- A: linimasa cermin dikelompokkan per minggu program; minggu aktif terbuka, minggu lain tertutup (ringkasan km dan
  sesi dijalani/terjadwal tiap pelari); klik minggu = buka/tutup.
- Klik hari: detail duel terbuka dan baris tanggal otomatis bergeser ke atas layar (di bawah header ringkas).
- Baris angka: kolom angka menyesuaikan angka terlebar; semua batang mulai dari garis putus-putus yang sama;
  tidak ada penanda unggul.
- Per km: tombol Detak jantung / Cadence / Elevasi; yang aktif ditumpuk dalam satu jalur, dibedakan jenis garis
  (HR garis penuh + titik, cadence putus-putus, elevasi titik-titik + area).
- Rencana yang belum dijalani: satu baris tipis (km rencana di kiri/kanan, tanggal di tengah).
- Satuan selalu ditulis (bpm, spm, m, j, %, /km, kg); "Body Battery" ditulis lengkap (skor 0–100, tanpa satuan).
- Arah: pace zona 2 = lintasan (titik bergerak dari 8 minggu lalu ke sekarang); meter per detak = garis miring
  dulu → sekarang; jarak per minggu = batang cermin atas/bawah; long run = tangga menuju 42K; decoupling = jarum
  di busur zona dokumen (<5, 5–8, ≥8); cadence = jejak titik di pita target.
- Data baru yang dibutuhkan dari Garmin: cadence dan elevasi per detik (sync diubah, semua lari diunduh ulang sekali).

## 0a. Tab "Sesi" (versi 3, 29 Okt malam) — sudah dipilih T3 + A

Mockup: [`docs/mockup/tab-sesi.html`](mockup/tab-sesi.html) (pilih opsi di bilah atas). Data rekaan.
Sudah diputuskan: cadence ditambah ke sync; rumus kepatuhan disetujui; pace di zona 2 dan meter per detak dua-duanya tampil.

- **Tab** (header hitung mundur + lintasan tetap terlihat): T1 judul besar + garis geser · T2 tombol pil berikon ·
  T3 header ringkas melekat di atas saat di-scroll (hitung mundur, garis progres, tab).
- **Isi Sesi**: A Linimasa cermin (Taofik kiri, tanggal di tengah, Reza kanan; terbaru di atas; dikelompokkan per MS) ·
  B Pita + duel · C Rapor pelatih (nilai mingguan A–D dari 4 pilar: konsistensi, intensitas, daya tahan, pemulihan).
- **Detail duel (sama di semua opsi), semuanya cermin**: angka di dekat sumbu, batang tumbuh keluar; penilaian
  pelatih per jenis sesi (✓ / !); grafik per km kupu-kupu (batang kecepatan + pita rentang rencana, garis HR di jalur
  luar); waktu di zona cermin; satu catatan + saran per pelari.
- **Arah**: angka Taofik rata kanan, Reza rata kiri, dua garis.
- Rumus nilai A–D (opsi C) belum ada di dokumen → [keputusan dashboard], perlu disetujui bila C dipilih.

## 0. Duel per sesi + Arah (versi lanjutan, 29 Okt) — digantikan 0a

Mockup: [`docs/mockup/duel-sesi.html`](mockup/duel-sesi.html). Data di mockup rekaan.
Menggantikan rencana 1 di bawah (B dan C sudah tercakup).

1. **Pita sesi** (monitoring + rekaman): dua jalur Taofik/Reza per hari. Bentuk = jenis sesi
   (bulat santai, kapsul long run, belah ketupat keras, titik kecil pemulihan), ukuran = jarak,
   cincin hijau/kuning = kepatuhan rencana, garis putus = sesi bolong, rencana ke depan abu-abu. 2 / 4 / 12 minggu.
2. **Kartu duel** (klik satu hari): cincin kepatuhan + kondisi pagi (tidur, BB) tiap pelari; baris cermin jarak, pace,
   HR, cadence, meter per detak, decoupling (titik = lebih baik); pace per km (dua grafik kecil satu skala, pita
   rentang rencana); HR per km (satu grafik); waktu di zona Z1–Z5 (cermin); satu catatan + saran per pelari.
3. **Arah** (tren 8 minggu, dua garis per kartu): pace di zona 2, jarak per minggu, long run, decoupling, cadence, tidur;
   angka sekarang + perubahan (hijau membaik, merah memburuk).
4. Istilah bergaris titik → tooltip bahasa sederhana + rumus (decoupling, meter per detak, pace di zona 2, cadence,
   kepatuhan, zona).

Perlu diputuskan:
- Letak: "Sesi" setelah Ringkasan; "Arah" menggantikan bagian Latihan (supaya tidak dobel) atau ditambahkan?
- Cadence: tambah ke sync (unduh ulang semua lari sekali)?
- Rumus **kepatuhan rencana** belum ada di dokumen → [keputusan dashboard], perlu disetujui
  (usulan: rata-rata jarak ÷ rencana, % waktu pace di rentang, % waktu HR di rentang).
- Pace di zona 2 dan meter per detak: tampilkan keduanya atau satu saja?

## 1. Detail hasil lari per sesi — **ditutup** (digantikan tab Sesi 0b, cadence + elevasi ada)

Mockup: [`docs/mockup/detail-sesi.html`](mockup/detail-sesi.html) (buka di browser).

| Opsi | Isi | Catatan |
|---|---|---|
| **C** Pintu masuk | Di jendela jadwal, "✓ km aktual" jadi tombol → buka detail sesi; ← kembali ke minggu itu | saran, dipasang bersama B |
| **B** Jendela detail sesi | Jarak, waktu, pace, HR rata; dibanding rencana Excel per bagian (3 km pembuka, pace & HR sisanya, durasi); grafik pace & HR per km dengan pita HR rencana; waktu di zona Z1–Z5 (dokumen §2); cek aturan 110%, batas 210 menit, jeda 48 jam (§4, §5); decoupling sesi itu | saran |
| **A** Daftar sesi | Tabel per pelari: tanggal, sesi, jarak, waktu, pace, HR; filter 4 / 12 minggu / semua; klik → B | opsional |
| **D** Cadence & elevasi | Cadence per km (target, aturan "paruh 2 turun ≥ 5", §6) dan elevasi (konteks tanjakan) | butuh ubah sync + unduh ulang semua lari sekali |

Yang perlu diputuskan juga: zona HR Taofik dan Reza beda rumus (dokumen §2), disamakan setelah lomba 10K 7 Nov.
Kalau B dipasang sebelum itu, dashboard memakai zona yang tertulis di dokumen sekarang.

## 2. Aturan dokumen yang belum dipakai di dashboard — **ditutup** (sisa dibuat di rencana 24)

| Aturan | Dokumen | Bisa tampil di |
|---|---|---|
| ~~Aturan 110% untuk tiap long run~~ (sudah, rencana 19) | §4 | |
| Alarm ACWR > 1,3 (volume minggu ini ÷ rata 4 minggu sebelumnya) | §4 | kartu Jarak per minggu |
| Kenaikan volume > 30% dalam 2 minggu | §4 | kartu Jarak per minggu |
| ~~Long run lebih dari 210 menit~~ (sudah, penilaian long run) | §4 | |
| Fase tanpa defisit (Absorb, Ramadan, Marathon, Taper) | §9 | kartu Berat |
| ~~Cadence paruh 2 turun ≥ 5~~ (sudah, "Cadence bertahan") | §6 | |

## 3. Menunggu data dari omPik — **ditutup** (decoupling 1 Nov cocok, uji 4c)

- Satu hasil decoupling dari `pacelab_analyze.py` (tanggal lari + angka) untuk dicocokkan dengan dashboard.

## 4. Lain-lain (pernah ditawarkan, belum dijawab)

- Arsipkan sesi Claude lama "Garmin Personal API downloader".
- ~~Pindahkan `garmin_probe.py` ke `tools/`~~ (16 Nov).
- Buat pull request ke `main`.

## Catatan, bukan rencana

- Fase "Awal" (22 Jun – 2 Agu, MS1–6) tidak punya batang target karena sheet Kalender di Excel mulai dari MS7.
- Temuan di dokumen bagian "Yang perlu dibereskan" (rumus zona, carbo loading, isi gel, Kamus Latihan) ada di file Excel,
  bukan di dashboard.
