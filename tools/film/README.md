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

## Gaya anime: `gaya/` (gambar contoh, belum bergerak)

Mesin WebGL kedua dengan langit lukis dan cel shading; memakai data dan jalan dari `linimasa/film.js`. Di dalam satu folder kerja:

```
python awan.py                                                  # awan.png, langit panorama (±85 dtk)
python orang.py lari '[["t0",0.02,3,0],["r0",0.55,14,1]]'       # dua pelari (butuh bpy lewat stick.py)
python kota.py 33 1700 kota_33 KERJA                            # gedung asli di sekitar km 33; juga 17.5
node still.js film-c.html 1600 900 2 siang lampu sesi tokoh wajah kota kotasenja
```

Gerbang jarak: `gerbang.js` (G1 `balon`, G2 `umbul`, G3 `cahaya`), adegan `gerbang gerbangsenja`, dipilih lewat `GAYA=umbul node still.js …`. Dipakai: G2 (default), di semua adegan linimasa; gerbang kotak `film.js` dimatikan lewat `window.TANPA`.

Wajah: `kepala.py` = bentuk kepala, rambut, jenggot, kacamata; `muka.js` = mata, alis, mulut, janggut tipis yang dilukis. Adegan periksa: `t34 tsamping tsenja` (Taofik), `r34 rsamping rsenja` (Reza). `"lv"`: 0 wajah lengkap, 1 tanpa mata dan mulut, 2 juga tanpa alis (bawaan). Garis plasma: 16 panjang (bawaan), `PLASMA=0` = 57 pendek seperti film C lama.
