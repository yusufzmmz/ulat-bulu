# Demo log — satu siklus penuh arisan ulat bulu di Onyx

- Realm: [gno.land/r/g1kc4zsnmkapq3x04up4m9ezh0ggyhflyeq6rp0h/ulatbulu](https://onyx.testnets.gno.land/r/g1kc4zsnmkapq3x04up4m9ezh0ggyhflyeq6rp0h/ulatbulu)
- Chain: `onyx-1`, setoran 1000000 ugnot (1 GNOT)/ronde, jaminan 1000000 ugnot, kapasitas 4, ronde 100000 blok
- Saldo proyek awal: 256659200 ugnot

## Wallet demo
- `ulatbulu-deployer`: `g1kc4zsnmkapq3x04up4m9ezh0ggyhflyeq6rp0h` saldo 255401800 ugnot
- `demo-kancil`: `g1jwufm8rm03c6gywvas26scr4jelu4s59zyl0a0` saldo 20000000 ugnot
- `demo-melati`: `g1td0w9lenue67cr8ypna82vttrgqgez4j6mzfqf` saldo 10000000 ugnot
- `demo-randu`: `g1vfmu7qxrnyfyrvtu299cf6ydr9ueyv0t9vzyxl` saldo 0 ugnot

## Pendanaan wallet demo (testnet, dari saldo proyek)
- demo-kancil sudah cukup saldo, lewati pendanaan
- Danai demo-melati 10000000 ugnot: tx [`11379c8e38c90840…`](https://onyx.testnets.gno.land/tx/11379c8e38c90840436724a14ffbdfae8384a4f798614134af01b040678b94d9)
- demo-randu sudah cukup saldo, lewati pendanaan
- Saldo demo-kancil sesudah danai: 18264500 ugnot
- Saldo demo-melati sesudah danai: 18264500 ugnot
- Saldo demo-randu sesudah danai: 18163700 ugnot

## Buat lingkaran (komitmen urutan dikunci sebelum anggota gabung)
- saltHash (sha256(salt)): `815feaa97059389ac200d50a2747fe9c1580b7b5e2a1882d622e58c277eb6da7` — salt dirahasiakan sampai Start
- Lingkaran sudah dibuat pada run sebelumnya, lanjut resume
- Circle ID: **2** — Render: https://onyx.testnets.gno.land/r/g1kc4zsnmkapq3x04up4m9ezh0ggyhflyeq6rp0h/ulatbulu/circle/2

## Gabung + jaminan 1× setoran

## Start (reveal salt, urutan terkunci)
- Urutan penerima: `demo-melati` → `demo-kancil` → `ulatbulu-deployer` → `demo-randu`
- Urutan cocok dengan hitungan ulang sha256(salt‖alamat) di luar realm ✔

## Ronde 1 — penerima `demo-melati`
- Saldo penerima 18264500 → 18264500 ugnot (pot 4000000 ugnot payout otomatis pada setoran pelengkap; selisih bersih termasuk setoran+gas penerima sendiri)
- Render: ronde 1 **PaidOut** ✔

## Ronde 2 — penerima `demo-kancil`
- Saldo penerima 18264500 → 18264500 ugnot (pot 4000000 ugnot payout otomatis pada setoran pelengkap; selisih bersih termasuk setoran+gas penerima sendiri)
- Render: ronde 2 **PaidOut** ✔

## Ronde 3 — penerima `ulatbulu-deployer`
- Saldo penerima 234317000 → 234317000 ugnot (pot 4000000 ugnot payout otomatis pada setoran pelengkap; selisih bersih termasuk setoran+gas penerima sendiri)
- Render: ronde 3 **PaidOut** ✔

## Ronde 4 — penerima `demo-randu`
- Saldo penerima 18163700 → 18163700 ugnot (pot 4000000 ugnot payout otomatis pada setoran pelengkap; selisih bersih termasuk setoran+gas penerima sendiri)
- Render: ronde 4 **PaidOut** ✔

## Klaim jaminan
- ClaimCollateral ulatbulu-deployer: tx [`ffc1a650c3db3150…`](https://onyx.testnets.gno.land/tx/ffc1a650c3db3150b64ebd1920451b6a910e7a796aab8e76ff30e5a69b8f981a)
- ClaimCollateral demo-kancil: tx [`7a2ebd4c64835d5a…`](https://onyx.testnets.gno.land/tx/7a2ebd4c64835d5a168afca45c6562b849061f75f72ac65cdc06d20327e73606)
- ClaimCollateral demo-melati: broadcast 502, verifikasi on-chain…
- ClaimCollateral demo-melati: terbukti mendarat di Render ✔ (hash tx tidak terbaca dari respons 502)
- ClaimCollateral demo-randu: tx [`f68bebda92616d89…`](https://onyx.testnets.gno.land/tx/f68bebda92616d89de78757150b41acf12bdf0541e45061941e462a374394109)

## Verifikasi akhir
- Render lingkaran: https://onyx.testnets.gno.land/r/g1kc4zsnmkapq3x04up4m9ezh0ggyhflyeq6rp0h/ulatbulu/circle/2
- Status lingkaran: **Completed**
- Custody: 0 ugnot tertahan, TotalIn 20000000, TotalOut 20000000 (TotalOut ≤ TotalIn: True, selisih = tertahan: True)
- Baris ledger menyebut payout: 5 (detail penuh di Render)
- Saldo akhir `ulatbulu-deployer` (`g1kc4zsnmkapq3x04up4m9ezh0ggyhflyeq6rp0h`): 235201800 ugnot
- Saldo akhir `demo-kancil` (`g1jwufm8rm03c6gywvas26scr4jelu4s59zyl0a0`): 19149300 ugnot
- Saldo akhir `demo-melati` (`g1td0w9lenue67cr8ypna82vttrgqgez4j6mzfqf`): 19149300 ugnot
- Saldo akhir `demo-randu` (`g1vfmu7qxrnyfyrvtu299cf6ydr9ueyv0t9vzyxl`): 19048500 ugnot
- Saldo proyek akhir: 235201800 ugnot

## Semua tx
- Join demo-kancil: [43f57348082afc3e7674caca73b869662e18f088831ea90d7aa33ee00c462b23](https://onyx.testnets.gno.land/tx/43f57348082afc3e7674caca73b869662e18f088831ea90d7aa33ee00c462b23)
- Join demo-melati: [677f3c3e59f6cc24bbaa9fe3c113136801f8145f592bd925d469654535927709](https://onyx.testnets.gno.land/tx/677f3c3e59f6cc24bbaa9fe3c113136801f8145f592bd925d469654535927709)
- Join demo-randu: [9f75166e74736e0c8eb15aa15483f156498a3035e408d699d1f99d3a4e73522e](https://onyx.testnets.gno.land/tx/9f75166e74736e0c8eb15aa15483f156498a3035e408d699d1f99d3a4e73522e)
- Start: [97597ce475c026a6502cfc42b3e243a8323b4d7ef8c786b5c5bb83c7f294fb1e](https://onyx.testnets.gno.land/tx/97597ce475c026a6502cfc42b3e243a8323b4d7ef8c786b5c5bb83c7f294fb1e)
- Pay ronde 1 ulatbulu-deployer: [6bfd4edfc4cc89a35aaef05088cac8b80354be8e77ce927876dfa2bead45b7bd](https://onyx.testnets.gno.land/tx/6bfd4edfc4cc89a35aaef05088cac8b80354be8e77ce927876dfa2bead45b7bd)
- Pay ronde 1 demo-melati: [911909bf25b740ddd3ac8432c4f5f8b15a72604237223345e7baf40998807e82](https://onyx.testnets.gno.land/tx/911909bf25b740ddd3ac8432c4f5f8b15a72604237223345e7baf40998807e82)
- Danai demo-randu 10000000 ugnot: [54b11419374bbb008a92d2380e6799d37005c101893cc4dba26f7217f042060f](https://onyx.testnets.gno.land/tx/54b11419374bbb008a92d2380e6799d37005c101893cc4dba26f7217f042060f)
- Pay ronde 2 demo-kancil: [a5c4be51b73ab76a6587907037837ee0c1d7ad7a972f554ff3060c661565d41e](https://onyx.testnets.gno.land/tx/a5c4be51b73ab76a6587907037837ee0c1d7ad7a972f554ff3060c661565d41e)
- Pay ronde 2 demo-melati: [c93a7fe7011ebb73c21c972ae43b4424132f99f0f7642b69f27a6749f812a970](https://onyx.testnets.gno.land/tx/c93a7fe7011ebb73c21c972ae43b4424132f99f0f7642b69f27a6749f812a970)
- Pay ronde 2 demo-randu: [3072a06d3a0252027314593452003124be8ee82dc7ca03558ba5852aff31e8c1](https://onyx.testnets.gno.land/tx/3072a06d3a0252027314593452003124be8ee82dc7ca03558ba5852aff31e8c1)
- Pay ronde 3 ulatbulu-deployer: [2d36da5aebed8d9d14dc494aee98403c1ba1e6ad6632ed70e76342747e188226](https://onyx.testnets.gno.land/tx/2d36da5aebed8d9d14dc494aee98403c1ba1e6ad6632ed70e76342747e188226)
- Pay ronde 3 demo-melati: [24510e3160d604f4f1b69b4596695ca51b5eefe7520dad3e84e5569ab0b88fc8](https://onyx.testnets.gno.land/tx/24510e3160d604f4f1b69b4596695ca51b5eefe7520dad3e84e5569ab0b88fc8)
- Pay ronde 3 demo-randu: [6814724b72810cccbed510efa21cfec69ab6c5cb1d93e759da37f3275eec4d3d](https://onyx.testnets.gno.land/tx/6814724b72810cccbed510efa21cfec69ab6c5cb1d93e759da37f3275eec4d3d)
- Pay ronde 4 ulatbulu-deployer: [9831ad57c4ef9f7e49fada565ab153711a3d7e464745d942e81e4621f7ccd1c2](https://onyx.testnets.gno.land/tx/9831ad57c4ef9f7e49fada565ab153711a3d7e464745d942e81e4621f7ccd1c2)
- Pay ronde 4 demo-kancil: [61ce68a644bb3749e7bbef6d8d27bc0b716ad4f61c41607058628bf24ed739d9](https://onyx.testnets.gno.land/tx/61ce68a644bb3749e7bbef6d8d27bc0b716ad4f61c41607058628bf24ed739d9)
- Pay ronde 4 demo-melati: [4c5baddaa62f61ef10d612299ac3f3ed22c345ad43c81bab8821f62ed02e9dac](https://onyx.testnets.gno.land/tx/4c5baddaa62f61ef10d612299ac3f3ed22c345ad43c81bab8821f62ed02e9dac)
- Pay ronde 4 demo-randu: [60afd91566ef5fcec34629db1ed768dda76f45b05b7b52bc5ed1d88a3973c66a](https://onyx.testnets.gno.land/tx/60afd91566ef5fcec34629db1ed768dda76f45b05b7b52bc5ed1d88a3973c66a)
- Danai demo-melati 10000000 ugnot: [11379c8e38c90840436724a14ffbdfae8384a4f798614134af01b040678b94d9](https://onyx.testnets.gno.land/tx/11379c8e38c90840436724a14ffbdfae8384a4f798614134af01b040678b94d9)
- ClaimCollateral ulatbulu-deployer: [ffc1a650c3db3150b64ebd1920451b6a910e7a796aab8e76ff30e5a69b8f981a](https://onyx.testnets.gno.land/tx/ffc1a650c3db3150b64ebd1920451b6a910e7a796aab8e76ff30e5a69b8f981a)
- ClaimCollateral demo-kancil: [7a2ebd4c64835d5a168afca45c6562b849061f75f72ac65cdc06d20327e73606](https://onyx.testnets.gno.land/tx/7a2ebd4c64835d5a168afca45c6562b849061f75f72ac65cdc06d20327e73606)
- ClaimCollateral demo-randu: [f68bebda92616d89de78757150b41acf12bdf0541e45061941e462a374394109](https://onyx.testnets.gno.land/tx/f68bebda92616d89de78757150b41acf12bdf0541e45061941e462a374394109)

## Render detail lingkaran (salinan saat verifikasi)

```markdown
# Circle #2: Demo Arisan Ulat Bulu

- Status: **Completed**
- Organizer: `g1kc4zsnmkapq3x04up4m9ezh0ggyhflyeq6rp0h`
- Contribution: 1000000ugnot per member per round
- Capacity: 4 members, round length 100000 blocks
- Order commitment (sha256 of salt, locked at creation): `815feaa97059389ac200d50a2747fe9c1580b7b5e2a1882d622e58c277eb6da7`
- Revealed salt: `ulatbulu\-demo\-72360d60e28f6069` — recompute the order yourself: sort members by sha256(salt || address)
- Custody: 0ugnot held (collateral + current round), 20000000ugnot in / 20000000ugnot out total

## Members

| Member | Collateral | Strikes | Received pot | Status |
|---|---|---|---|---|
| `g1kc4zsnmkapq3x04up4m9ezh0ggyhflyeq6rp0h` | 0ugnot | 0 | yes | active |
| `g1jwufm8rm03c6gywvas26scr4jelu4s59zyl0a0` | 0ugnot | 0 | yes | active |
| `g1td0w9lenue67cr8ypna82vttrgqgez4j6mzfqf` | 0ugnot | 0 | yes | active |
| `g1vfmu7qxrnyfyrvtu299cf6ydr9ueyv0t9vzyxl` | 0ugnot | 0 | yes | active |

## Payout order (locked)

1. `g1td0w9lenue67cr8ypna82vttrgqgez4j6mzfqf` — paid
2. `g1jwufm8rm03c6gywvas26scr4jelu4s59zyl0a0` — paid
3. `g1kc4zsnmkapq3x04up4m9ezh0ggyhflyeq6rp0h` — paid
4. `g1vfmu7qxrnyfyrvtu299cf6ydr9ueyv0t9vzyxl` — paid

## Rounds

| Round | Recipient | Status | Pot |
|---|---|---|---|
| 1 | `g1td0w9lenue67cr8ypna82vttrgqgez4j6mzfqf` | PaidOut | 4000000ugnot |
| 2 | `g1jwufm8rm03c6gywvas26scr4jelu4s59zyl0a0` | PaidOut | 4000000ugnot |
| 3 | `g1kc4zsnmkapq3x04up4m9ezh0ggyhflyeq6rp0h` | PaidOut | 4000000ugnot |
| 4 | `g1vfmu7qxrnyfyrvtu299cf6ydr9ueyv0t9vzyxl` | PaidOut | 4000000ugnot |

## Ledger

- [block 1789875] circle created by g1kc4zsnmkapq3x04up4m9ezh0ggyhflyeq6rp0h: contribution 1000000ugnot, capacity 4, round 100000 blocks, order commitment 815feaa97059389ac200d50a2747fe9c1580b7b5e2a1882d622e58c277eb6da7
- [block 1789890] g1kc4zsnmkapq3x04up4m9ezh0ggyhflyeq6rp0h joined, collateral 1000000ugnot locked (1/4 seats)
- [block 1790052] g1jwufm8rm03c6gywvas26scr4jelu4s59zyl0a0 joined, collateral 1000000ugnot locked (2/4 seats)
- [block 1790054] g1td0w9lenue67cr8ypna82vttrgqgez4j6mzfqf joined, collateral 1000000ugnot locked (3/4 seats)
- [block 1790056] g1vfmu7qxrnyfyrvtu299cf6ydr9ueyv0t9vzyxl joined, collateral 1000000ugnot locked (4/4 seats)
- [block 1790059] started with 4 members; salt revealed, payout order derived from commitment
- [block 1790059] payout order #1: g1td0w9lenue67cr8ypna82vttrgqgez4j6mzfqf
- [block 1790059] payout order #2: g1jwufm8rm03c6gywvas26scr4jelu4s59zyl0a0
- [block 1790059] payout order #3: g1kc4zsnmkapq3x04up4m9ezh0ggyhflyeq6rp0h
- [block 1790059] payout order #4: g1vfmu7qxrnyfyrvtu299cf6ydr9ueyv0t9vzyxl
- [block 1790067] round 1: g1kc4zsnmkapq3x04up4m9ezh0ggyhflyeq6rp0h contributed 1000000ugnot (1/4 paid)
- [block 1790071] round 1: g1jwufm8rm03c6gywvas26scr4jelu4s59zyl0a0 contributed 1000000ugnot (2/4 paid)
- [block 1790075] round 1: g1td0w9lenue67cr8ypna82vttrgqgez4j6mzfqf contributed 1000000ugnot (3/4 paid)
- [block 1790078] round 1: g1vfmu7qxrnyfyrvtu299cf6ydr9ueyv0t9vzyxl contributed 1000000ugnot (4/4 paid)
- [block 1790078] round 1 PaidOut: pot 4000000ugnot to g1td0w9lenue67cr8ypna82vttrgqgez4j6mzfqf
- [block 1790265] round 2: g1kc4zsnmkapq3x04up4m9ezh0ggyhflyeq6rp0h contributed 1000000ugnot (1/4 paid)
- [block 1790270] round 2: g1jwufm8rm03c6gywvas26scr4jelu4s59zyl0a0 contributed 1000000ugnot (2/4 paid)
- [block 1790273] round 2: g1td0w9lenue67cr8ypna82vttrgqgez4j6mzfqf contributed 1000000ugnot (3/4 paid)
- [block 1790275] round 2: g1vfmu7qxrnyfyrvtu299cf6ydr9ueyv0t9vzyxl contributed 1000000ugnot (4/4 paid)
- [block 1790275] round 2 PaidOut: pot 4000000ugnot to g1jwufm8rm03c6gywvas26scr4jelu4s59zyl0a0
- [block 1790279] round 3: g1kc4zsnmkapq3x04up4m9ezh0ggyhflyeq6rp0h contributed 1000000ugnot (1/4 paid)
- [block 1790283] round 3: g1jwufm8rm03c6gywvas26scr4jelu4s59zyl0a0 contributed 1000000ugnot (2/4 paid)
- [block 1790485] round 3: g1td0w9lenue67cr8ypna82vttrgqgez4j6mzfqf contributed 1000000ugnot (3/4 paid)
- [block 1790488] round 3: g1vfmu7qxrnyfyrvtu299cf6ydr9ueyv0t9vzyxl contributed 1000000ugnot (4/4 paid)
- [block 1790488] round 3 PaidOut: pot 4000000ugnot to g1kc4zsnmkapq3x04up4m9ezh0ggyhflyeq6rp0h
- [block 1790499] round 4: g1kc4zsnmkapq3x04up4m9ezh0ggyhflyeq6rp0h contributed 1000000ugnot (1/4 paid)
- [block 1790510] round 4: g1jwufm8rm03c6gywvas26scr4jelu4s59zyl0a0 contributed 1000000ugnot (2/4 paid)
- [block 1790513] round 4: g1td0w9lenue67cr8ypna82vttrgqgez4j6mzfqf contributed 1000000ugnot (3/4 paid)
- [block 1790520] round 4: g1vfmu7qxrnyfyrvtu299cf6ydr9ueyv0t9vzyxl contributed 1000000ugnot (4/4 paid)
- [block 1790520] round 4 PaidOut: pot 4000000ugnot to g1vfmu7qxrnyfyrvtu299cf6ydr9ueyv0t9vzyxl
- [block 1790520] circle completed: every remaining member received the pot; collateral is claimable
- [block 1790675] collateral claim 1000000ugnot by g1kc4zsnmkapq3x04up4m9ezh0ggyhflyeq6rp0h
- [block 1790680] collateral claim 1000000ugnot by g1jwufm8rm03c6gywvas26scr4jelu4s59zyl0a0
- [block 1790682] collateral claim 1000000ugnot by g1td0w9lenue67cr8ypna82vttrgqgez4j6mzfqf
- [block 1790688] collateral claim 1000000ugnot by g1vfmu7qxrnyfyrvtu299cf6ydr9ueyv0t9vzyxl
```

## Catatan kejujuran run demo

- Lingkaran #1 adalah percobaan pertama yang salt-nya hilang saat skrip
  mati di tengah jalan (sebelum state persisten ditambahkan): status Open,
  0 anggota, tidak ada dana terkunci, tidak bisa di-Start. Lingkaran demo
  yang tuntas adalah #2 di atas.
- Pool RPC Onyx selama run memuat node tertinggal ribuan blok dan sering
  memutus koneksi/502 pada broadcast. Beberapa tx mendarat tanpa hash
  terbaca (Join deployer, CreateCircle #2, Pay ronde 1 kancil, Pay ronde 2
  deployer, Pay ronde 3 kancil, ClaimCollateral melati) — semuanya
  dibuktikan dari ledger Render di atas, bukan dari respons broadcast.
- Bacaan saldo basi dari node tertinggal menyebabkan pendanaan ulang
  testnet (kancil total 20 GNOT, randu dan melati masing-masing sempat
  ditambah 10 GNOT lagi). Semua testnet, tercatat di daftar tx.
- Tx pendanaan awal yang hash-nya terbaca di run pertama:
  Danai demo-kancil [231edca93dc83901ab0f7ab66a863d7c9cb187bc879e717c9f56c769118312c0](https://onyx.testnets.gno.land/tx/231edca93dc83901ab0f7ab66a863d7c9cb187bc879e717c9f56c769118312c0),
  Danai demo-kancil (ulang, saldo basi) [e7917828d6d6ac367fe230c78c7324772792d53cb12d1616e6ac0d7c401398ad](https://onyx.testnets.gno.land/tx/e7917828d6d6ac367fe230c78c7324772792d53cb12d1616e6ac0d7c401398ad).
  CreateCircle #1: [3c40d85f42c766c23b13adfcc3a839eb6dc5bce94ae9d6f350551ba1dbc15fb0](https://onyx.testnets.gno.land/tx/3c40d85f42c766c23b13adfcc3a839eb6dc5bce94ae9d6f350551ba1dbc15fb0).
