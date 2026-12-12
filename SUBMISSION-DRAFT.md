# Draf submission DoraHacks — Gnome Tavern Hackathon

> Status: DRAF, belum disubmit. Submit/daftar menunggu Agus.
> Deadline: 18 Des 2026 08:00 WIB. Pemenang wajib KYC (±22 Des, langkah Agus).

## Judul proyek

ulat bulu — arisan on-chain di Gno.land

## Deskripsi singkat (tagline)

Rotating savings circle (arisan) realm for Gno.land: hash-committed payout
order, 1x-contribution collateral, automatic payouts, public strikes.
No organizer ever holds the money. Live on Onyx testnet, full demo cycle
completed on-chain.

## Deskripsi

Arisan is Indonesia's community rotating savings circle: N members
contribute a fixed amount each round, one member receives the whole pot
in turn until everyone has had it. The weak point is trust — the organizer
holds the money, the payout order can be rigged quietly, late members go
unrecorded, and the history lives in a notebook or group chat.

**ulat bulu** moves that mechanic into a Gno.land realm:

- **Hash-committed order.** The organizer locks `sha256(salt)` before
  knowing who joins. At start, the salt is revealed and the payout order
  is derived deterministically by sorting members by
  `sha256(salt || address)`. It cannot be reshuffled after seeing the
  members, and anyone can recompute it.
- **Collateral.** Each member locks exactly 1x contribution to join
  (capacity 3–20, one address one seat).
- **Automatic payout.** Every member contributes each round via `Pay`;
  the contribution that completes the pot triggers payout to that round's
  recipient in the same transaction. No keeper, no organizer custody.
- **Late handling.** Past the round deadline anyone may `CloseRound`:
  the missing contribution is covered by the late member's collateral,
  a public strike is recorded, and any shortfall becomes recorded debt
  offset against their future payout. Two strikes before receiving the
  pot means expulsion.
- **Custody invariant.** Realm-held coins always equal locked collateral
  plus current-round contributions; coin exits only as pot payout,
  collateral refund, or debt offset. There is no admin withdraw.
- **Public ledger.** Render shows circles, members, locked order, round
  table, and an append-only ledger with block numbers.

### Proof it works (Onyx testnet, chain `onyx-1`)

- Realm live: https://onyx.testnets.gno.land/r/g1kc4zsnmkapq3x04up4m9ezh0ggyhflyeq6rp0h/ulatbulu
  (deploy tx `e29868698aa06f808e11e65d19cd20d6cfbac9e1f783f6297cb66fb93056fa89`, block 1789331)
- Full 4-member demo cycle completed on-chain (circle #2, 1 GNOT/round):
  order melati → kancil → deployer → randu, 4 rounds PaidOut, status
  Completed, collateral returned, custody 0 (20,000,000 ugnot in =
  20,000,000 ugnot out). Render:
  https://onyx.testnets.gno.land/r/g1kc4zsnmkapq3x04up4m9ezh0ggyhflyeq6rp0h/ulatbulu:circle/2
  Full log with every tx: `DEMO-LOG.md` in the repo.
- Tests: `gno test ./ulatbulu/...` green 7/7 (happy cycle, order
  commitment, join validation/cancel, late covered by collateral,
  debt+expulsion, abuse rejected, Render).

## Tautan

- Repo (publik, MIT): https://github.com/yusufzmmz/ulat-bulu
- Realm live (Onyx): https://onyx.testnets.gno.land/r/g1kc4zsnmkapq3x04up4m9ezh0ggyhflyeq6rp0h/ulatbulu
- Demo circle #2 (Completed): https://onyx.testnets.gno.land/r/g1kc4zsnmkapq3x04up4m9ezh0ggyhflyeq6rp0h/ulatbulu:circle/2
- Demo video (249 detik (±4 menit, penjelasan detail sistem + diagram contoh), narasi Bahasa Indonesia + subtitle):
  https://github.com/yusufzmmz/ulat-bulu/releases/download/v1.0-demo/ulat-bulu-demo.mp4
  (halaman rilis: https://github.com/yusufzmmz/ulat-bulu/releases/tag/v1.0-demo)

## How to try it

1. Open the realm on Onyx (link above) — circle list and join
   instructions are rendered on-chain.
2. Create a circle: `CreateCircle(name, contribution, capacity,
   roundBlocks, saltHash)` with `saltHash = sha256(salt)` of your choice.
3. Members join: `Join(circleID)` + exactly 1x contribution as collateral.
4. Start: `Start(circleID, salt)` — the locked payout order becomes public.
5. Each round: `Pay(circleID)` exactly 1x contribution; payout is automatic.
6. Finish: `ClaimCollateral(circleID)` withdraws remaining collateral.

Locally: download `gno` v1.8.1, set `GNOROOT` to a gno v1.8.1 source
checkout, then run `gno test -v ./ulatbulu/...` from the repo root
(local `deps/` make the tests run offline).

Note on the demo video: narration is in Indonesian with burned-in
subtitles; the full English explanation is in the description above
and in the repo README.

## Honest notes

- Circle #1 was a first attempt whose salt was lost when the demo
  script died mid-run: status Open, 0 members, no funds locked.
  The completed cycle is circle #2.
- Testnet only, faucet ugnot; no real funds, no token of our own.
