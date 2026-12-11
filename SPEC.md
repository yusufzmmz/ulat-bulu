# Spec: ulat bulu — arisan on-chain di Gno.land

<!-- Nama proyek "ulat bulu" dipilih Agus 2026-12-11 21:42 WIB.
     Realm path: gno.land/r/<alamat-g1-proyek>/ulatbulu (namespace di bawah
     alamat sendiri, permissionless). Brief: ~/workspace/research/gnome-tavern-brief-2026-12-11.md -->

## Problem & goal

Arisan (rotating savings circle) adalah kebiasaan finansial komunitas di
Indonesia: N anggota setor jumlah tetap tiap ronde, satu anggota menerima
seluruh pot bergiliran sampai semua kebagian. Masalahnya kepercayaan:
bandar memegang uang, urutan penerima bisa diatur diam-diam, anggota telat
tidak tercatat, riwayat cuma di buku/grup chat. **ulat bulu** memindahkan
mekanik itu ke realm Gno.land: urutan penerima dikunci komitmen hash
sebelum anggota terkumpul, setoran dan payout otomatis oleh realm (bukan
bandar), anggota telat tertutup jaminan dan tercatat publik, seluruh
riwayat terbaca di Render.

Sasaran juri Gnome Tavern Hackathon (DoraHacks): Technical 40% ·
User appeal 20% · Creativity 20% · Documentation & demo 20%. Target
realistis Builder Award $500 (14 slot), peluang naik kelas. Tema pesaing
yang sudah live (Splitwise ×2, Secret Santa, game fermentasi, kompetisi
berhadiah, prediction market) dihindari — arisan beda mekanik: rotasi +
komitmen urutan + jaminan.

## Success criteria (verifiable)

- [x] Realm `ulatbulu` live di testnet Onyx (`onyx-1`) — diverifikasi
  2026-12-12: deploy tx
  `e29868698aa06f808e11e65d19cd20d6cfbac9e1f783f6297cb66fb93056fa89`
  blok 1789331 sukses, Render terbuka HTTP 200 di
  https://onyx.testnets.gno.land/r/g1kc4zsnmkapq3x04up4m9ezh0ggyhflyeq6rp0h/ulatbulu
  (daftar lingkaran + cara ikut terbaca; paket di-enable approver
  otomatis GPAS beberapa menit sesudah deploy).
- [x] Satu siklus arisan penuh berjalan on-chain (lingkaran #2, Completed, DEMO-LOG.md, 12 Des 2026): buat lingkaran → 4 anggota
  gabung + jaminan → mulai (reveal salt, urutan terverifikasi) → 4 ronde
  setor → 4 payout bergiliran → jaminan kembali — diverifikasi: riwayat
  ledger di Render + saldo penerima berubah tiap ronde.
- [x] Urutan penerima tidak bisa diubah setelah lingkaran dibuat —
  diverifikasi: tes unit reveal salt salah ditolak; urutan hasil derivasi
  hash sama persis dengan hitungan ulang di luar realm.
- [ ] Anggota telat/gagal setor tertangani tanpa mengunci dana anggota lain —
  diverifikasi: tes unit + skenario demo (jaminan menutup setoran hilang,
  strike tercatat, ronde tetap payout).
- [x] Invarian custody (demo: 20 jt in = 20 jt out, tertahan 0): saldo realm selalu = total jaminan tertahan +
  setoran ronde berjalan yang belum payout; tidak ada jalur withdraw admin —
  diverifikasi: tes invarian sesudah tiap transisi + audit fungsi crossing
  (daftar fungsi publik tidak memuat withdraw bebas).
- [x] `gno test` hijau untuk seluruh paket — diverifikasi: output tes
  0 gagal sebelum deploy.
- [ ] Repo publik GitHub @yusufzmmz + README + demo video 2–3 menit
  (narasi + subtitle) — diverifikasi: tautan repo & video di submission
  DoraHacks sebelum 18 Des 2026 08:00 WIB.

## Scope / non-goals

In scope (v1 hackathon):
- Banyak lingkaran dalam satu realm; tiap lingkaran: nama, setoran tetap
  per ronde (ugnot), kapasitas anggota (3–20), durasi ronde dalam blok.
- Gabung dengan jaminan (collateral) tepat 1× setoran.
- Komitmen urutan: hash salt saat lingkaran dibuat; reveal saat mulai;
  urutan = anggota diurutkan hash(salt ‖ alamat).
- Setoran per ronde; payout otomatis pada setoran terakhir yang melengkapi
  pot; penutupan ronde lewat tenggat oleh siapa pun (permissionless).
- Penanganan telat: jaminan menutup setoran hilang, strike publik,
  kewajiban isi ulang jaminan, utang tercatat bila jaminan tidak cukup.
- Render markdown: daftar lingkaran, detail lingkaran (anggota, urutan,
  tabel ronde, ledger riwayat), petunjuk ikut.
- Tes unit menyeluruh + skrip demo 4 anggota 2–4 ronde.

Non-goals (eksplisit di luar):
- Token sendiri / ekonomi token; hanya ugnot testnet.
- Frontend web terpisah (Render bawaan gnoweb cukup; Actions tab untuk tx).
- Lelang giliran (arisan lelang), bunga, denda uang ke bandar, chat.
- Mainnet, dana asli, KYC di dalam realm.
- Konsep B (escrow bounty) dan C (game kebun) — antrean terpisah sesudah
  ulat bulu siap submit, bukan bagian spec ini.

## Constraints & deadlines

- **Deadline submit: 18 Des 2026 01:00 UTC (08:00 WIB).** Judging 18–21
  Des, payout 23–24 Des. Pemenang wajib KYC (±22 Des) — langkah Agus.
- Gratis saja: testnet Onyx, faucet https://faucet.gno.land butuh hCaptcha
  — **selesai diketuk Agus 2026-12-12 02:41 WIB**, masuk 300 GNOT ke
  alamat proyek di Onyx.
- Wallet khusus proyek (bukan wallet Agus); frasa pemulihan di luar repo,
  mode 600, tidak ditampilkan di chat/log.
- Toolchain dipin v1.8.1 (precompiled resmi, checksum terverifikasi) di
  `~/workspace/gnome-tavern/tools/`; GNOROOT dari checkout sumber v1.8.1.
- Paket realm immutable: sekali deploy path tidak bisa diubah — deploy
  hanya sesudah tes hijau + simulasi; perbaikan = path versi baru.
- Fee tx wajib ugnot; storage deposit 100 ugnot/byte — saldo faucet harus
  cukup untuk deploy + demo; simulate sebelum broadcast.
- Nama proyek persis "ulat bulu" (pilihan Agus); realm path `ulatbulu`.

## Design sketch

### Mekanik arisan

1. **Buat lingkaran** — `CreateCircle(name, contribution, capacity,
   roundBlocks, saltHash)`: penyelenggara mengunci `saltHash =
   sha256(salt)` sebelum tahu siapa yang gabung. Setoran `contribution`
   ugnot tetap; kapasitas 3–20; durasi ronde dalam blok (mis. demo pendek,
   pemakaian nyata ± setara mingguan).
2. **Gabung** — `Join(circleID)` crossing dengan coin tepat
   `contribution` ugnot sebagai **jaminan**. Satu alamat satu kursi.
   Jaminan kembali penuh di akhir siklus bila tidak pernah dipakai.
3. **Mulai** — `Start(circleID, salt)` oleh penyelenggara sesudah kursi
   penuh (atau ≥3 dan penyelenggara menutup pendaftaran): realm memeriksa
   `sha256(salt) == saltHash`, lalu urutan penerima diturunkan
   deterministik: anggota diurutkan menaik menurut
   `sha256(salt ‖ alamat)`. Penyelenggara tidak bisa mengacak ulang
   sesudah melihat anggota (salt sudah terkunci), anggota tidak bisa
   memprediksi urutan sebelum reveal (salt rahasia). Urutan tampil publik
   di Render sejak ronde 1.
4. **Ronde** — ada N ronde untuk N anggota. Tiap ronde semua anggota
   (termasuk penerima ronde itu) setor tepat `contribution` lewat
   `Pay(circleID)` crossing. Pot = N × contribution.
5. **Payout otomatis** — setoran yang melengkapi pot memicu payout dalam
   tx yang sama ke penerima giliran ronde itu (banker realm `Send`).
   Tidak perlu keeper/bandar.
6. **Tenggat & telat** — ronde punya tenggat blok. Lewat tenggat, siapa
   pun boleh `CloseRound(circleID)`: setoran yang hilang ditutup dari
   jaminan anggota yang telat (jaminannya berkurang), penerima tetap
   menerima pot penuh selama jaminan cukup; anggota telat kena **strike**
   tercatat publik dan wajib `TopUpCollateral` sebelum tenggat ronde
   berikutnya. Bila jaminan tidak cukup (sudah terpakai dan tidak diisi
   ulang), kekurangan dicatat sebagai **utang** anggota itu ke penerima
   ronde tersebut di ledger; payout ronde itu sebesar yang terkumpul +
   jaminan yang ada, dan payout giliran si pengutang kelak dipotong
   sebesar utangnya untuk dibayarkan ke yang berpiutang (offset
   penyelesaian). Dua strike sebelum menerima pot → kursi hangus:
   anggota dikeluarkan, ronde tersisa menyusut (urutan anggota lain
   tidak berubah), jaminan sisa dikembalikan sesudah dikurangi utang.
   Sesudah menerima pot, anggota tidak bisa dikeluarkan (kewajiban
   setor sisa ronde tetap; jaminan + utang publik jadi penekan).
7. **Selesai** — sesudah ronde terakhir payout, lingkaran `Completed`:
   jaminan sisa tiap anggota bisa ditarik `ClaimCollateral(circleID)`
   (atau dikirim otomatis bila gas memungkinkan — keputusan implementasi,
   klaim lebih aman). Penyelenggara boleh `Cancel` hanya sebelum mulai:
   semua jaminan kembali, lingkaran `Cancelled`.

### State machine

Lingkaran: `Open` (pendaftaran) → `Active` (ronde berjalan) →
`Completed` | `Cancelled` (hanya dari `Open`).
Ronde: `Collecting` → `PaidOut` (pot lengkap, payout seketika) |
`ClosedShort` (tenggat lewat, ditutup permissionless, jaminan/utang
menyelesaikan kekurangan). Transisi lain ditolak panic dengan pesan jelas.
Anggota: `Joined` → (`Struck` ×n) → `Expelled` (2 strike pra-payout) |
`Done` (siklus selesai, jaminan diklaim).

### Custody & keamanan

- Realm memegang coin lewat banker API; **invarian**: saldo realm =
  Σ jaminan tertahan + Σ setoran ronde berjalan belum payout. Setiap
  fungsi crossing menjaga invarian ini; tes memeriksanya sesudah tiap
  transisi.
- Jalur keluar coin hanya tiga: payout pot ke penerima giliran,
  pengembalian jaminan (selesai/batal/keluar), offset utang ke
  berpiutang. Tidak ada withdraw penyelenggara/admin — penyelenggara
  tidak punya kuasa dana sesudah lingkaran dibuat.
- Coin masuk divalidasi tepat denominasi `ugnot` dan tepat jumlah
  (jaminan/setoran/topup); kelebihan/kekurangan ditolak, bukan diterima
  diam-diam.
- Anti-replay per ronde: catatan setor per (ronde, anggota); setor dua
  kali ditolak. Payout ditandai sebelum `Send` (effects-before-send).
- Identitas pemanggil dari `std.PrevRealm()`/caller crossing — tidak ada
  parameter "atas nama".
- Jumlah dibatasi kapasitas ≤20 agar loop payout/close bounded gas.

### Render

`Render(path)` markdown: `""` daftar lingkaran + cara ikut;
`"circle/<id>"` detail: parameter, anggota + status jaminan/strike,
urutan penerima (sesudah mulai), tabel ronde (penerima, terkumpul,
tenggat, status), ledger riwayat append-only (gabung, setor, payout,
strike, utang, refund) dengan nomor blok. Bahasa UI: Inggris (juri) dengan
istilah arisan dijelaskan; README dwibahasa ringkas.

### Alternatif ditolak

- Urutan dipilih penyelenggara + hash daftar: penyelenggara tetap bisa
  menyusun urutan menguntungkan diri sebelum komitmen. Derivasi dari
  salt terkunci lebih adil dan bisa diverifikasi siapa pun.
- Acak dari block hash saat mulai: bisa dimanipulasi validator/penyelenggara
  memilih waktu mulai; salt commitment lebih bersih.
- Tanpa jaminan, telat = pot kurang: menghukum penerima yang tidak salah;
  jaminan 1× setoran membuat pot utuh pada kegagalan pertama.
- Frontend terpisah: makan waktu 6 hari; Render + Actions cukup untuk demo.

## Task breakdown

- [x] T1 Fondasi: spec ini, toolchain v1.8.1 terverifikasi, wallet proyek,
  hello-realm lokal + tes contoh hijau.
- [x] T2 Paket realm inti: tipe + state machine lingkaran/ronde/anggota,
  CreateCircle/Join/Cancel + tes. (butuh faucet Agus untuk deploy nanti,
  bukan untuk kode)
  - Status 2026-12-12: kode T2–T4 tertulis di `ulatbulu/` + README;
    `gno test` HIJAU 7/7 (persetujuan Agus 02:09 WIB; dependensi
    p/nt + onbloc/diff diselesaikan lokal lewat workspace
    `gnowork.toml` + salinan di `deps/`, lihat README).
- [x] T3 Start + derivasi urutan salt, Pay + payout otomatis, CloseRound +
  jaminan/strike/utang/offset + tes invarian custody.
- [x] T4 Render daftar + detail + ledger; poles pesan error.
- [x] T5 Deploy Onyx ✓ 2026-12-12, verifikasi Render explorer ✓,
  skrip demo 4 anggota + satu siklus penuh on-chain ✓ (lingkaran #2 Completed).
- [ ] T6 Repo publik GitHub + README, demo video narasi+subtitle,
  submission DoraHacks sebelum 18 Des 08:00 WIB.

## Test plan

- `gno test` paket realm (testutils untuk caller + coin crossing):
  - Buat/gabung: kapasitas, kursi dobel ditolak, jaminan salah jumlah
    ditolak, batal sebelum mulai mengembalikan semua jaminan.
  - Komitmen urutan: salt salah ditolak; urutan = derivasi hash yang
    dihitung ulang di tes; urutan tidak berubah antar-ronde.
  - Ronde bahagia: 4 anggota, 4 ronde, tiap penerima menerima pot penuh
    tepat sekali, jaminan kembali utuh, invarian saldo tiap langkah.
  - Telat: satu anggota absen → CloseRound sesudah tenggat → pot utuh
    dari jaminan, strike tercatat, topup memulihkan; absen lagi tanpa
    topup → utang tercatat + offset pada giliran pengutang; 2 strike
    pra-payout → dikeluarkan, siklus menyusut dengan benar.
  - Penyalahgunaan: setor dua kali, setor sesudah payout, CloseRound
    sebelum tenggat, Start dua kali, klaim jaminan dua kali — semua
    ditolak.
- Lokal: `gnodev` menjalankan realm + Render terbaca; skrip demo lokal
  sebelum menyentuh Onyx.
- On-chain: simulate deploy, deploy, jalankan siklus demo di Onyx,
  cocokkan ledger Render dengan saldo alamat demo.

## Risks & open questions

- **Faucet hCaptcha** menunggu ketukan Agus; tanpa itu deploy tertunda
  (kode + tes lokal tetap jalan). Mitigasi: siapkan alamat g1 + tautan
  faucet persis sejak malam ini.
- API banker/crossing Gno v1.8.1 bisa beda dari ingatan — verifikasi dari
  contoh di checkout sumber v1.8.1 sebelum menulis T2, bukan dari hafalan.
- Storage deposit deploy realm besar bisa melebihi jatah faucet sekali
  klaim — ukur saat simulate; bila kurang, klaim faucet hari berikutnya
  atau rampingkan kode/ledger (ledger dibatasi entri per lingkaran).
- Pool hadiah dua versi ($20k vs $40k) — tidak memengaruhi build; target
  Builder Award $500 konsisten di semua sumber.
- KYC pemenang langkah Agus ±22 Des; di luar kendali build.
