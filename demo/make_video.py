#!/usr/bin/env python3
"""Demo video ulat bulu v2 — penjelasan detail sistem dengan diagram
teranimasi (contoh lingkaran 4 anggota dari demo nyata lingkaran #2),
narasi lisan santai + subtitle terbakar per kalimat.

Output: ../ulat-bulu-demo.mp4 (1280x720, 24fps, ~3 menit).
Suara: edge-tts id-ID-ArdiNeural bila EDGE_TTS=1 dan paket tersedia;
selain itu Piper id-ID dilunakkan (length-scale 1.06, noise 0.55,
jeda antar-kalimat 0,35 dtk). Di VM pembuat, proxy egress memotong
upgrade websocket edge-tts, jadi jalur terpakai adalah Piper.
Fakta: SPEC.md + DEMO-LOG.md + ulatbulu/*.gno. Contoh telat/utang
adalah ilustrasi aturan (demo nyata: semua tepat waktu) dan
dinyatakan begitu di narasi.
"""
import math
import os
import subprocess
import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "ulat-bulu-demo.mp4"
WORK = Path("/tmp/ulatbulu-video-v2")
WORK.mkdir(exist_ok=True)
PIPER = os.environ.get("PIPER_BIN", str(HERE.parents[1] / "tools/piper/piper/piper"))
MODEL = os.environ.get("PIPER_MODEL", str(HERE.parents[1] / "tools/piper/id_ID-news_tts-medium.onnx"))
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONTB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONTM = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
W, H, FPS = 1280, 720, 24
ACCENT = (140, 230, 60)
GOLD = (255, 209, 102)
TEXT = (242, 250, 242)
MUTED = (175, 205, 185)
RED = (255, 120, 110)
MEMBERS = [("melati", (244, 143, 177)), ("kancil", (255, 183, 77)),
           ("deployer", (100, 181, 246)), ("randu", (186, 156, 255))]

# (judul, jenis diagram, [(diucapkan, subtitle)])
SCENES = [
    ("ulat bulu: arisan on-chain", "circle",
     [("Halo! Kenalin, ini ulat bulu.", "Halo! Kenalin, ini ulat bulu."),
      ("Arisan, tapi dijalankan realm di Gno land, bukan bandar.",
       "Arisan, tapi dijalankan realm di Gno.land, bukan bandar."),
      ("Contohnya lingkaran ini: melati, kancil, deployer, dan randu. Masing-masing setor satu GNOT tiap ronde, satu orang menerima pot empat GNOT, bergiliran sampai semua kebagian.",
       "Contoh: melati, kancil, deployer, randu — setor 1 GNOT/ronde, pot 4 GNOT bergiliran.")]),
    ("Masalah arisan biasa", "problem",
     [("Di arisan biasa, bandar memegang semua uang.", "Di arisan biasa, bandar memegang semua uang."),
      ("Urutan penerima bisa diatur diam-diam, yang telat tidak tercatat, riwayatnya cuma di buku atau grup chat.",
       "Urutan bisa diatur diam-diam, telat tak tercatat, riwayat cuma di buku/grup chat."),
      ("Ulat bulu memindahkan semua aturan itu ke kode, yang bisa diperiksa siapa pun.",
       "Ulat bulu memindahkan aturan itu ke kode yang bisa diperiksa siapa pun.")]),
    ("Alur sistemnya", "flow",
     [("Alurnya lima langkah.", "Alurnya lima langkah."),
      ("Penyelenggara membuat lingkaran, anggota gabung dengan jaminan, lalu lingkaran dimulai dan urutan terkunci.",
       "CreateCircle → Join (jaminan) → Start (urutan terkunci)."),
      ("Tiap ronde anggota setor lewat Pay, pot dibayar otomatis, dan di akhir jaminan diklaim kembali.",
       "Pay tiap ronde → payout otomatis → ClaimCollateral di akhir.")]),
    ("1 · CreateCircle: buat lingkaran", "create",
     [("Langkah pertama, Create Circle. Penyelenggara menentukan nama, setoran tetap, kapasitas tiga sampai dua puluh anggota, dan durasi ronde dalam blok.",
       "CreateCircle: nama, setoran tetap, kapasitas 3–20, durasi ronde (blok)."),
      ("Yang paling penting, dia mengunci hash dari salt rahasia, sebelum tahu siapa yang akan gabung.",
       "Penyelenggara mengunci sha256(salt) sebelum tahu siapa yang gabung."),
      ("Status lingkaran sekarang Open, pendaftaran dibuka.", "Status: Open — pendaftaran dibuka.")]),
    ("2 · Join: gabung + jaminan", "join",
     [("Anggota gabung lewat Join, sambil mengunci jaminan tepat satu kali setoran. Di contoh kita, satu GNOT.",
       "Join: kunci jaminan tepat 1x setoran (contoh: 1 GNOT)."),
      ("Satu alamat, satu kursi. Jumlah jaminan salah? Transaksi ditolak, bukan diterima diam-diam.",
       "Satu alamat satu kursi. Jaminan salah jumlah = ditolak."),
      ("Jaminan ini yang nanti menutup kalau ada anggota telat setor.",
       "Jaminan ini menutup setoran anggota yang telat.")]),
    ("3 · Start: urutan dikunci hash", "start",
     [("Kursi penuh, penyelenggara memanggil Start dan membuka salt-nya.",
       "Start: penyelenggara membuka salt."),
      ("Realm memeriksa, hash salt harus sama persis dengan yang dikunci di awal. Salah, ditolak.",
       "Realm memeriksa sha256(salt) == komitmen awal. Salah = ditolak."),
      ("Lalu anggota diurutkan dari hash salt dan alamat. Hasil contoh kita: melati, kancil, deployer, randu. Urutan ini tidak bisa diacak ulang, dan siapa pun bisa menghitung ulang.",
       "Urutan = sort hash(salt‖alamat): melati → kancil → deployer → randu.")]),
    ("4 · Pay: setor, pot terisi", "pay",
     [("Masuk ronde satu, giliran melati menerima. Semua anggota, termasuk melati sendiri, setor satu GNOT lewat Pay.",
       "Ronde 1, giliran melati. Semua setor 1 GNOT lewat Pay."),
      ("Lihat potnya terisi: satu, dua, tiga, empat GNOT.", "Pot terisi: 1… 2… 3… 4 GNOT."),
      ("Setoran terakhir yang melengkapi pot langsung memicu payout empat GNOT ke melati, di transaksi yang sama. Tidak ada keeper, tidak ada bandar.",
       "Setoran pelengkap memicu payout 4 GNOT ke melati, transaksi yang sama.")]),
    ("Ronde demi ronde", "rounds",
     [("Begitu terus bergiliran. Ronde dua pot untuk kancil, ronde tiga deployer, ronde empat randu.",
       "Ronde 2: kancil · Ronde 3: deployer · Ronde 4: randu."),
      ("Setiap ronde statusnya berubah dari Collecting menjadi PaidOut, dan tercatat di ledger publik realm.",
       "Tiap ronde: Collecting → PaidOut, tercatat di ledger publik."),
      ("Sesudah ronde terakhir, lingkaran Completed, dan tiap anggota menarik jaminannya lewat Claim Collateral.",
       "Selesai: Completed. Jaminan ditarik lewat ClaimCollateral.")]),
    ("Kalau ada yang telat?", "late",
     [("Sekarang contoh aturan telat. Ini ilustrasi ya, di demo nyata semua tepat waktu.",
       "Contoh aturan telat (ilustrasi — demo nyata semua tepat waktu)."),
      ("Misalkan kancil tidak setor sampai tenggat blok lewat. Siapa pun boleh memanggil Close Round.",
       "Tenggat lewat → siapa pun boleh CloseRound."),
      ("Setoran kancil yang hilang ditutup dari jaminannya, penerima tetap dapat pot penuh, dan kancil kena strike publik. Sesudah itu dia wajib mengisi ulang jaminan lewat Top Up Collateral.",
       "Jaminan menutup setoran, pot tetap penuh, strike publik, wajib TopUpCollateral.")]),
    ("Utang & dua strike", "debt",
     [("Kalau jaminan sudah habis dan masih kurang, kekurangannya dicatat sebagai utang ke penerima ronde itu.",
       "Jaminan habis → kekurangan jadi utang tercatat ke penerima."),
      ("Utang itu dipotong otomatis dari payout si pengutang nanti.",
       "Utang dipotong otomatis dari payout pengutang kelak."),
      ("Dua strike sebelum sempat menerima pot, anggota dikeluarkan, sisa jaminannya dikembalikan sesudah utang lunas. Yang sudah menerima pot tidak bisa dikeluarkan, kewajibannya tetap jalan.",
       "2 strike sebelum menerima pot = dikeluarkan. Sudah menerima = tidak bisa dikeluarkan.")]),
    ("State machine-nya", "states",
     [("Seluruh sistem ini state machine yang ketat.", "Seluruh sistem: state machine yang ketat."),
      ("Lingkaran bergerak Open, lalu Active, lalu Completed. Batal hanya bisa dari Open, lewat Cancel, dan semua jaminan kembali.",
       "Lingkaran: Open → Active → Completed. Cancel hanya dari Open, jaminan kembali."),
      ("Ronde bergerak Collecting, lalu PaidOut, atau ClosedShort kalau ditutup sesudah tenggat. Transisi lain ditolak.",
       "Ronde: Collecting → PaidOut / ClosedShort. Transisi lain ditolak.")]),
    ("Custody: realm tidak menahan", "custody",
     [("Soal uang, invariansinya sederhana. Saldo realm selalu sama dengan jaminan yang tertahan, ditambah setoran ronde berjalan.",
       "Invarian: saldo realm = jaminan tertahan + setoran ronde berjalan."),
      ("Uang hanya keluar lewat tiga jalan: payout ke penerima, pengembalian jaminan, dan pelunasan utang. Tidak ada withdraw untuk penyelenggara atau admin.",
       "Keluar hanya: payout, refund jaminan, offset utang. Tanpa withdraw admin."),
      ("Di demo nyata, total masuk dua puluh juta ugnot, total keluar dua puluh juta, tertahan nol.",
       "Demo nyata: masuk 20.000.000, keluar 20.000.000, tertahan 0 ugnot.")]),
    ("Demo nyata di Onyx", "demo",
     [("Dan ini bukan cuma teori. Lingkaran nomor dua sudah berjalan penuh di testnet Onyx.",
       "Bukan teori: lingkaran #2 berjalan penuh di testnet Onyx."),
      ("Empat anggota, empat ronde PaidOut, status Completed, semua jaminan kembali. Ledger lengkapnya terbaca di halaman Render realm.",
       "4 anggota, 4 ronde PaidOut, Completed, jaminan kembali. Ledger di Render."),
      ("Tes unitnya tujuh dari tujuh hijau, termasuk tes invarian custody sesudah tiap transisi.",
       "Tes unit 7/7 hijau, termasuk invarian custody tiap transisi.")]),
    ("Coba sendiri", "try",
     [("Ulat bulu live di testnet Onyx, dan bisa dicoba siapa pun.",
       "Live di testnet Onyx — bisa dicoba siapa pun."),
      ("Realm-nya di onyx titik testnets titik gno land, kode dan log demonya di GitHub yusufzmmz garis miring ulat-bulu, lisensi MIT.",
       "onyx.testnets.gno.land · github.com/yusufzmmz/ulat-bulu · MIT"),
      ("Arisan tanpa bandar, urutan adil terkunci hash, jaminan menutup yang telat. Terima kasih sudah menonton!",
       "Tanpa bandar, urutan terkunci hash, jaminan menutup telat. Terima kasih!")]),
]


def F(path, size):
    return ImageFont.truetype(path, size)


def ease(x):
    x = max(0.0, min(1.0, x))
    return 1 - (1 - x) ** 3


def base_bg():
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    for y in range(H):
        t = y / H
        d.line([(0, y), (W, y)], fill=(int(10 + 12 * t), int(34 + 28 * t), int(24 + 16 * t)))
    return img


BASE = base_bg()


def center_text(d, cx, y, s, fnt, fill):
    for i, ln in enumerate(s.split("\n")):
        d.text((cx - d.textlength(ln, font=fnt) / 2, y + i * (fnt.size + 6)), ln, font=fnt, fill=fill)


def avatar(d, cx, cy, name, color, r=44, ring=None, dim=False):
    if ring:
        d.ellipse([cx - r - 7, cy - r - 7, cx + r + 7, cy + r + 7], outline=ring, width=5)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=tuple(c // 2 for c in color) if dim else color)
    center_text(d, cx, cy - 20, name[0].upper(), F(FONTB, 40), (25, 40, 25))
    center_text(d, cx, cy + r + 8, name, F(FONTB, 25), MUTED if dim else TEXT)


def coin(d, cx, cy, r=17, label="1"):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=GOLD, outline=(190, 150, 40), width=3)
    center_text(d, cx, cy - 12, label, F(FONTB, 20), (90, 65, 10))


def arrow(d, x1, y1, x2, y2, t, color=ACCENT, width=5):
    d.line([(x1, y1), (x2, y2)], fill=color, width=width)
    ang = math.atan2(y2 - y1, x2 - x1)
    for s in (2.6, -2.6):
        d.line([(x2, y2), (x2 + 20 * math.cos(ang + s), y2 + 20 * math.sin(ang + s))],
               fill=color, width=width)
    # titik aliran bergerak
    for k in range(3):
        u = (t * 0.55 + k / 3) % 1.0
        px, py = x1 + (x2 - x1) * u, y1 + (y2 - y1) * u
        d.ellipse([px - 6, py - 6, px + 6, py + 6], fill=GOLD)


def pot(d, cx, cy, fill_frac, label="POT"):
    d.rounded_rectangle([cx - 95, cy - 62, cx + 95, cy + 62], 22,
                        fill=(255, 255, 255, 26), outline=ACCENT, width=4)
    fh = int(112 * max(0.0, min(1.0, fill_frac)))
    if fh > 0:
        d.rounded_rectangle([cx - 86, cy + 56 - fh, cx + 86, cy + 56], 14, fill=(255, 209, 102, 200))
    center_text(d, cx, cy - 20, label, F(FONTB, 34), (30, 50, 20) if fill_frac > 0.55 else TEXT)


def chip(d, x, y, w, text, lit, sub=None):
    d.rounded_rectangle([x, y, x + w, y + (84 if sub else 64)], 16,
                        fill=(255, 209, 102, 240) if lit else (255, 255, 255, 26),
                        outline=ACCENT if lit else MUTED, width=3)
    fs = 29
    while fs > 18 and d.textlength(text, font=F(FONTB, fs)) > w - 16:
        fs -= 2
    center_text(d, x + w / 2, y + 12, text, F(FONTB, fs), (30, 50, 20) if lit else TEXT)
    if sub:
        center_text(d, x + w / 2, y + 48, sub, F(FONT, 21), (70, 60, 20) if lit else MUTED)


def caterpillar(d, x, y, t, scale=0.9):
    for i in range(5, -1, -1):
        bob = math.sin(t * 6 - i * 0.9) * 5
        cx, cy = x - i * 32 * scale, y + bob
        r = (25 - i * 1.6) * scale
        d.ellipse([cx - r, cy - r, cx + r, cy + r],
                  fill=(126, 211, 33) if i % 2 == 0 else (95, 180, 45))
        for a in (-0.9, -0.45, 0.0):
            d.line([(cx, cy - r + 4), (cx + math.sin(a) * 11 * scale, cy - r - 9 * scale)],
                   fill=(180, 240, 130), width=2)
    hx, hy = x, y + math.sin(t * 6) * 5
    for s in (-1, 1):
        ex = hx + s * 15 * scale + math.sin(t * 4 + s) * 3
        d.line([(hx + s * 8 * scale, hy - 19 * scale), (ex, hy - 42 * scale)], fill=ACCENT, width=3)
        d.ellipse([ex - 6, hy - 48 * scale, ex + 6, hy - 36 * scale], fill=GOLD)
        d.ellipse([hx + s * 11 * scale - 5, hy - 10 * scale, hx + s * 11 * scale + 5, hy + 2 * scale],
                  fill=(20, 40, 20))
    d.arc([hx - 12 * scale, hy - 2 * scale, hx + 12 * scale, hy + 16 * scale], 15, 165,
          fill=(20, 40, 20), width=3)


def diagram(d, kind, t, dur):
    p = t / dur
    if kind == "circle":
        cx, cy = 640, 322
        pot(d, cx, cy, 0.25 + 0.75 * ease(p), "4 GNOT")
        for i, (name, col) in enumerate(MEMBERS):
            ang = -math.pi / 2 + i * math.pi / 2 + math.sin(t * 0.7) * 0.05
            ax, ay = cx + 330 * math.cos(ang), cy + 148 * math.sin(ang)
            lit = int(p * 4.99) == i
            avatar(d, ax, ay, name, col, ring=GOLD if lit else None)
            arrow(d, ax + (cx - ax) * 0.28, ay + (cy - ay) * 0.28,
                  cx + (ax - cx) * 0.30, cy + (ay - cy) * 0.30, t + i * 0.3)
    elif kind == "problem":
        # bandar di tengah memegang uang, tanda tanya
        avatar(d, 640, 330, "bandar", (200, 200, 200), r=58, ring=RED)
        for i in range(5):
            coin(d, 560 + i * 42, 455 + math.sin(t * 3 + i) * 6, 19)
        for i, (name, col) in enumerate(MEMBERS):
            ax = 190 + i * 300
            avatar(d, ax, 215, name, col, r=36, dim=True)
            d.line([(ax, 265), (640, 300)], fill=(255, 120, 110, 130), width=3)
        center_text(d, 640, 488, "urutan? telat? riwayat? — semua di tangan bandar",
                    F(FONTB, 30), RED)
    elif kind == "flow":
        steps = [("CreateCircle", "buat + kunci hash"), ("Join", "jaminan 1x"),
                 ("Start", "urutan terkunci"), ("Pay", "payout otomatis"),
                 ("ClaimCollateral", "jaminan kembali")]
        for i, (a, b) in enumerate(steps):
            x = 55 + i * 242
            lit = p * 5 >= i + 0.4
            chip(d, x, 300, 218, a, lit, b)
            center_text(d, x + 109, 250, str(i + 1), F(FONTB, 36), GOLD if lit else MUTED)
            if i < 4:
                arrow(d, x + 222, 342, x + 240, 342, t)
    elif kind == "create":
        rows = [("name", '"Demo Arisan Ulat Bulu"'), ("contribution", "1.000.000 ugnot (1 GNOT)"),
                ("capacity", "4  (aturan: 3–20)"), ("roundBlocks", "100.000 blok"),
                ("saltHash", "sha256(salt)  terkunci")]
        for i, (k, v) in enumerate(rows):
            e = ease((t - 0.4 - i * 0.55) / 0.4)
            if e <= 0:
                continue
            y = 185 + i * 66
            d.rounded_rectangle([240, y, 1040, y + 54], 12, fill=(255, 255, 255, int(30 * e)))
            d.text((275, y + 11), k, font=F(FONTM, 27), fill=GOLD)
            d.text((540, y + 11), v, font=F(FONT, 27), fill=TEXT)
    elif kind == "join":
        for i, (name, col) in enumerate(MEMBERS):
            ax = 215 + i * 285
            joined = p * 4.6 >= i + 0.6
            avatar(d, ax, 265, name, col, r=46, dim=not joined)
            if joined:
                # gembok jaminan
                d.rounded_rectangle([ax - 62, 385, ax + 62, 465], 14,
                                    fill=(255, 209, 102, 235), outline=ACCENT, width=3)
                center_text(d, ax, 398, "jaminan", F(FONTB, 24), (60, 45, 10))
                center_text(d, ax, 428, "1 GNOT", F(FONTB, 24), (60, 45, 10))
                arrow(d, ax, 335, ax, 380, t)
        nj = sum(1 for i in range(4) if p * 4.6 >= i + 0.6)
        center_text(d, 640, 488, f"{nj} kursi terisi · jaminan tertahan {nj} GNOT",
                    F(FONTB, 29), TEXT)
    elif kind == "start":
        # salt dibuka -> hash -> urutan
        chip(d, 90, 300, 250, "salt dibuka", p > 0.12, "rahasia penyelenggara")
        arrow(d, 350, 342, 420, 342, t)
        chip(d, 430, 300, 300, "sha256(salt‖alamat)", p > 0.35, "dihitung per anggota")
        arrow(d, 740, 342, 800, 342, t)
        center_text(d, 1010, 238, "urutan terkunci", F(FONTB, 27), GOLD)
        for i, (name, col) in enumerate(MEMBERS):
            y = 272 + i * 58
            lit = p > 0.5 + i * 0.11
            d.rounded_rectangle([855, y, 1165, y + 50], 12,
                                fill=col + (235,) if lit else (255, 255, 255, 24))
            d.text((880, y + 9), f"{i+1}. {name}", font=F(FONTB, 28),
                   fill=(30, 40, 30) if lit else MUTED)
        center_text(d, 425, 488, "hash cocok dengan komitmen awal",
                    F(FONTB, 28), TEXT)
    elif kind == "pay":
        filled = min(4, int(ease((p - 0.15) / 0.55) * 4.99))
        pot(d, 640, 360, filled / 4, f"{filled} GNOT")
        for i, (name, col) in enumerate(MEMBERS):
            ax = 200 + i * 295
            paid = i < filled
            avatar(d, ax, 215, name, col, r=40, ring=GOLD if i == 0 else None, dim=not paid)
            if paid:
                arrow(d, ax, 275, 640 + (ax - 640) * 0.25, 320, t + i * 0.25)
                coin(d, ax + (640 - ax) * ((t * 0.8 + i * 0.3) % 1), 285 + 40 * ((t * 0.8 + i * 0.3) % 1), 15)
        if p > 0.78:
            arrow(d, 640, 435, 215, 275, t, color=GOLD, width=7)
            center_text(d, 640, 488, "payout 4 GNOT → melati (transaksi yang sama)",
                        F(FONTB, 31), GOLD)
        else:
            center_text(d, 640, 488, "ronde 1 · penerima: melati", F(FONTB, 29), TEXT)
    elif kind == "rounds":
        for i, (name, col) in enumerate(MEMBERS):
            y = 195 + i * 82
            done = p * 4.6 >= i + 0.7
            d.rounded_rectangle([250, y, 1030, y + 66], 14,
                                fill=(140, 230, 60, 60) if done else (255, 255, 255, 22),
                                outline=ACCENT if done else MUTED, width=3)
            d.ellipse([275, y + 10, 321, y + 56], fill=col)
            d.text((340, y + 16), f"Ronde {i+1} → {name}", font=F(FONTB, 30), fill=TEXT)
            st = "PaidOut ✓ 4 GNOT" if done else "Collecting…"
            d.text((1005 - d.textlength(st, font=F(FONTB, 27)), y + 18), st,
                   font=F(FONTB, 27), fill=GOLD if done else MUTED)
    elif kind == "late":
        # kancil telat, jaminan menutup
        for i, (name, col) in enumerate(MEMBERS):
            ax = 200 + i * 295
            late = name == "kancil"
            avatar(d, ax, 225, name, col, r=42, ring=RED if late else None, dim=late)
            if late:
                center_text(d, ax, 300, "✗ tidak setor", F(FONTB, 26), RED)
                center_text(d, ax, 332, "strike #1", F(FONTB, 26), RED)
            else:
                center_text(d, ax, 300, "✓ setor 1", F(FONTB, 26), ACCENT)
        pot(d, 640, 470, ease((p - 0.3) / 0.5), "4 GNOT")
        if p > 0.45:
            arrow(d, 495, 370, 600, 425, t, color=GOLD)
            center_text(d, 360, 400, "jaminan kancil\nmenutup 1 GNOT", F(FONTB, 25), GOLD)
        center_text(d, 920, 440, "CloseRound\n(siapa pun)", F(FONTB, 26), TEXT)
    elif kind == "debt":
        rows = [("jaminan habis, kurang 1", "→ utang ke penerima", RED),
                ("payout pengutang nanti", "→ dipotong untuk berpiutang", GOLD),
                ("2 strike sebelum menerima", "→ dikeluarkan", RED),
                ("sudah menerima pot", "→ tidak bisa dikeluarkan", ACCENT)]
        for i, (a, b, c) in enumerate(rows):
            e = ease((t - 0.4 - i * (dur - 1.2) / 4) / 0.4)
            if e <= 0:
                continue
            y = 195 + i * 82
            d.rounded_rectangle([170, y, 1110, y + 66], 14, fill=(255, 255, 255, int(28 * e)),
                                outline=c, width=3)
            d.text((205, y + 17), a, font=F(FONTB, 28), fill=TEXT)
            d.text((1080 - d.textlength(b, font=F(FONT, 26)), y + 18), b, font=F(FONT, 26), fill=c)
    elif kind == "states":
        states = [("Open", "pendaftaran"), ("Active", "ronde berjalan"), ("Completed", "jaminan diklaim")]
        for i, (a, b) in enumerate(states):
            x = 150 + i * 350
            chip(d, x, 235, 290, a, p * 3.4 >= i + 0.5, b)
            if i < 2:
                arrow(d, x + 298, 277, x + 344, 277, t)
        chip(d, 150, 400, 290, "Cancelled", p > 0.55, "Cancel hanya dari Open")
        arrow(d, 295, 330, 295, 392, t, color=RED)
        center_text(d, 855, 425, "Ronde: Collecting → PaidOut / ClosedShort",
                    F(FONTB, 30), TEXT)
    elif kind == "custody":
        cnt = ease((p - 0.45) / 0.45)
        val = f"{int(20_000_000 * cnt):,}".replace(",", ".")
        for i, (lab, v, c) in enumerate([("masuk", val, TEXT), ("keluar", val, TEXT),
                                         ("tertahan", "0", GOLD)]):
            x = 130 + i * 365
            d.rounded_rectangle([x, 260, x + 320, 400], 18, fill=(255, 255, 255, 26),
                                outline=ACCENT, width=3)
            center_text(d, x + 160, 282, lab, F(FONT, 27), MUTED)
            center_text(d, x + 160, 322, v, F(FONTB, 38), c)
            center_text(d, x + 160, 368, "ugnot", F(FONT, 22), MUTED)
            if i < 2:
                center_text(d, x + 342, 312, "=" if i == 0 else "·", F(FONTB, 44), GOLD)
        center_text(d, 640, 470, "keluar hanya: payout · refund jaminan · offset utang — tanpa withdraw admin",
                    F(FONTB, 27), TEXT)
    elif kind == "demo":
        rows = [("Lingkaran #2 · Onyx (onyx-1)", "4 anggota × 1 GNOT"),
                ("Ronde 1–4", "PaidOut semua · pot 4 GNOT"),
                ("Status akhir", "Completed · jaminan kembali semua"),
                ("Custody", "20.000.000 masuk = keluar · tertahan 0"),
                ("Tes unit", "7/7 hijau")]
        for i, (a, b) in enumerate(rows):
            e = ease((t - 0.35 - i * 0.5) / 0.4)
            if e <= 0:
                continue
            y = 185 + i * 66
            d.rounded_rectangle([215, y, 1065, y + 54], 12, fill=(140, 230, 60, int(45 * e)))
            d.text((250, y + 12), "✓ " + a, font=F(FONTB, 27), fill=TEXT)
            d.text((1035 - d.textlength(b, font=F(FONT, 26)), y + 13), b, font=F(FONT, 26), fill=GOLD)
    elif kind == "try":
        cx, cy = 640, 300
        pot(d, cx, cy, 1.0, "4 GNOT")
        for i, (name, col) in enumerate(MEMBERS):
            ang = -math.pi / 2 + i * math.pi / 2 + t * 0.25
            avatar(d, cx + 340 * math.cos(ang), cy + 118 * math.sin(ang), name, col, r=38)
        center_text(d, 640, 488, "onyx.testnets.gno.land  ·  github.com/yusufzmmz/ulat-bulu",
                    F(FONTB, 29), GOLD)


def frame(title, kind, subs, t, dur, sub_idx):
    img = BASE.copy()
    d = ImageDraw.Draw(img, "RGBA")
    p = t / dur
    for i in range(14):
        bx = (i * 173 + t * (12 + i % 5 * 6)) % (W + 120) - 60
        by = 60 + (i * 67) % 440 + math.sin(t * 0.8 + i) * 14
        r = 10 + (i % 4) * 9
        d.ellipse([bx - r, by - r, bx + r, by + r], fill=(140, 230, 60, 24))
    d.rectangle([0, 0, W, 12], fill=ACCENT)
    te = ease(t / 0.5)
    ft = F(FONTB, 46)
    d.text((int(70 - (1 - te) * 80), 52), title, font=ft, fill=TEXT)
    uw = int(ease((t - 0.2) / 0.55) * min(620, d.textlength(title, font=ft)))
    d.rectangle([72, 118, 72 + uw, 124], fill=GOLD)
    fm = F(FONTM, 19)
    d.text((W - 70 - d.textlength("ulat bulu · testnet Onyx", font=fm), 18),
           "ulat bulu · testnet Onyx", font=fm, fill=MUTED)
    diagram(d, kind, t, dur)
    caterpillar(d, 130 + p * (W - 260), 550, t, scale=0.72)
    d.rectangle([0, 574, W, 580], fill=(255, 255, 255, 40))
    d.rectangle([0, 574, int(W * p), 580], fill=ACCENT)
    d.rectangle([0, 580, W, H], fill=(0, 0, 0))
    if 0 <= sub_idx < len(subs):
        fs = F(FONTB, 29)
        lines = textwrap.wrap(subs[sub_idx], width=68)[:3]
        y = 580 + (140 - len(lines) * 40) // 2
        for ln in lines:
            center_text(d, W / 2, y, ln, fs, (255, 240, 150))
            y += 40
    fade = min(t / 0.3, (dur - t) / 0.3, 1.0)
    if fade < 1:
        img = Image.blend(Image.new("RGB", (W, H), (0, 0, 0)), img, max(fade, 0.0))
    return img


def duration(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                          "-of", "csv=p=0", str(path)], capture_output=True, text=True)
    return float(out.stdout.strip())


def synth(text, idx):
    if os.environ.get("EDGE_TTS") == "1":
        import asyncio
        import certifi
        certifi.where = lambda: os.environ.get("SSL_CERT_FILE", "/etc/ssl/certs/ca-certificates.crt")
        import edge_tts
        mp3 = WORK / f"narr{idx}.mp3"
        proxy = os.environ.get("https_proxy") or os.environ.get("HTTPS_PROXY")

        async def run():
            c = edge_tts.Communicate(text, "id-ID-ArdiNeural", rate="-5%", proxy=proxy)
            await c.save(str(mp3))
        asyncio.run(run())
        return mp3
    wav = WORK / f"narr{idx}.wav"
    subprocess.run([PIPER, "--model", MODEL, "--output_file", str(wav),
                    "--length_scale", "1.06", "--noise_scale", "0.55",
                    "--noise_w", "0.9", "--sentence_silence", "0.35"],
                   input=text.encode(), check=True, capture_output=True)
    return wav


def main():
    parts = []
    for i, (title, kind, sents) in enumerate(SCENES):
        spoken = " ".join(s for s, _ in sents)
        subs = [s for _, s in sents]
        audio = synth(spoken, i)
        adur = duration(audio)
        dur = adur + 0.7
        weights = [len(s) + 14 for s, _ in sents]
        bounds, acc = [], 0.0
        for wgt in weights:
            acc += wgt / sum(weights) * adur
            bounds.append(acc)
        part = WORK / f"part{i}.mp4"
        proc = subprocess.Popen(
            ["ffmpeg", "-y", "-v", "error",
             "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
             "-i", str(audio), "-t", f"{dur:.2f}",
             "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "medium", "-crf", "20",
             "-c:a", "aac", "-b:a", "128k", "-af", "adelay=350|350,apad",
             "-shortest", str(part)], stdin=subprocess.PIPE)
        for f in range(int(dur * FPS)):
            t = f / FPS
            at = t - 0.35
            sub_idx = next((j for j, b in enumerate(bounds) if at < b), len(subs) - 1) if at >= 0 else -1
            proc.stdin.write(frame(title, kind, subs, t, dur, sub_idx).tobytes())
        proc.stdin.close()
        proc.wait()
        if proc.returncode != 0:
            raise SystemExit(f"ffmpeg scene {i} gagal rc={proc.returncode}")
        parts.append(part)
        print(f"scene {i}: {dur:.1f}s {title}", flush=True)
    lst = WORK / "list.txt"
    lst.write_text("".join(f"file '{p}'\n" for p in parts))
    raw = WORK / "raw.mp4"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0",
                    "-i", str(lst), "-c", "copy", str(raw)], check=True)
    # Piper dilunakkan terbaca ~115 kata/menit (terlalu lambat);
    # percepat 1,3x (atempo menjaga pitch) -> ~150 kata/menit, ~4 menit.
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(raw),
                    "-filter:v", "setpts=PTS/1.3", "-filter:a", "atempo=1.3",
                    "-r", str(FPS), "-c:v", "libx264", "-pix_fmt", "yuv420p",
                    "-preset", "medium", "-crf", "23",
                    "-c:a", "aac", "-b:a", "128k", str(OUT)], check=True)
    print("OUT", OUT, f"{duration(OUT):.1f}s", OUT.stat().st_size, "bytes")


if __name__ == "__main__":
    main()
