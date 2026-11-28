"""Validator format Motion Format. Cek 4 file proyek sebelum dirakit.

Kontrak asli dibaca dari skill motion-format v2.4.2:
  references/mesin.md  -> core sediakan W H RASIO AMAN $ $$ mk svgEl kanvas lerp seg E nz rng
                          label kartuKunci mfChip mfAwas grainOn TF LOKASI
  references/tokoh.md  -> TF.lapisan() TF.buat() TF.tokohTopik() TF.gerak TF.EKS TF.mulut

Pemakaian: python3 cek-format.py <folder-proyek>
Keluaran : daftar MASALAH + baris terakhir 'FORMAT BENAR: <folder>' (exit 0)
           atau 'N MASALAH di <folder>' (exit 1)
"""
import json
import pathlib
import re
import sys

RASIO_SAH = {"9:16", "16:9", "1:1", "4:5"}
MARKER = ["@TITLE", "@RASIO", "@HEAD", "@BODY", "@SCRIPT"]
SENJATA = [  # penanda pustaka tokoh TF resmi (bukan fungsi buatan scene)
    "TF.buat(", "TF.tokohTopik(", "TF.lapisan(", "TF.gerak.",
]

# fungsi gambar tokoh manual (proyek nyata sering gambar sendiri di canvas)
NAMA_TOKOH = re.compile(
    r"(?:astronot|orang|tokoh|manusia|chibi|narator|karakter|bocah|anak|"
    r"penjelajah|petani|nelayan|penjual|pemain|pelari|pilot|ilmuwan|guru|"
    r"siswa|dokter|pekerja|penari|penyanyi|sopir|kurir|penjahit|tukang)", re.I)


def baca(p):
    try:
        return p.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return None


def cek_marker(t, masalah):
    for mk in MARKER:
        if f"<!--{mk}" not in t:
            masalah.append(f"scene.html: marker <!--{mk}--> tidak ada")


def cek_larangan(script, masalah):
    for pola, ket in [
        (r"\brequestAnimationFrame\b", "requestAnimationFrame (mesin yang memutar timeline)"),
        (r"\bsetInterval\b", "setInterval (mesin yang memutar timeline)"),
        (r"\bsetTimeout\s*\(", "setTimeout untuk animasi (mesin yang memutar timeline)"),
        (r"\bperformance\s*\.\s*now\b", "performance.now (waktu harus dari t)"),
        (r"\bDate\s*\.\s*now\b", "Date.now (waktu harus dari t)"),
        (r"\bMath\s*\.\s*random\b", "Math.random (pakai rng(benih))"),
        (r"\bnew\s+Date\s*\(", "new Date (waktu harus dari t)"),
    ]:
        if re.search(pola, script):
            masalah.append(f"scene.html: dilarang {ket}")

    # easing: hanya yang benar-benar ada di core.html
    SAH_E = {"lin", "out", "in", "io", "s", "ox", "back", "pegas"}
    for m in re.finditer(r"\bE\s*\.\s*(\w+)", script):
        if m.group(1) not in SAH_E:
            masalah.append(f"scene.html: E.{m.group(1)} tidak ada di core.html "
                           f"(sah: {', '.join(sorted(SAH_E))})")

    dilarang = ["W", "H", "RASIO", "AMAN", "label", "seg", "E", "lerp", "clamp", "sstep",
                "nz", "rng", "kanvas", "svgEl", "mk", "grainOn", "kartuKunci", "mfChip"]
    for nama in dilarang:
        if re.search(rf"\b(?:const|let|var)\s+{nama}\b", script):
            masalah.append(f"scene.html: dilarang deklarasi ulang '{nama}' (sudah disediakan mesin)")


def cek_raster(t, script, masalah):
    m = re.search(r"base64,|\.(?:png|jpe?g|gif|webp|bmp)\b", script + t, re.I)
    if m:
        masalah.append(f"scene.html: dilarang gambar raster ({m.group(0)}) - pakai vektor")


def cek_font(script, masalah, info):
    """Font < 26 px di kanvas 1080 px praktis tak terbaca. Tapi label kecil
    (atom, satuan, penanda) memang lazim. Laporkan tanpa menggagalkan."""
    kecil = sorted({int(n) for n in
                    re.findall(r"font\s*=\s*[`\"'][^`\"']*?(\d+)px", script) if int(n) < 26})
    if kecil:
        info.append(f"scene.html: ada font kanvas < 26 px {kecil} - pastikan bukan teks narasi")


def cek_kanvas(script, masalah):
    if not re.search(r"\bkanvas\s*\(", script):
        masalah.append("scene.html: wajib 'kanvas(W, H, ...)' untuk membuat canvas")
    if not re.search(r"getContext\s*\(\s*['\"]2d['\"]", script) and "THREE" not in script:
        masalah.append("scene.html: wajib getContext('2d') atau renderer three.js")


def cek_frame(script, masalah):
    m = re.search(r"frame\s*\(\s*\w*\s*\)\s*\{", script)
    if not m:
        masalah.append("scene.html: SCENE wajib punya method 'frame(t)'")
        return None
    # ambil badan frame dengan hitung kurung kurawal
    i = script.index("{", m.start())
    depth, j = 0, i
    while j < len(script):
        if script[j] == "{":
            depth += 1
        elif script[j] == "}":
            depth -= 1
            if depth == 0:
                break
        j += 1
    return script[i:j + 1]


def cek_tokoh(script, badan, masalah):
    ada_tf = any(s in script for s in SENJATA)
    # gaya manual: ada function gambar tokoh + dipanggil di frame
    fungsi_tokoh = [m.group(1) for m in
                    re.finditer(r"function\s+(\w+)\s*\(", script)
                    if NAMA_TOKOH.search(m.group(1))]
    dipanggil = [f for f in fungsi_tokoh
                 if badan and re.search(rf"(?<!function )\b{re.escape(f)}\s*\(", badan)]

    if not ada_tf and not dipanggil:
        masalah.append("scene.html: tidak ada tokoh. Pakai TF.buat(...) atau "
                       "function gambar tokoh yang dipanggil di frame(t)")
        return

    if ada_tf:
        if badan:
            panggil = re.search(r"\w+\s*\.\s*atur\s*\(", badan)
            mati = panggil and re.search(r"(?:if\s*\(\s*(?:0|false)\s*\)|/\*)\s*[\w.]*$",
                                         badan[:panggil.start()])
            if not panggil or mati:
                masalah.append("scene.html: frame(t) tidak memanggil .atur({...}) - tokoh tidak digerakkan")
        if badan and "mulut" not in badan:
            masalah.append("scene.html: frame(t) tidak menyetel 'mulut' - tokoh tidak bicara")
        if badan and not re.search(r"kedip|napas", badan):
            masalah.append("scene.html: frame(t) tidak menyetel 'kedip'/'napas' - tokoh kaku")

    if dipanggil and badan:
        # gaya manual: tokoh wajib bergerak (t diteruskan) dan beranimasi
        bergerak = any(re.search(rf"\b{re.escape(f)}\s*\([^)]*\bt\b", badan) for f in dipanggil)
        if not bergerak:
            masalah.append("scene.html: fungsi tokoh dipanggil tanpa meneruskan 't' - tokoh kaku")
        if not re.search(r"kedip|napas|mulut|ekspresi|goyang|sin\s*\(", badan):
            masalah.append("scene.html: frame(t) tidak menganimasikan tokoh "
                           "(kedip/napas/mulut/sin)")


def cek_gerak(badan, masalah):
    if badan and not re.search(r"Math\s*\.\s*sin", badan):
        masalah.append("scene.html: frame(t) wajib pakai Math.sin untuk gerak berulang")
    if badan and not re.search(r"\bseg\s*\(", badan):
        masalah.append("scene.html: frame(t) wajib pakai seg(t,a,b) untuk transisi")
    if badan and not re.search(r"create(?:Linear|Radial)Gradient", badan):
        masalah.append("scene.html: frame(t) wajib pakai gradasi (createLinearGradient/createRadialGradient)")


def cek_dur(script, durasi, masalah):
    m = re.search(r"\bdur\s*:\s*(\d+(?:\.\d+)?)", script)
    if not m:
        masalah.append("scene.html: SCENE wajib punya 'dur: <angka>'")
        return
    if durasi is not None and abs(float(m.group(1)) - durasi) > 3.01:
        masalah.append(f"scene.html: SCENE.dur {m.group(1)} selisih > 3 detik dari naskah {durasi:g}")


def cek_naskah(t, masalah):
    """Kembalikan (durasi, jumlah_scene, jumlah_kata, list adegan)."""
    if not t:
        masalah.append("naskah.md: file tidak ada")
        return None, 0, 0, []

    durasi = None
    m = re.search(r"Total\s+Durasi\s*:\s*\**\s*(\d+(?:[.,]\d+)?)", t, re.I)
    if m:
        durasi = float(m.group(1).replace(",", "."))
    else:
        masalah.append("naskah.md: 'Total Durasi: <angka> detik' tidak ada")

    # dua gaya heading yang sah
    pola_a = re.compile(
        r"^#{2,3}\s+(?:Segmen|Scene)\s+(\d{1,3})\s*\(?\s*`?(\d+(?:\.\d+)?)\s*s?`?\s*[–\-]\s*"
        r"`?(\d+(?:\.\d+)?)\s*s?`?\s*\)?[ \t]*([^\n]*)$", re.M | re.I)
    pola_b = re.compile(
        r"^#{2,3}\s+(?:SEGMENT|SCENE|Segmen|Scene)\s*(\d{1,3})\s*·\s*"
        r"(\d{1,2}):(\d{2})\s*[–\-]\s*(\d{1,2}):(\d{2})\s*·?[ \t]*([^\n]*)$", re.M)

    adegan = []
    pola_c = re.compile(
        r"^#{2,3}\s+(?:SEGMENT|SCENE|Segmen|Scene)\s*\d{1,3}\s*·[^\n]*?"
        r"\d{1,2}:\d{2}\s*-\s*\d{1,2}:\d{2}", re.M)
    if pola_c.search(t):
        masalah.append("naskah.md: heading pakai dash pendek '-', wajib en-dash '\u2013'")

    for m in pola_b.finditer(t):
        adegan.append({
            "no": int(m.group(1)), "pos": m.start(), "end": m.end(), "raw": m.group(0),
            "mulai": int(m.group(2)) * 60 + int(m.group(3)),
            "akhir": int(m.group(4)) * 60 + int(m.group(5)),
        })
    if not adegan:
        for m in pola_a.finditer(t):
            adegan.append({
                "no": int(m.group(1)), "pos": m.start(), "end": m.end(), "raw": m.group(0),
                "mulai": float(m.group(2)), "akhir": float(m.group(3)),
            })
    adegan.sort(key=lambda x: x["pos"])

    if not adegan:
        masalah.append("naskah.md: tidak ada heading adegan. Pakai "
                       "'## SCENE NN · MM:SS – MM:SS · JUDUL' atau '### Segmen NN (a s – b s)'")
        return durasi, 0, 0, []

    for i, a in enumerate(adegan):
        if a["akhir"] <= a["mulai"]:
            masalah.append(f"naskah.md: scene {a['no']} akhir {a['akhir']} <= mulai {a['mulai']}")
        if i:
            if a["mulai"] < adegan[i - 1]["akhir"] - 0.01:
                masalah.append(f"naskah.md: scene {a['no']} mulai {a['mulai']} "
                               f"tumpang tindih scene {adegan[i-1]['no']}")
            elif a["mulai"] > adegan[i - 1]["akhir"] + 1.5:
                masalah.append(f"naskah.md: lubang {a['mulai'] - adegan[i-1]['akhir']:.1f} detik "
                               f"sebelum scene {a['no']}")

    if adegan[0]["mulai"] > 3.0:
        masalah.append(f"naskah.md: scene 1 mulai {adegan[0]['mulai']}, intro maksimal 3 detik")
    if durasi is not None and adegan[-1]["akhir"] > durasi + 0.01:
        masalah.append(f"naskah.md: scene terakhir berakhir {adegan[-1]['akhir']} "
                       f"melewati Total Durasi {durasi:g}")
    elif durasi is not None and abs(adegan[-1]["akhir"] - durasi) > 1.5:
        masalah.append(f"naskah.md: scene terakhir berakhir {adegan[-1]['akhir']} "
                       f"tidak sampai Total Durasi {durasi:g}")

    total_kata = 0
    for i, a in enumerate(adegan):
        akhir = adegan[i + 1]["pos"] if i + 1 < len(adegan) else len(t)
        blok = t[a["end"]:akhir]
        mn = re.search(r"\*\*Narasi:\*\*\s*(.+)", blok)
        if mn:
            kal = mn.group(1).strip().strip('"').strip("'")
        else:
            # paragraf polos: ambil HANYA paragraf pertama (blok bisa memuat
            # lampiran/daftar di bawahnya yang bukan narasi)
            baris = [b.strip() for b in blok.splitlines()
                     if b.strip() and not b.strip().startswith(("-", "*", "#", "|", ">", "`"))]
            kal = baris[0] if baris else ""
        if not kal:
            masalah.append(f"naskah.md: scene {a['no']} tidak punya narasi")
            continue
        n = len([k for k in re.split(r"\s+", kal) if k])
        if n < 4:
            masalah.append(f"naskah.md: narasi scene {a['no']} cuma {n} kata, minimal 4")
        total_kata += n

    return durasi, len(adegan), total_kata, adegan

def cek_kata(t, durasi, masalah):
    if not t:
        masalah.append("kata.js: file tidak ada")
        return 0
    m = re.search(r"window\.KATA\s*=\s*(\[.*?\])\s*;", t, re.S)
    if not m:
        masalah.append("kata.js: 'window.KATA = [ ... ];' tidak ditemukan")
        return 0
    try:
        arr = json.loads(m.group(1))
    except json.JSONDecodeError as e:
        masalah.append(f"kata.js: JSON tidak valid ({e.msg} baris {e.lineno})")
        return 0
    if not arr:
        masalah.append("kata.js: array kosong")
        return 0

    kunci_w = "w" if "w" in arr[0] else "word"
    kunci_a = "t0" if "t0" in arr[0] else "start"
    kunci_b = "t1" if "t1" in arr[0] else "end"

    for i, it in enumerate(arr):
        for k in (kunci_w, kunci_a, kunci_b):
            if k not in it:
                masalah.append(f"kata.js: item {i} tidak punya '{k}'")
                return len(arr)

    sebelumnya = -1.0
    for i, it in enumerate(arr):
        a, b = float(it[kunci_a]), float(it[kunci_b])
        if b <= a:
            masalah.append(f"kata.js: item {i} '{it[kunci_w]}' end {b} <= start {a}")
        if a < sebelumnya - 0.001:
            masalah.append(f"kata.js: item {i} mulai {a} mundur dari {sebelumnya}")
        sebelumnya = a

    akhir = float(arr[-1][kunci_b])
    if durasi is not None and akhir > durasi + 0.5:
        masalah.append(f"kata.js: kata terakhir selesai {akhir} lewat Total Durasi {durasi:g}")
    return len(arr)


def cek_proyek_json(t, masalah):
    if not t:
        masalah.append("proyek.json: file tidak ada")
        return None, None
    try:
        d = json.loads(t)
    except json.JSONDecodeError as e:
        masalah.append(f"proyek.json: JSON tidak valid ({e.msg} baris {e.lineno})")
        return None, None

    for k in ("judul", "durasi", "rasio", "gaya"):
        if k not in d:
            masalah.append(f"proyek.json: '{k}' wajib ada")
    if "rasio" in d and str(d["rasio"]) not in RASIO_SAH:
        masalah.append(f"proyek.json: rasio tidak dikenal '{d['rasio']}' (boleh {sorted(RASIO_SAH)})")

    dur = None
    if "durasi" in d:
        try:
            dur = float(str(d["durasi"]).replace(",", ".").split()[0])
        except (ValueError, IndexError):
            masalah.append(f"proyek.json: durasi harus mulai angka, dapat {d['durasi']!r}")
    return dur, d


def main(folder):
    root = pathlib.Path(folder)
    if not root.is_dir():
        print(f"FOLDER TIDAK ADA: {folder}")
        return 1

    masalah = []          # menggagalkan validasi
    info = []             # catatan, tidak menggagalkan
    wajib = ["scene.html", "naskah.md", "kata.js"]
    for f in wajib:
        if not (root / f).is_file():
            masalah.append(f"FILE HILANG: {f}")
    if masalah:
        print(f"{len(masalah)} MASALAH di {root.name}:")
        for m in masalah:
            print(f" - {m}")
        return 1

    # proyek.json OPSIONAL: dibuat saat upload, bukan bagian zip hasil Gemini
    pj_ada = (root / "proyek.json").is_file()

    scene = baca(root / "scene.html") or ""
    naskah = baca(root / "naskah.md") or ""
    kata = baca(root / "kata.js") or ""
    pj = baca(root / "proyek.json") if pj_ada else None

    if pj_ada:
        dur_pj, d_pj = cek_proyek_json(pj, masalah)
    else:
        dur_pj, d_pj = None, None
    dur_naskah, jml_scene, jml_kata, _ = cek_naskah(naskah, masalah)

    if dur_pj is not None and dur_naskah is not None and abs(dur_pj - dur_naskah) > 3.01:
        masalah.append(f"proyek.json: durasi {dur_pj:g} selisih > 3 detik dari naskah {dur_naskah:g}")

    if d_pj and "total_scene" in d_pj and jml_scene and d_pj["total_scene"] != jml_scene:
        masalah.append(f"proyek.json: total_scene {d_pj['total_scene']} != {jml_scene} heading di naskah")
    if jml_kata and dur_naskah is not None:
        klaim = re.search(r"Total\s+Kata\s*:\s*\**\s*(\d+)", naskah, re.I)
        if klaim and abs(int(klaim.group(1)) - jml_kata) > max(3, jml_kata * 0.05):
            info.append(f"naskah.md: Total Kata {klaim.group(1)} != hitungan narasi {jml_kata} "
                        f"(metadata saja, tidak menggagalkan)")

    cek_marker(scene, masalah)

    m_script = re.search(r"<!--@SCRIPT-->(.*)$", scene, re.S)
    script = m_script.group(1) if m_script else scene

    cek_larangan(script, masalah)
    cek_raster(scene, script, masalah)
    cek_font(script, masalah, info)
    cek_kanvas(script, masalah)
    badan = cek_frame(script, masalah)
    cek_tokoh(script, badan, masalah)
    cek_gerak(badan, masalah)
    cek_dur(script, dur_naskah if dur_naskah is not None else dur_pj, masalah)

    cek_kata(kata, dur_naskah if dur_naskah is not None else dur_pj, masalah)

    if not masalah:
        print(f"FORMAT BENAR: {root.name}")
        for i in info:
            print(f" ~ {i}")
        return 0

    print(f"{len(masalah)} MASALAH di {root.name}:")
    for m in masalah:
        print(f" - {m}")
    for i in info:
        print(f" ~ {i}")
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "."))
