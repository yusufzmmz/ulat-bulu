#!/usr/bin/env python3
"""Demo video ulat bulu: slide PIL + narasi Piper (id-ID) + subtitle terbakar.

Output: ../ulat-bulu-demo.mp4 (1280x720). Butuh ffmpeg + piper + model
id_ID-news_tts-medium.onnx (path lewat env PIPER_BIN / PIPER_MODEL).
Semua angka di slide dari DEMO-LOG.md (lingkaran #2 on-chain).
"""
import os
import subprocess
import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "ulat-bulu-demo.mp4"
WORK = Path("/tmp/ulatbulu-video")
WORK.mkdir(exist_ok=True)
PIPER = os.environ.get("PIPER_BIN", str(HERE.parents[1] / "tools/piper/piper/piper"))
MODEL = os.environ.get("PIPER_MODEL", str(HERE.parents[1] / "tools/piper/id_ID-news_tts-medium.onnx"))
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONTB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONTM = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"

BG = (16, 42, 32)
ACCENT = (126, 211, 33)
TEXT = (240, 248, 240)
MUTED = (170, 200, 180)

SCENES = [
    ("ulat bulu",
     ["Arisan on-chain di Gno.land",
      "Tanpa bandar yang memegang uang",
      "Live di testnet Onyx (onyx-1)"],
     "Ini ulat bulu, arisan on-chain di Gno land. "
     "Anggota setor tetap tiap ronde, satu anggota menerima seluruh pot bergiliran, "
     "tanpa bandar yang memegang uang."),
    ("Masalah arisan biasa",
     ["Bandar memegang semua uang",
      "Urutan penerima bisa diatur diam-diam",
      "Anggota telat tidak tercatat",
      "Riwayat cuma di buku dan grup chat"],
     "Arisan biasa bergantung pada kepercayaan. Bandar memegang uang, "
     "urutan penerima bisa diatur diam-diam, dan anggota yang telat tidak tercatat."),
    ("Urutan dikunci komitmen hash",
     ["Penyelenggara mengunci sha256(salt)",
      "sebelum anggota terkumpul",
      "Urutan = anggota diurut hash(salt || alamat)",
      "Siapa pun bisa menghitung ulang"],
     "Di ulat bulu, penyelenggara mengunci hash salt sebelum anggota terkumpul. "
     "Saat mulai, salt dibuka dan urutan penerima diturunkan dari hash salt dan alamat. "
     "Tidak bisa diacak ulang, dan siapa pun bisa menghitung ulang."),
    ("Gabung dengan jaminan",
     ["Jaminan tepat 1x setoran",
      "Kapasitas 3-20, satu alamat satu kursi",
      "Telat: jaminan menutup setoran hilang",
      "Strike publik, utang tercatat"],
     "Setiap anggota mengunci jaminan tepat satu kali setoran. "
     "Kalau ada yang telat, jaminannya menutup setoran yang hilang, "
     "strike-nya tercatat publik, dan kekurangan jadi utang tercatat."),
    ("Payout otomatis",
     ["Semua setor lewat Pay",
      "Setoran pelengkap memicu payout",
      "dalam transaksi yang sama",
      "Tidak ada withdraw admin"],
     "Tiap ronde semua anggota setor. Setoran yang melengkapi pot "
     "langsung memicu payout ke penerima giliran dalam transaksi yang sama. "
     "Tidak ada tombol withdraw untuk penyelenggara."),
    ("Demo live: lingkaran #2",
     ["4 anggota, setoran 1 GNOT per ronde",
      "Urutan: melati, kancil, deployer, randu",
      "4 ronde PaidOut, pot 4 GNOT per ronde",
      "Status akhir: Completed"],
     "Ini demo nyatanya di Onyx. Lingkaran nomor dua, empat anggota, "
     "setoran satu GNOT per ronde. Urutan penerima melati, kancil, deployer, lalu randu. "
     "Empat ronde semuanya PaidOut, status akhir Completed."),
    ("Custody nol, terbukti",
     ["Total masuk 20.000.000 ugnot",
      "Total keluar 20.000.000 ugnot",
      "Tertahan di realm: 0 ugnot",
      "Jaminan semua kembali"],
     "Di akhir siklus, total masuk dua puluh juta ugnot, total keluar dua puluh juta ugnot, "
     "dan yang tertahan di realm nol. Semua jaminan kembali ke anggota."),
    ("Coba sendiri",
     ["Realm: onyx.testnets.gno.land",
      "/r/g1kc4zsn.../ulatbulu",
      "Repo: github.com/yusufzmmz/ulat-bulu",
      "Tes hijau 7/7, lisensi MIT"],
     "Ulat bulu live di testnet Onyx dan bisa dicoba siapa pun. "
     "Kode, tes tujuh dari tujuh hijau, dan log demo ada di GitHub yusufzmmz garis miring ulat-bulu. "
     "Terima kasih."),
]


def slide(idx, title, bullets, subtitle):
    img = Image.new("RGB", (1280, 720), BG)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, 1280, 14], fill=ACCENT)
    d.ellipse([1150, 40, 1230, 120], fill=ACCENT)
    d.ellipse([1090, 70, 1150, 130], fill=(90, 170, 40))
    ft = ImageFont.truetype(FONTB, 58 if idx == 0 else 46)
    d.text((70, 70), title, font=ft, fill=TEXT)
    fb = ImageFont.truetype(FONT, 34)
    y = 200
    for b in bullets:
        d.ellipse([78, y + 14, 94, y + 30], fill=ACCENT)
        d.text((120, y), b, font=fb, fill=TEXT)
        y += 62
    fm = ImageFont.truetype(FONTM, 20)
    d.text((70, 520), "ulat bulu - Gnome Tavern Hackathon - testnet Onyx", font=fm, fill=MUTED)
    # subtitle bar
    d.rectangle([0, 580, 1280, 720], fill=(0, 0, 0))
    fs = ImageFont.truetype(FONTB, 26)
    lines = textwrap.wrap(subtitle, width=74)[:3]
    y = 592
    for ln in lines:
        w = d.textlength(ln, font=fs)
        d.text(((1280 - w) / 2, y), ln, font=fs, fill=(255, 255, 120))
        y += 38
    p = WORK / f"slide{idx}.png"
    img.save(p)
    return p


def duration(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                          "-of", "csv=p=0", str(path)], capture_output=True, text=True)
    return float(out.stdout.strip())


def main():
    parts = []
    for i, (title, bullets, narr) in enumerate(SCENES):
        png = slide(i, title, bullets, narr)
        wav = WORK / f"narr{i}.wav"
        subprocess.run([PIPER, "--model", MODEL, "--output_file", str(wav)],
                       input=narr.encode(), check=True, capture_output=True)
        dur = duration(wav) + 0.5
        part = WORK / f"part{i}.mp4"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-loop", "1", "-i", str(png),
                        "-i", str(wav), "-t", f"{dur:.2f}", "-r", "30",
                        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "medium",
                        "-c:a", "aac", "-b:a", "128k", "-af", "apad", "-shortest",
                        str(part)], check=True)
        parts.append(part)
        print(f"scene {i}: {dur:.1f}s {title}")
    lst = WORK / "list.txt"
    lst.write_text("".join(f"file '{p}'\n" for p in parts))
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0",
                    "-i", str(lst), "-c", "copy", str(OUT)], check=True)
    print("OUT", OUT, f"{duration(OUT):.1f}s", OUT.stat().st_size, "bytes")


if __name__ == "__main__":
    main()
