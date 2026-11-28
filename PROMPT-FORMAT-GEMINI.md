# PROMPT — Bikin scene.html Motion Format (v4, sesuai mesin asli)

Tempel SELURUH file ini ke Gemini, isi blok `BRIEF` di bawah. Hasilnya satu folder proyek yang
langsung jalan di Motion Format.

---

## BRIEF

```
TOPIK       : <isi topik video>
DURASI      : <detik, mis. 32>
RASIO       : 9:16
GAYA        : sains-flat
PEMERAN     : <siapa tokohnya, mis. "nenek penjual jamu">
JUMLAH SCENE: <mis. 4>
```

---

## 1. Keluaran yang diminta

Empat file, tanpa penjelasan lain, tanpa markdown fence di sekeliling file:

```
<folder>/scene.html     <- kode adegan
<folder>/naskah.md      <- naskah narasi
<folder>/kata.js        <- waktu kata
<folder>/proyek.json    <- metadata
```

## 2. Struktur scene.html (WAJIB, urutan marker tepat)

```html
<!--@TITLE Judul video-->
<!--@RASIO 9:16-->
<!--@HEAD-->
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Poppins:wght@500;600;800&display=swap">
<style>
  #stage{background:#1F223A}
  /* gaya teks DOM bila perlu */
</style>
<!--@BODY-->
<div id="judul"></div>
<!--@SCRIPT-->
const SCENE = { dur: 32, frame(t){ /* gambar seluruh dunia pada detik t */ } };
```

Nama marker HARUS `@TITLE`, `@RASIO`, `@HEAD`, `@BODY`, `@SCRIPT`. Tanpa itu `mf.py rakit` gagal
menggabung dan halaman jadi kosong.

## 3. Yang disediakan mesin — JANGAN dideklarasikan ulang

Mesin (`core.html`) sudah menyediakan global berikut. Kalau kamu menulis `const W = ...` lagi,
halaman langsung error `Identifier 'W' has already been declared` dan hasilnya layar kosong.

| nama | isi |
|---|---|
| `W` `H` | ukuran panggung. 9:16 = 1080x1920 |
| `RASIO` `TEGAK` | rasio teks, `TEGAK` = true untuk 9:16 |
| `AMAN` | `{atas,bawah,kiri,kanan}` batas zona aman teks |
| `q` | `URLSearchParams` halaman |
| `$` `$$` `mk(tag,cls,parent,html)` | DOM |
| `svgEl(tag,attrs,parent)` | SVG |
| `kanvas(w,h,parent)` | canvas 2D, mengembalikan elemen |
| `lerp clamp sstep seg(t,a,b)` | hitungan gerak |
| `E.lin` `E.out` `E.in` `E.io` `E.s` `E.ox` `E.back` `E.pegas` | easing. **HANYA 8 ini.** `E.inOut` TIDAK ADA, render langsung crash `E.inOut is not a function` |
| `nz(t,benih)` | goyang halus -1..1 |
| `rng(benih)` `hash(n)` | acak berbenih, sama tiap render |
| `wIn(tl,el,at,{y,x,b,d,st})` `wOut(...)` | teks masuk/keluar per kata |
| `label({...})` | label penunjuk |
| `kartuKunci({...})` | satu angka/istilah inti |
| `mfChip(teks,t,tampil,y)` | chip teks kanvas |
| `mfAwas(pesan)` | catat peringatan |
| `grainOn(opacity)` | butiran film |
| `TF.*` | pustaka tokoh flat |
| `LOKASI.*` | pustaka set/latar |
| `window.KATA` | waktu kata dari `kata.js` |
| `window.MF_PUNCAK` | titik klimaks |

## 4. TOKOH — INI BAGIAN YANG PALING SERING SALAH

Video tanpa tokoh = gagal. Wajib ada manusia yang terlihat, bergerak, berkedip, dan bicara.

```js
// sekali di luar frame()
const TOPIK = '<topik atau nama pemeran dari BRIEF>';
const SV = TF.lapisan();                                  // <svg> di atas canvas
const TOKOH = TF.tokohTopik(TOPIK, { benih: 3 });          // peran/gender/rambut/kulit dari topik
const A = TF.buat(SV, { ...TOKOH, x: W/2, y: H*0.74, s: TF.skalaLuas(.22) });
const G = TF.gerak;
```

Di dalam `frame(t)`:

```js
A.atur({
  t,
  napas : G.napas(t),                 // dada naik-turun
  kedip : G.kedip(t, 3),              // kedip tak beraturan
  eks   : TF.EKS.netral,              // ganti per adegan: TF.EKS.senang / yakin / bingung
  mulut : TF.mulut.dariKata(t),       // lip-sync otomatis dari kata.js
  lengan: G.tunjuk(t, 8.2),           // opsional, detik mulai gerak
});
```

Aturan tokoh:
- `s = TF.skalaLuas(.22)` untuk bidikan lebar (tinggi tokoh 1/5 sampai 1/4 frame).
- `s = TF.skalaHero(.5)` hanya untuk close-up penjelasan.
- Saat diagram atau klimaks, tokoh maksimal 25 persen tinggi frame atau keluar bingkai.
- Subtitle di `y` 0.72 sampai 0.76 H, jangan menutupi wajah.
- Tokoh DILARANG berupa lingkaran kosong, helm tanpa wajah, siluet tanpa mata dan mulut.
- `TF.tokohTopik` menerima teks apa pun dan otomatis memilih peran. Kalau peran terasa salah,
  timpa: `TF.tokohTopik(TOPIK, {peran:'petani', gender:'ce', rambut:'hijab'})`.

## 5. LATAR — pakai LOKASI, jangan gambar manual

```js
const RUTE = [
  { lok: 'halaman',   a: 0,  b: 8 },
  { lok: 'ruangTamu', a: 8,  b: 16, masuk: 'pintu', d: 1 },
  { lok: 'dapur',     a: 16, b: 24, masuk: 'geser', d: .8 },
  { lok: 'sawah',     a: 24, b: 32, masuk: 'jendela', d: 1 },
];
// di dalam frame(t)
const L = LOKASI.adegan(X, t, RUTE);
const [tx, ty] = L.ke(.5);
A.o.x = tx; A.o.y = ty; A.o.s = TF.skalaLuas(.22) * L.s;
```

Set yang tersedia: `halaman`, `ruangTamu`, `kamar`, `dapur`, `sawah`, `kelas`, `kota`, `lab`,
`rumahSakit`, `pantai`, `hutan`, `orbit`, `iss`.

Transisi `masuk`: `pintu`, `geser`, `jendela`, `skala`, `potong`.

## 6. Canvas — satu kanvas, digambar ulang tiap frame

```js
const cv = kanvas(W, H, $('#stage'));
const X  = cv.getContext('2d');

const SCENE = {
  dur: 32,
  frame(t) {
    X.clearRect(0, 0, W, H);
    const L = LOKASI.adegan(X, t, RUTE);   // latar
    // tokoh digerakkan di sini (SVG, bukan canvas)
    A.atur({ t, napas: G.napas(t), kedip: G.kedip(t, 3),
             eks: TF.EKS.netral, mulut: TF.mulut.dariKata(t) });
  }
};
```

Aturan canvas:
- Canvas dibuat SEKALI di luar `frame`, disimpan di variabel. Jangan `kanvas()` di dalam `frame`.
- Tekstur berat (kertas, noise, batu) dibuat sekali ke canvas lain lalu `drawImage` tiap frame.
- Partikel dihitung analitis dari `t`, bukan `Math.random()`.

## 7. LARANGAN KERAS

Kalau salah satu dilanggar, video jadi hitam, kosong, atau tidak bisa dirender.

| dilarang | sebab |
|---|---|
| `requestAnimationFrame` | mesin yang memutar timeline. Tulis `SCENE.frame(t)` saja |
| `setInterval` / `setTimeout` untuk animasi | sama, mesin yang memutar |
| `performance.now()` | waktu harus dari `t` |
| `Date.now()` | waktu harus dari `t` |
| `Math.random()` | render jadi tidak bisa diulang. Pakai `rng(benih)` |
| `const W` `const H` `const SCENE` dobel | sudah disediakan mesin, error langsung |
| `const label` `const seg` `const E` | menimpa perkakas mesin |
| gambar raster (`.png` `.jpg` `base64`) | wajib vektor |
| font di bawah 28 px di kanvas 1080 lebar | tidak terbaca |
| `//` komentar di tengah ekspresi | menelan sisa baris, layar hitam tanpa error |

## 8. Animasi wajib — video statis ditolak

Setiap adegan wajib punya minimal:
- tokoh bergerak (napas, kedip, ganti ekspresi)
- satu `Math.sin` untuk gerak berulang halus
- satu transisi `seg(t, a, b)` yang mengubah posisi, skala, atau opacity
- satu gradasi (`createLinearGradient` atau `createRadialGradient`)

## 9. naskah.md — format tepat

```markdown
# Naskah Narasi: <judul>

- **Total Durasi:** 32 detik
- **Total Scene:** 4
- **Total Kata:** 68
- **Rasio:** 9:16

## SCENE 01 · 00:00 – 00:08 · <judul adegan>

**Narasi:** <satu kalimat narasi adegan ini>

## SCENE 02 · 00:08 – 00:16 · <judul adegan>

**Narasi:** <satu kalimat narasi adegan ini>
```

Aturan:
- Heading wajib pakai en-dash `–` (bukan `-`).
- Rentang waktu antar scene harus bersambung tanpa lubang.
- Scene pertama mulai `00:00`. Akhir scene terakhir = Total Durasi.
- `Total Kata` = jumlah kata di semua baris Narasi, harus tepat.
- `Total Scene` = jumlah heading scene, harus tepat.

## 10. kata.js — format tepat

```js
window.KATA = [
  { "word": "Pernahkah", "start": 0.35, "end": 1.15 },
  { "word": "kamu",      "start": 1.19, "end": 1.71 },
];
```

Aturan:
- Kunci `word`, `start`, `end`. Boleh juga `w`, `t0`, `t1`.
- `start` harus naik monoton. Tidak boleh mundur.
- Kata harus sama persis dengan urutan kata di narasi `naskah.md`.
- Estimasi: 2.8 kata per detik, jeda 0.04 detik antar kata.
- Kata terakhir selesai sebelum Total Durasi.

## 11. proyek.json — format tepat

```json
{
  "judul": "Judul Video",
  "durasi": "32 detik",
  "rasio": "9:16",
  "gaya": "sains-flat",
  "total_scene": 4
}
```

`rasio` hanya boleh `9:16`, `16:9`, `1:1`, `4:5`. `total_scene` harus sama dengan jumlah scene
di naskah.

## 12. Cek sendiri sebelum dikirim

1. Hitung ulang `Total Kata`. Harus sama dengan jumlah kata di semua baris Narasi.
2. Hitung ulang `Total Scene`. Harus sama dengan jumlah heading.
3. Pastikan scene terakhir berakhir tepat di Total Durasi.
4. Pastikan `SCENE.dur` sama dengan Total Durasi (toleransi 3 detik untuk intro).
5. Pastikan tidak ada `requestAnimationFrame`, `Math.random`, `Date.now`, `performance.now`.
6. Pastikan `const W`, `const H`, `const SCENE` hanya muncul sekali.
7. Pastikan ada `TF.buat` dan `A.atur` di `frame(t)`.
8. Pastikan ada `Math.sin` di `frame(t)`.
9. Pastikan semua marker `@TITLE @RASIO @HEAD @BODY @SCRIPT` ada.

## 13. Contoh scene.html utuh yang benar

```html
<!--@TITLE Kenapa pelari maraton bisa kram?-->
<!--@RASIO 9:16-->
<!--@HEAD-->
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Poppins:wght@500;600;800&display=swap">
<style>
  #stage{background:#1F223A}
  #judul{position:absolute;left:0;width:100%;text-align:center;top:9%;z-index:60;visibility:hidden;
    font:800 92px/1.06 'Poppins',sans-serif;color:#fff;text-shadow:0 5px 0 rgba(16,18,36,.35)}
</style>
<!--@BODY-->
<div id="judul">KENAPA PELARI <span style="color:#FFCE35">KRAM?</span></div>
<!--@SCRIPT-->
const TOPIK = 'Kenapa pelari maraton bisa kram?';
const SV = TF.lapisan();
const A  = TF.buat(SV, { ...TF.tokohTopik(TOPIK, { benih: 3 }), x: W/2, y: H*0.74, s: 1 });
const G  = TF.gerak;
const cv = kanvas(W, H, $('#stage'));
const X  = cv.getContext('2d');

const RUTE = [
  { lok: 'sawah', a: 0,  b: 16 },
  { lok: 'kota',  a: 16, b: 32, masuk: 'geser', d: .8 },
];

const SCENE = {
  dur: 32,
  frame(t) {
    X.clearRect(0, 0, W, H);

    // latar
    const L = LOKASI.adegan(X, t, RUTE);
    const [tx, ty] = L.ke(.5);
    A.o.x = tx;
    A.o.y = ty - 120 * L.s;
    A.o.s = TF.skalaLuas(.24) * L.s;

    // gradasi langit tipis di atas latar
    const sky = X.createLinearGradient(0, 0, 0, H * .4);
    sky.addColorStop(0, 'rgba(31,34,58,.55)');
    sky.addColorStop(1, 'rgba(31,34,58,0)');
    X.fillStyle = sky;
    X.fillRect(0, 0, W, H * .4);

    // judul: masuk detik 0.2 sampai 0.9, keluar 2.2
    const kIn  = E.out(seg(t, .2, .9));
    const kOut = E.io(seg(t, 2.2, 2.7));
    const jd = $('#judul');
    jd.style.visibility = (t > .2 && t < 2.7) ? 'visible' : 'hidden';
    jd.style.opacity = String(kIn * (1 - kOut));
    jd.style.transform = `translateY(${lerp(-40, 0, kIn)}px)`;

    // tokoh: napas, kedip, ekspresi, lip-sync, lambaian tangan
    const eks = t < 8 ? TF.EKS.yakin : t < 20 ? TF.EKS.netral : TF.EKS.senang;
    A.atur({
      t,
      napas : G.napas(t),
      kedip : G.kedip(t, 3),
      eks,
      mulut : TF.mulut.dariKata(t),
      lengan: G.tunjuk(t, 10.5),
    });

    // gerak berulang halus: pita aksen bergoyang
    const ay = H * .52 + Math.sin(t * 1.6) * 10;
    X.fillStyle = 'rgba(255,206,53,.85)';
    X.beginPath();
    X.roundRect(W * .5 - 12, ay, 24, 120, 12);
    X.fill();
  }
};
```

## 14. Kirim balik

Kirim keempat file. Lalu jalankan:

```
python3 cek-format.py <folder>
```

Harus keluar `FORMAT BENAR: <folder>`. Kalau ada `MASALAH`, perbaiki baris yang ditunjuk, jangan
kirim ulang sebelum bersih.
