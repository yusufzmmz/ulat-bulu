#!/usr/bin/env python3
"""Demo satu siklus penuh arisan ulat bulu on-chain di Onyx (onyx-1).

4 anggota (deployer/penyelenggara + 3 wallet demo hewan/tumbuhan),
setoran 1 GNOT/ronde, jaminan 1 GNOT, 4 ronde, payout otomatis,
klaim jaminan. Menulis DEMO-LOG.md. Tanpa rahasia di file ini:
password dibaca dari keys-private/ (mode 600, di luar repo).

gnokey tidak menembus proxy egress VM langsung, jadi skrip menyalakan
forwarder HTTP lokal sementara yang meneruskan JSON-RPC ke RPC resmi
Onyx lewat proxy lingkungan, lalu mematikannya di akhir.
"""
import base64
import hashlib
import json
import os
import re
import secrets
import subprocess
import sys
import threading
import time
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]          # ~/workspace/gnome-tavern
PROJ = ROOT / "ulat-bulu"
GNOKEY = Path(os.environ.get("GNOKEY_BIN", ROOT / "tools" / "gnokey"))
KEYBASE_HOME = ROOT / "keys-private" / "keybase"
DEPLOYER = "ulatbulu-deployer"
DEPLOYER_ADDR = "g1kc4zsnmkapq3x04up4m9ezh0ggyhflyeq6rp0h"
REALM = f"gno.land/r/{DEPLOYER_ADDR}/ulatbulu"
RPC = "https://rpc.onyx.testnets.gno.land"
EXPLORER = "https://onyx.testnets.gno.land"
CHAINID = "onyx-1"
CONTRIBUTION = 1_000_000        # 1 GNOT dalam ugnot
FUND = 10_000_000               # 10 GNOT per wallet demo
ROUND_BLOCKS = 100_000
DEMO_KEYS = ["demo-kancil", "demo-melati", "demo-randu"]  # hewan/tumbuhan
CIRCLE_NAME = "Demo Arisan Ulat Bulu"

log_lines = []
txs = []  # (label, hash)
STATE_FILE = ROOT / "keys-private" / "demo-state.json"
STATE = {"salt": None, "circle_id": None, "done": [], "txs": []}


def save_state():
    STATE_FILE.write_text(json.dumps(STATE))
    os.chmod(STATE_FILE, 0o600)


def load_state():
    if STATE_FILE.exists():
        STATE.update(json.loads(STATE_FILE.read_text()))
        txs.extend(tuple(t) for t in STATE["txs"])


def say(s=""):
    print(s, flush=True)
    log_lines.append(s)


# ---------- RPC langsung (lewat proxy lingkungan) ----------
def rpc_query(path, data):
    import urllib.parse
    q = urllib.parse.urlencode({"path": f'"{path}"',
                                "data": "0x" + data.encode().hex()})
    url = RPC + "/abci_query?" + q
    last = None
    for attempt in range(25):
        try:
            with urllib.request.urlopen(url, timeout=5) as r:
                resp = json.load(r)["result"]["response"]["ResponseBase"]
        except Exception as e:  # RPC/proxy sering memutus/hang sesaat
            last = e
            time.sleep(1)
            continue
        if resp["Error"]:
            # Pool RPC memuat node tertinggal ribuan blok: package realm
            # "tidak ditemukan" di node basi. Ulang sampai kena node segar.
            if "package not found" in resp["Log"] or "InvalidPkgPath" in resp["Log"]:
                last = RuntimeError(resp["Log"][:200])
                time.sleep(1)
                continue
            raise RuntimeError(f"query {path} error: {resp['Log'][:300]}")
        return base64.b64decode(resp["Data"]).decode() if resp["Data"] else ""
    raise last


def balance(addr, reads=1):
    # Node RPC kadang membalas state basi; bacaan akhir ambil maks dari 3.
    vals = []
    for _ in range(reads):
        out = rpc_query(f"bank/balances/{addr}", "")
        m = re.search(r"(\d+)ugnot", out)
        vals.append(int(m.group(1)) if m else 0)
    return max(vals)


def render(path=""):
    return rpc_query("vm/qrender", f"{REALM}:{path}")


# ---------- forwarder lokal untuk gnokey ----------
class Forwarder(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _fwd(self):
        body = self.rfile.read(int(self.headers.get("Content-Length") or 0))
        url = RPC + self.path
        req = urllib.request.Request(url, data=body or None, method=self.command,
                                     headers={"Content-Type": "application/json"})
        data, code = b"", 502
        # Broadcast tidak boleh di-retry (tx sama -> "already exists in cache"
        # dan respons aslinya hilang): sekali coba, timeout panjang.
        is_broadcast = b"broadcast" in body
        attempts = 1 if is_broadcast else 10
        for attempt in range(attempts):
            try:
                with urllib.request.urlopen(req, timeout=90 if is_broadcast else 20) as r:
                    data, code = r.read(), r.status
                break
            except urllib.error.HTTPError as e:
                data, code = e.read(), e.code
                break
            except Exception:
                time.sleep(2 * (attempt + 1))
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    do_GET = _fwd
    do_POST = _fwd


# ---------- gnokey ----------
class Keys:
    def __init__(self, remote):
        self.remote = remote
        self.pw_file = ROOT / "keys-private" / "demo-passwords.json"
        self.passwords = {}
        if self.pw_file.exists():
            self.passwords = json.loads(self.pw_file.read_text())
        self.passwords[DEPLOYER] = (ROOT / "keys-private" / "wallet-password.txt").read_text().strip()

    def save_passwords(self):
        data = {k: v for k, v in self.passwords.items() if k != DEPLOYER}
        self.pw_file.write_text(json.dumps(data))
        os.chmod(self.pw_file, 0o600)

    def run(self, args, password=None, timeout=180):
        cmd = [str(GNOKEY), "-home", str(KEYBASE_HOME), "-remote", self.remote,
               "-insecure-password-stdin"] + args
        inp = (password + "\n") if password else ""
        p = subprocess.run(cmd, input=inp, capture_output=True, text=True, timeout=timeout)
        return p.returncode, (p.stdout or "") + (p.stderr or "")

    def list_addrs(self):
        rc, out = self.run(["list"])
        addrs = {}
        for m in re.finditer(r"([\w-]+) \(local\) - addr: (g1\w+)", out):
            addrs[m.group(1)] = m.group(2)
        return addrs

    def ensure_demo_keys(self):
        addrs = self.list_addrs()
        for name in DEMO_KEYS:
            if name in addrs:
                continue
            pw = secrets.token_urlsafe(24)
            # add meminta passphrase dua kali lewat stdin
            cmd = [str(GNOKEY), "-home", str(KEYBASE_HOME), "-remote", self.remote,
                   "-insecure-password-stdin", "add", "-nobackup", name]
            p = subprocess.run(cmd, input=f"{pw}\n{pw}\n", capture_output=True, text=True, timeout=60)
            if p.returncode != 0:
                raise RuntimeError(f"gnokey add {name} gagal: {(p.stdout+p.stderr)[-500:]}")
            self.passwords[name] = pw
            self.save_passwords()
            say(f"- Wallet demo dibuat: `{name}`")
        addrs = self.list_addrs()
        for name in DEMO_KEYS:
            if name not in addrs:
                raise RuntimeError(f"wallet {name} tidak ada di keybase sesudah add")
        return addrs

    def tx(self, label, args, key):
        for attempt in range(12):
            rc, out = self.run(args, password=self.passwords[key])
            # Error pra-broadcast (query akun/simulasi kena proxy/RPC flaky):
            # tx belum terkirim, aman diulang. Error broadcast tidak diulang.
            if rc != 0 and "broadcastTxCommit" not in out and "broadcast_tx" not in out and (
                    "abci_query" in out or "unmarshal" in out or "simulate" in out
                    or "context deadline" in out or "package not found" in out
                    or "InvalidPkgPath" in out):
                say(f"- {label}: percobaan {attempt+1} gagal pra-broadcast, ulang…")
                time.sleep(3)
                continue
            break
        m = re.search(r"TX HASH:\s*(\S+)", out)
        h = None
        if m:
            raw = m.group(1)
            try:
                h = raw.lower() if re.fullmatch(r"[0-9A-Fa-f]{64}", raw) \
                    else base64.b64decode(raw).hex()
            except Exception:
                h = None
        if rc != 0 or not h:
            raise RuntimeError(f"{label} GAGAL rc={rc} 502-hash-tak-terbaca:\n{out[-1500:]}")
        txs.append((label, h))
        STATE["done"].append(label)
        STATE["txs"].append([label, h])
        save_state()
        say(f"- {label}: tx [`{h[:16]}…`]({EXPLORER}/tx/{h})")
        time.sleep(2)
        return h

    GAS = ["-gas-fee", "100000ugnot", "-gas-wanted", "20000000"]

    def send(self, label, key, to, amount):
        return self.tx(label, ["maketx", "send", "-chainid", CHAINID] + self.GAS +
                       ["-to", to, "-send", f"{amount}ugnot", key], key)

    def call(self, label, key, func, args=(), send=0):
        a = ["maketx", "call", "-chainid", CHAINID] + self.GAS + ["-pkgpath", REALM,
             "-func", func, "-max-deposit", "20000000ugnot"]
        for v in args:
            a += ["-args", str(v)]
        if send:
            a += ["-send", f"{send}ugnot"]
        a.append(key)
        return self.tx(label, a, key)


def main():
    server = ThreadingHTTPServer(("127.0.0.1", 0), Forwarder)
    port = server.server_address[1]
    threading.Thread(target=server.serve_forever, daemon=True).start()
    remote = f"http://127.0.0.1:{port}"
    try:
        run(remote)
    finally:
        server.shutdown()


def ensure_step(label, do, verify_pattern, circle_id):
    """Jalankan langkah; bila broadcast 502 tapi tx mendarat, buktikan dari
    Render detail lalu tandai selesai (hash tidak terbaca, dicatat apa adanya)."""
    if label in STATE["done"]:
        return
    try:
        if re.search(verify_pattern, render(f"circle/{circle_id}")):
            STATE["done"].append(label); save_state()
            say(f"- {label}: sudah terbukti di Render, lewati ✔")
            return
    except Exception:
        pass
    for cycle in range(5):
        try:
            do()
            return
        except RuntimeError as e:
            if "502" not in str(e) and "already exists" not in str(e):
                raise
            say(f"- {label}: broadcast 502, verifikasi on-chain…")
            for _ in range(12):
                time.sleep(4)
                try:
                    if re.search(verify_pattern, render(f"circle/{circle_id}")):
                        STATE["done"].append(label)
                        save_state()
                        say(f"- {label}: terbukti mendarat di Render ✔ (hash tx tidak terbaca dari respons 502)")
                        return
                except Exception:
                    pass
            say(f"- {label}: belum terbukti mendarat, coba lagi…")
    raise RuntimeError(f"{label} gagal sesudah 5 siklus")


def run(remote):
    load_state()
    keys = Keys(remote)
    say("# Demo log — satu siklus penuh arisan ulat bulu di Onyx")
    say()
    say(f"- Realm: [{REALM}]({EXPLORER}/r/{DEPLOYER_ADDR}/ulatbulu)")
    say(f"- Chain: `{CHAINID}`, setoran {CONTRIBUTION} ugnot (1 GNOT)/ronde, "
        f"jaminan {CONTRIBUTION} ugnot, kapasitas 4, ronde {ROUND_BLOCKS} blok")
    say(f"- Saldo proyek awal: {balance(DEPLOYER_ADDR)} ugnot")
    say()
    say("## Wallet demo")
    addrs = keys.ensure_demo_keys()
    members = [DEPLOYER] + DEMO_KEYS
    for name in members:
        say(f"- `{name}`: `{addrs[name]}` saldo {balance(addrs[name])} ugnot")
    say()
    say("## Pendanaan wallet demo (testnet, dari saldo proyek)")
    for name in DEMO_KEYS:
        if balance(addrs[name]) < FUND:
            keys.send(f"Danai {name} {FUND} ugnot", DEPLOYER, addrs[name], FUND)
        else:
            say(f"- {name} sudah cukup saldo, lewati pendanaan")
    for name in DEMO_KEYS:
        b = balance(addrs[name])
        say(f"- Saldo {name} sesudah danai: {b} ugnot")
        assert b >= FUND, f"saldo {name} kurang: {b}"

    if not STATE["salt"]:
        STATE["salt"] = "ulatbulu-demo-" + secrets.token_hex(8)
        save_state()
    salt = STATE["salt"]
    salt_hash = hashlib.sha256(salt.encode()).hexdigest()
    say()
    say("## Buat lingkaran (komitmen urutan dikunci sebelum anggota gabung)")
    say(f"- saltHash (sha256(salt)): `{salt_hash}` — salt dirahasiakan sampai Start")
    if STATE["circle_id"]:
        circle_id = STATE["circle_id"]
        say(f"- Lingkaran sudah dibuat pada run sebelumnya, lanjut resume")
    else:
        keys.call("CreateCircle", DEPLOYER, "CreateCircle",
                  [CIRCLE_NAME, CONTRIBUTION, 4, ROUND_BLOCKS, salt_hash])
        ids = [int(x) for x in re.findall(r"circle/(\d+)", render())]
        circle_id = max(ids)
        STATE["circle_id"] = circle_id
        save_state()
    say(f"- Circle ID: **{circle_id}** — Render: {EXPLORER}/r/{DEPLOYER_ADDR}/ulatbulu/circle/{circle_id}")

    say()
    say("## Gabung + jaminan 1× setoran")
    for name in members:
        ensure_step(f"Join {name}",
                    lambda n=name: keys.call(f"Join {n}", n, "Join", [circle_id], send=CONTRIBUTION),
                    re.escape(addrs[name]) + r" joined", circle_id)

    say()
    say("## Start (reveal salt, urutan terkunci)")
    ensure_step("Start",
                lambda: keys.call("Start", DEPLOYER, "Start", [circle_id, salt]),
                r"Status: \*\*(Active|Completed)\*\*", circle_id)
    detail = render(f"circle/{circle_id}")
    sec = detail.split("## Payout order (locked)")[-1].split("##")[0]
    order = re.findall(r"^\d+\. `(g1\w+)`", sec, re.M)
    name_of = {v: k for k, v in addrs.items()}
    say(f"- Urutan penerima: " + " → ".join(f"`{name_of.get(a, a)}`" for a in order))
    # verifikasi derivasi urutan di luar realm
    expect = sorted((addrs[n] for n in members),
                    key=lambda a: hashlib.sha256((salt + a).encode()).hexdigest())
    assert order == expect, f"urutan on-chain {order} != hitungan ulang {expect}"
    say("- Urutan cocok dengan hitungan ulang sha256(salt‖alamat) di luar realm ✔")

    for rnd in range(1, 5):
        recipient = order[rnd - 1]
        before = balance(recipient)
        say()
        say(f"## Ronde {rnd} — penerima `{name_of.get(recipient, recipient)}`")
        for name in members:
            ensure_step(f"Pay ronde {rnd} {name}",
                        lambda n=name: keys.call(f"Pay ronde {rnd} {n}", n, "Pay", [circle_id], send=CONTRIBUTION),
                        rf"round {rnd}: " + re.escape(addrs[name]) + r" contributed", circle_id)
        after = balance(recipient)
        say(f"- Saldo penerima {before} → {after} ugnot (pot {4*CONTRIBUTION} ugnot payout otomatis "
            f"pada setoran pelengkap; selisih bersih termasuk setoran+gas penerima sendiri)")
        d = render(f"circle/{circle_id}")
        assert re.search(rf"\| {rnd} \|.*PaidOut", d), f"ronde {rnd} belum PaidOut di Render"
        say(f"- Render: ronde {rnd} **PaidOut** ✔")

    say()
    say("## Klaim jaminan")
    for name in members:
        ensure_step(f"ClaimCollateral {name}",
                    lambda n=name: keys.call(f"ClaimCollateral {n}", n, "ClaimCollateral", [circle_id]),
                    r"collateral claim \d+ugnot by " + re.escape(addrs[name]), circle_id)

    detail = render(f"circle/{circle_id}")
    say()
    say("## Verifikasi akhir")
    say(f"- Render lingkaran: {EXPLORER}/r/{DEPLOYER_ADDR}/ulatbulu/circle/{circle_id}")
    m = re.search(r"Status: \*\*(\w+)\*\*", detail)
    say(f"- Status lingkaran: **{m.group(1) if m else '?'}**")
    assert m and m.group(1) == "Completed", "lingkaran belum Completed"
    m = re.search(r"Custody: (\d+)ugnot held.*?, (\d+)ugnot in / (\d+)ugnot out", detail)
    if m:
        held, tin, tout = map(int, m.groups())
        say(f"- Custody: {held} ugnot tertahan, TotalIn {tin}, TotalOut {tout} "
            f"(TotalOut ≤ TotalIn: {tout <= tin}, selisih = tertahan: {tin - tout == held})")
        assert tout <= tin and tin - tout == held
    payouts = detail.count("payout")
    say(f"- Baris ledger menyebut payout: {payouts} (detail penuh di Render)")
    for name in members:
        say(f"- Saldo akhir `{name}` (`{addrs[name]}`): {balance(addrs[name], reads=3)} ugnot")
    say(f"- Saldo proyek akhir: {balance(DEPLOYER_ADDR, reads=3)} ugnot")
    say()
    say("## Semua tx")
    for label, h in txs:
        say(f"- {label}: [{h}]({EXPLORER}/tx/{h})")
    say()
    say("## Render detail lingkaran (salinan saat verifikasi)")
    say()
    say("```markdown")
    say(detail.strip())
    say("```")

    (PROJ / "DEMO-LOG.md").write_text("\n".join(log_lines) + "\n")
    print(f"\nDEMO-LOG.md tertulis, circle {circle_id}, {len(txs)} tx.")


if __name__ == "__main__":
    main()
