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
- bpy 5.3 butuh Python 3.13.
- Peta: © OpenStreetMap contributors, Overture Maps Foundation (ODbL); sebagian denah Google Open Buildings dan
  Microsoft. **Sumber ini wajib dicantumkan** di film atau layar Tentang.
- Tubuh pelari: MakeHuman (CC0). Wajahnya karangan.
