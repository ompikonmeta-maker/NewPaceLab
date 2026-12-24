# Film rute Jakarta (RENCANA 28)

Skrip pembuat gambar dan film rute. Terpisah dari dashboard: dashboard tetap tanpa library tambahan.

```
python -m venv v && v/bin/pip install bpy pyarrow numpy scipy pillow shapely mapbox_earcut OpenEXR scikit-image
export FILM_KERJA=$PWD/_kerja            # data unduhan dan gambar kerja, tidak di-commit
git clone --depth 1 https://github.com/makehumancommunity/makehuman _kerja/makehuman
for k in b p s w u; do v/bin/python ambil_peta.py $k; done   # gedung, jalan, taman, air (±1 menit)
v/bin/python bangun_kota.py                                  # ±5 menit
v/bin/python s1.py 1920 1080 56 $PWD/_kerja/adegan-1.png a   # s3.py, s6.py: tanpa huruf terakhir
```

- `kit.py` alat dasar, `street.py` jalan/gedung/pohon/lampu/kabut, `stick.py` pelari stickman (dari ikon dashboard), `lari.py` klip gerak,
  `s3k.py` `s6k.py` adegan dengan stickman. `human.py` `s3.py` `s6.py` = versi realistis, tidak dipakai lagi.
- **Film:** `film.py` sembilan adegan (kamera, pelari, waktu), `plasma.py` pelari yang bergerak + plasma di belakangnya, `rakit.py` menyatukan.
  `v/bin/python film.py 3 640 360 2 $PWD/_kerja/gambar` merender adegan 3 (tambahkan `12,60` untuk gambar tertentu saja),
  `v/bin/python rakit.py $PWD/_kerja/gambar film.mp4` membuat mp4. Gambar yang sudah ada dilewati, jadi bisa dilanjutkan.
- **Dunia linimasa:** `python pacelab.py demo`, `node tools/film/ambil_dashboard.js` (Playwright), lalu `dunia.py halaman|jalan|lampu|sesi 1280 720 12 out.png`.
- bpy 5.3 butuh Python 3.13.
- Peta: © OpenStreetMap contributors, Overture Maps Foundation (ODbL); sebagian denah Google Open Buildings dan
  Microsoft. **Sumber ini wajib dicantumkan** di film atau layar Tentang.
- Tubuh pelari: MakeHuman (CC0). Wajahnya karangan.

## Opsi C: `linimasa/` (WebGL di browser + potongan video Jakarta)

Bagian linimasa digambar langsung oleh browser dari data, tanpa Blender. `film.js` = waktu, kamera, isi adegan; `render.js` = mesin gambar WebGL2; `halaman.html` = pemutar.

```
python pacelab.py demo
FILM_KERJA=K node tools/film/linimasa/ambil_data.js     # data + gambar halaman
python tools/film/linimasa/pose.py K                    # pose lari (butuh bpy, sekali saja)
python tools/film/linimasa/jakarta.py FRAMEDIR K        # potongan adegan 2, 3, 6, 9 dari film.py
python tools/film/linimasa/rakit.py K film-c.html       # satu file HTML
node tools/film/linimasa/rekam.js film-c.html 1280 720 rek 0 1440
```

## Gaya anime: `gaya/`

Mesin WebGL kedua dengan langit lukis dan cel shading; memakai data dan jalan dari `linimasa/film.js`. Di dalam satu folder kerja:

```
python awan.py                                                  # awan.png, langit panorama (±85 dtk)
python orang.py lari '[["t0",0.02,3,0],["r0",0.55,14,1]]'       # dua pelari (butuh bpy lewat stick.py)
python kota.py 33 1700 kota_33 KERJA                            # gedung asli di sekitar km 33; juga 17.5
node still.js film-c.html 1600 900 2 siang lampu sesi tokoh wajah kota kotasenja
```

Gerbang jarak: `gerbang.js` (G1 `balon`, G2 `umbul`, G3 `cahaya`), adegan `gerbang gerbangsenja`, dipilih lewat `GAYA=umbul node still.js …`. Dipakai: G2 (default), di semua adegan linimasa; gerbang kotak `film.js` dimatikan lewat `window.TANPA`.

Wajah: `kepala.py` = bentuk kepala, rambut, jenggot, kacamata; `muka.js` = mata, alis, mulut, janggut tipis yang dilukis. Adegan periksa: `t34 tsamping tsenja` (Taofik), `r34 rsamping rsenja` (Reza). `"lv"`: 0 wajah lengkap, 1 tanpa mata dan mulut, 2 juga tanpa alis (bawaan). Garis plasma: 16 panjang (bawaan), `PLASMA=0` = 57 pendek seperti film C lama.

### Film 48 detik gaya anime (animasi kasar)

Semua adegan digambar mesin WebGL yang sama, termasuk Jakarta; tidak ada render Blender. Di folder kerja yang sama (tambah `page.png` dari `ambil_data.js`):

```
python rangka.py rig                                   # dua pelari dengan 12 tulang (±10 dtk): rig.bin, rig.idx, rig.json
# celana Reza: bawaan legging + celana pendek; pilihan lain: CELANA=pendek|legging|panjang python rangka.py rig
for k in 5 17.5 33 41.7; do python kota.py $k 1700 kota_$k KERJA; done
node film48.js film-c.html 960 540 cek 4.5 14 30.2 43  # gambar pada detik tertentu
node film48.js film-c.html 1280 720 gbr r:0:1440:1     # 1.440 gambar (30 fps), bisa dibagi beberapa proses
python gabung.py gbr film.mp4
```

- `gerak.js` = waktu, kamera, tulang, halaman yang berubah jadi dunia lukis (`uPg`), jendela Jakarta di dalam gerbang 42K, empat lokasi, konfeti.
- `halaman.html` = kanvas + teks. `film.js` tetap sumber data dan jalan; perilaku khusus film ini hanya aktif kalau `window.BEBAS`.
- `draw(t)` selalu memberi gambar yang sama untuk `t` yang sama, jadi bisa diputar langsung atau direkam.

Gambar diam untuk mockup revisi (`docs/mockup/film-gaya-2.html`), di folder kerja yang sama:

```
python rangka.py ramai ramai                                  # tiga orang ringan untuk kerumunan: ramai.bin, ramai.idx, ramai.json
./sk.sh fin 1280 720 "labelA lampu1 buka1" "5:lomba2" "41.7:akhir1"  # nama adegan; "km:nama" untuk lokasi Jakarta
```

- `drama.js` = kain dan kertas, kepingan halaman, angka awan, angka plasma, lampion, kerumunan, cahaya. `sketsa.js` dan `sketsa2.js` = susunan tiap gambar.
- Plasma tidak lagi mulai di kepala; empat helainya pindah ke kedua bahu (`f.sh` di `film.js`, diaktifkan di `gerak.js`). Film lama tidak berubah.

Mockup revisi ke-2 (`docs/mockup/film-gaya-3.html`), di folder kerja yang sama:

```
./sk.sh s3 960 540 "duel_nila titik1 titik3 lampu2k" "33:pra_nila" "17.5:ras_nila"   # gambar diam
./klip.sh                                                                          # frame 24 fps untuk klip ke kl/
python loncat.py kl rs2 pr2                                                        # cari frame yang mendadak berubah; harus kosong
python klipmp4.py ../../docs/mockup/film-rute                                      # kl/ -> tembus-*.mp4
```

- `asap.js` = asap lukis, kilau, tulisan cahaya, tiang cahaya, ledakan awan (`letus`). `sketsa3.js` = duel, Prapanca, Rasuna Said, tiga ide titik latihan, bendera; `SKF[nama](detik)` untuk klip, dipanggil lewat `nama@awal:akhir:fps#bagian/jumlah`.
- `kabut.js` = asap bervolume (ray marching setengah resolusi, memakai kedalaman adegan): bentuk tulisan disimpan sebagai peta jarak (`bidang`), alirannya ditelusuri balik per titik (`lacak`). Tiga keadaan dalam satu shader: muncul (`uAp`), terus berasap (`napas`), meledak (`uHt` = titik dan waktu ditembus). `bintik` dan `embun` = kilau putih keemasan. Kemunculan memakai aliran ledakan yang sama, tebalnya `ta`. `sb` = jauh sebaran, `ek` = tebal ekor asap di belakang pelari (`ekor` di shader, kilaunya `jejakK`), `zr` = batas depan/belakang kotak asap. Tebal asap keseluruhan diatur `tp`.
- `sketsa4.js` = Rasuna Said dan Prapanca lengkap (`rs2`, `pr2`, detik −1,9 sampai 1,9, 0 = saat ditembus), duel, cincin lampu, dan estimasi dengan asap yang sama. Ledakan bola awan di `asap.js` (`letus`) tidak dipakai lagi.
- Kibaran umbul-umbul ada di shader `P.gate` (`gerbang.js`), berlaku untuk semua adegan linimasa.

### Film 48 detik, versi kedua (`film3.js`)

Semua adegan yang sudah disetujui dalam satu garis waktu. `film3.html` memuat semua skrip di atas; `film3(t)` menggambar satu frame. Di folder kerja yang sama:

```
node film48c.js film-c.html 960 540 cek 4.9 14 30.9 43   # gambar pada detik tertentu
./rekam4.sh gbr 1280 720 0 1440 1                        # 1.440 frame, empat proses; membaca ../c.html = film-c.html
python lonjak.py gbr 1                                   # frame yang berubah mendadak di luar pergantian adegan
python lb.py gbr 6 0 1440 24                             # lembar kontak lb.png
python gabung.py gbr film.mp4 22
```

- `YK` = posisi pelari di jalan linimasa (detik, meter, kecepatan), `STOP` = perlambatan di tiap gerbang, `BT` = kapan tiap bintang rasi menyala, `KM3` = kamera di tiap gerbang.
- `LESAT` = buram gerak untuk bagian cepat; pelarinya tetap tajam. `kamera3` mengambil kamera frame sebelumnya tanpa menggambar adegannya.
- `KER.jr` dan `KER.ax` = jumlah serpihan halaman dan ruang kosong di depan pelari saat jatuh.
- Lonjakan yang memang disengaja: 1,87 (hentakan), 31,00 (masuk hari lomba), 42,73 (meriam konfeti).

### Film versi ketiga (`film4.js`)

Pembuka, cincin, lokasi lomba, dan gerbang yang baru; bagian lain tetap memakai `film3.js`. Total 48,9 detik (1.467 frame); lama tiap bagian ada di `bagian.js`. Di folder kerja yang sama:

```
./lih4.sh 4 2.3 5.4 15.7 34.3 36.3                       # gambar pada detik tertentu -> t4.png
./bagian.sh ../../docs/mockup/film-rute 1 2 6             # klip per bagian; frame yang sudah ada tidak digambar lagi
ULANG=1 ./bagian.sh ../../docs/mockup/film-rute 7         # setelah mengubah adegan 7: gambar ulang bagian itu saja
W=1280 H=720 BG=gbr5 ./bagian.sh '' 1 2 3 4 5 6 7 8 9     # frame film utuh, empat proses (6a dan 6c = gerbang lain)
python gabung.py gbr5 film.mp4 22                         # sembilan bagian jadi satu film
node halaman-tegak.js                                     # pagetegak.png, halaman bentuk HP (sekali saja, perlu page.png)
W=720 H=1280 BG=gbr6 ./bagian.sh '' 1 2 3 4 5 6 7 8 9     # film tegak 9:16; bentuknya mengikuti W dan H
python lonjak4.py bg                                      # frame yang berubah mendadak; harus hanya bagian 6 detik 0,00 dan bagian 9 detik 1,93
node nama.js                                              # nama di film4.js yang bentrok dengan skrip lain; harus kosong
```

- Bagian: `BAG4` = lama tiap bagian, `AW4` = detik mulainya. Frame disimpan per bagian (`bg/N/00000.jpg`), jadi mengubah lama satu bagian tidak mengganggu yang lain. `LM4` = detik `film3.js` yang dipakai tiap bagian.
- `POSE`, `sikap`, `buka4`, `darat4` = lompat, salto, putaran, mendarat; `rig4` = tokoh 3D dalam sikap apa pun; `bar4` = bar halaman yang berdiri menjadi gedung (`NB` = kapan tiap bar mulai, `MORT` = lamanya), `cahaya4` = tepi emas dan kilaunya, `kilau4` = cahaya saat stickman menjadi tokoh.
- `cincin4` = cincin yang meledak (`TC4` = detik ditembus). `tembus4` = angka + satuan KM. `RS4` dan `PR4` = tempo Rasuna Said dan Prapanca.
- `jalanUmbul`, `tonton` = umbul-umbul dan penonton di tepi jalan. `GERBANG4` = tiga gerbang Hari lomba (B dipakai), `start4` = bagian 6: masuk ke lorong. `G.uLt` = kaca yang menyala saat siang (0 = hanya mengikuti senja).
- `film3.js`, `gaya.js`, `gerbang.js`, dan `kabut.js` ikut berubah (posisi mendarat, gerbang yang tumbuh dari tanah). Kode persis film 48 detik ada di commit `3638b15`.
- Versi tegak: `TEGAK` (`gaya.js`) menyala kalau layar lebih tinggi daripada lebar. `kt` = kamera yang sama dengan lensa lebih lebar, mundur sedikit, dan lebih ke tengah jalan. `HAL_` = bagian halaman yang mengisi layar. Letak teks, cincin, rasi, dan angka punya nilai sendiri di samping nilai landscape, jadi versi landscape tidak berubah.

### Film di dashboard: tanpa angka + angka dari data (RENCANA 28, P2)

Yang dipasang di `pacelab/web/film/`. `POLOS=1` membuat mesin yang sama melewatkan semua angka dan teks dari data dan mencatat tempatnya (`REK`) per frame;
`film.js` di dashboard menulisnya lagi di tempat yang sama. Tanpa `POLOS` gambarnya tetap persis film biasa. Di folder kerja yang sama:

```
./polos.sh bl l && ./polos.sh bp p                       # 1.409 frame mendatar (±25 menit) dan tegak (±20 menit); bisa dilanjutkan kalau terputus
python gabung.py bl film-l.mp4 26 && python gabung.py bp film-p.mp4 26
node angka_awan.js film-c.html awan-angka.json           # sepuluh angka awan untuk hitung mundur (sekali saja)
python data_angka.py bl bp awan-angka.json ../../../pacelab/web/film ../../../dist/dashboard.html   # data.js + film.json
```

- **Render ulang tiap lewat satu gerbang** (berikutnya sesudah Half, 23 Jan 2027), dari `dist/dashboard.html` terbaru: `ambil_data.js`, `halaman-tegak.js`, lalu
  perintah di atas. `film.json` mencatat untuk program dan rentang tanggal mana film dibuat; `film_info()` di `pacelab/build.py` memeriksanya.
- `NNNNN.pbm` = bentuk kedua pelari di adegan cincin, supaya cincin tergambar di belakang mereka.
- Teks keterangan dan sumber peta juga ditulis `film.js`, bukan bagian dari video.
