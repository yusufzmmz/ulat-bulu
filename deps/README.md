# deps/ — salinan lokal paket resmi Gno (hanya untuk tes offline)

Isi folder ini adalah salinan apa adanya dari checkout gno v1.8.1
(`../tools/gno-src/examples/gno.land/p/...`), paket:

- `gno.land/p/nt/ufmt/v0`
- `gno.land/p/nt/uassert/v0`
- `gno.land/p/nt/testutils/v0`
- `gno.land/p/nt/markdown/sanitize/v0`
- `gno.land/p/onbloc/diff/v0` (dependensi uassert)

Alasan: `gno test` tanpa workspace mencoba mengunduh paket-paket ini
dari rpc.gno.land. Dengan `gnowork.toml` (kosong) di root proyek,
tooling menyelesaikan dependensi dari workspace lokal lebih dulu
(docs: configuring-gno-projects). Symlink tidak dipindai tooling,
jadi dipakai salinan nyata.

Kode produksi tetap mengimpor path resmi `gno.land/p/nt/...` —
di chain Onyx paket itu tersedia, dan yang di-deploy hanya folder
`ulatbulu/`, bukan `deps/`. Hak cipta/lisensi paket-paket ini milik
proyek Gno (lihat LICENSE.md di checkout gno-src).
