# ulat bulu — arisan on-chain di Gno.land

Arisan (rotating savings circle) sebagai realm Gno.land: anggota setor
tetap tiap ronde, satu anggota menerima seluruh pot bergiliran sampai
semua kebagian. Urutan penerima dikunci komitmen hash sebelum anggota
terkumpul, payout otomatis oleh realm, anggota telat tertutup jaminan
dan tercatat publik. Tanpa bandar yang memegang uang.

> **Status: LIVE di testnet Onyx (`onyx-1`), tes hijau 7/7, satu siklus demo penuh tuntas on-chain.**
> Realm: https://onyx.testnets.gno.land/r/g1kc4zsnmkapq3x04up4m9ezh0ggyhflyeq6rp0h/ulatbulu
> Deploy tx `e29868698aa06f808e11e65d19cd20d6cfbac9e1f783f6297cb66fb93056fa89`
> di blok 1789331 (12 Des 2026), Render terverifikasi terbuka
> (daftar lingkaran + cara ikut). Saldo deployer sesudah deploy:
> 297.847.700 ugnot.
> Target submission Gnome Tavern Hackathon (DoraHacks): sebelum
> 18 Des 2026 08:00 WIB.

## Cara kerja

1. **Buat lingkaran** — `CreateCircle(name, contribution, capacity,
   roundBlocks, saltHash)`: penyelenggara mengunci
   `saltHash = sha256(salt)` sebelum tahu siapa yang gabung.
2. **Gabung** — `Join(circleID)` dengan coin tepat 1× setoran sebagai
   jaminan (collateral). Kapasitas 3–20, satu alamat satu kursi.
3. **Mulai** — `Start(circleID, salt)`: realm memeriksa
   `sha256(salt) == saltHash`, urutan penerima diturunkan deterministik
   (anggota diurutkan menurut `sha256(salt ‖ alamat)`), tampil publik.
4. **Ronde** — semua anggota setor tepat 1× setoran lewat `Pay`.
   Setoran yang melengkapi pot memicu payout otomatis ke penerima
   giliran dalam tx yang sama.
5. **Telat** — lewat tenggat blok, siapa pun boleh `CloseRound`:
   setoran hilang ditutup jaminan, strike publik, kekurangan di luar
   jaminan jadi utang tercatat ke penerima (dipotong dari payout
   giliran pengutang kelak / diselesaikan dari jaminan sisa saat
   dikeluarkan). Dua strike sebelum menerima pot = dikeluarkan.
   `TopUpCollateral` mengisi ulang jaminan (boleh parsial).
6. **Selesai** — sesudah semua anggota tersisa menerima pot, lingkaran
   `Completed`; jaminan sisa ditarik lewat `ClaimCollateral`.
   `Cancel` hanya sebelum mulai, semua jaminan kembali.

State machine: lingkaran `Open → Active → Completed | Cancelled`;
ronde `Collecting → PaidOut | ClosedShort`.

## Keamanan / custody

- Invarian: coin yang dipegang realm untuk satu lingkaran selalu =
  Σ jaminan tertahan + setoran ronde berjalan belum payout
  (`TotalIn − TotalOut == CustodyHeld()`, `TotalOut ≤ TotalIn`).
- Jalur keluar coin hanya tiga: payout pot, refund jaminan, offset
  utang. **Tidak ada withdraw penyelenggara/admin.**
- Coin masuk divalidasi tepat denominasi `ugnot` dan tepat jumlah;
  coin yang ditempel ke panggilan non-payable ditolak (tidak terjebak).
- Panggilan payable hanya diterima sebagai direct user call
  (`maketx call`), identitas dari `cur.Previous()`, anti setor dobel
  per ronde, efek state sebelum `Send`.
- Kapasitas ≤20 membuat loop payout/close bounded.

## Struktur

- `ulatbulu/` — paket realm (`ulatbulu.gno` lifecycle, `rounds.gno`
  Pay/CloseRound/TopUp/Claim, `render.gno` UI markdown,
  `ulatbulu_test.gno` tes). Realm path tujuan:
  `gno.land/r/g1kc4zsnmkapq3x04up4m9ezh0ggyhflyeq6rp0h/ulatbulu`
- `hello/` — hello-realm fondasi (tes contoh).
- `gnowork.toml` + `deps/` — workspace lokal: salinan paket resmi
  `gno.land/p/nt/{ufmt,uassert,testutils,markdown/sanitize}` dan
  `gno.land/p/onbloc/diff` dari checkout gno v1.8.1 (lihat
  `deps/README.md`) supaya `gno test` jalan offline; impor di kode
  tetap path resmi, jadi deploy ke Onyx tidak berubah.
- `SPEC.md` — spec lengkap + kriteria sukses + rencana tes.

## Jalan lokal

Toolchain dipin v1.8.1 (unduh binary `gno` dari rilis resmi
gnolang/gno v1.8.1; `GNOROOT` = checkout sumber gno v1.8.1). Dari
folder ini:

```bash
export GNOROOT=/path/ke/checkout/gno-v1.8.1
gno test -v ./ulatbulu/...   # 7/7 PASS (2026-12-12)
gnodev   # devnet lokal + UI Render
```

## Berikutnya

1. ~~Faucet + deploy Onyx + verifikasi Render~~ — selesai 12 Des 2026
   (tx di atas; paket sempat "Not Yet Enabled" lalu di-enable approver
   otomatis GPAS beberapa menit sesudah deploy).
2. ~~Skrip demo 4 anggota satu siklus penuh on-chain~~ — selesai 12 Des 2026: lingkaran #2 Completed, 4 ronde PaidOut, jaminan kembali, custody 0 (20 jt ugnot in = 20 jt out). Log: `DEMO-LOG.md`, skrip: `demo/demo_cycle.py`, Render: https://onyx.testnets.gno.land/r/g1kc4zsnmkapq3x04up4m9ezh0ggyhflyeq6rp0h/ulatbulu/circle/2
3. ~~Repo publik + demo video narasi+subtitle~~ — selesai 12 Des 2026:
   repo https://github.com/yusufzmmz/ulat-bulu (MIT, tes hijau dari clone
   bersih), video 249 detik (±4 menit, penjelasan detail sistem + diagram contoh) narasi Bahasa Indonesia + subtitle di
   https://github.com/yusufzmmz/ulat-bulu/releases/tag/v1.0-demo
   (skrip: `demo/make_video.py`). Draf teks submission: `SUBMISSION-DRAFT.md`.
   Submit DoraHacks menunggu Agus, sebelum 18 Des 2026 08:00 WIB.

---

*EN summary: ulat bulu is a rotating savings circle (arisan) realm for
Gno.land. The payout order is hash-committed before members join and
derived deterministically from the revealed salt; each member locks
1x-contribution collateral; missed contributions are covered by that
collateral with a public strike and recorded debt; pots pay out
automatically. No admin withdraw exists. Code is complete, tests pass (7/7), a full 4-member demo cycle completed on-chain (circle #2, see DEMO-LOG.md),
and the realm is live on the Onyx testnet:
https://onyx.testnets.gno.land/r/g1kc4zsnmkapq3x04up4m9ezh0ggyhflyeq6rp0h/ulatbulu
(deploy tx e29868698aa06f808e11e65d19cd20d6cfbac9e1f783f6297cb66fb93056fa89,
block 1789331).*
