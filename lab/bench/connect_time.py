#!/usr/bin/env python3
"""Connect -> CONNACK time for one stage/run.
Writes one row to results/connect.csv (stage,run,connect_ms,notes)
and every connect to results/raw/connect_<stage>_run<N>.csv."""
import argparse, csv, os, statistics, sys, time
import paho.mqtt.client as mqtt

STAGES = ["baseline", "auth", "acl", "tls", "mtls", "limits"]

p = argparse.ArgumentParser()
p.add_argument("--stage", required=True, choices=STAGES)
p.add_argument("--run", required=True, type=int)
p.add_argument("--host", default="192.168.128.10")
p.add_argument("--port", type=int, default=1883)
p.add_argument("--user")
p.add_argument("--password")
p.add_argument("--cafile")
p.add_argument("--cert")
p.add_argument("--key")
p.add_argument("--n", type=int, default=50, help="measured connects")
p.add_argument("--warmup", type=int, default=5, help="first connects, not counted")
p.add_argument("--pause", type=float, default=0.2, help="seconds between connects")
p.add_argument("--timeout", type=float, default=5.0)
p.add_argument("--out", default="results/connect.csv")
p.add_argument("--notes", default="")
a = p.parse_args()

# refuse to write the same stage/run twice
if os.path.exists(a.out):
    with open(a.out, newline="") as f:
        for row in csv.DictReader(f):
            if row["stage"] == a.stage and row["run"] == str(a.run):
                sys.exit(f"{a.stage} run {a.run} already in {a.out}")

def one(i):
    """One fresh client: returns (sock_ms, connect_ms, rc)."""
    got = {}
    def on_connect(c, userdata, flags, rc, props):
        got["t"] = time.perf_counter()
        got["rc"] = rc
    c = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2,
                    client_id=f"bench-conn-{os.getpid()}-{i}")
    c.on_connect = on_connect
    if a.user:
        c.username_pw_set(a.user, a.password)
    if a.cafile:  # TLS; with cert/key it is mTLS
        c.tls_set(ca_certs=a.cafile, certfile=a.cert, keyfile=a.key)
    t0 = time.perf_counter()
    c.connect(a.host, a.port, keepalive=30)  # TCP (+ TLS handshake) + CONNECT sent
    t_sock = time.perf_counter()
    while "t" not in got and time.perf_counter() - t0 < a.timeout:
        c.loop(timeout=0.01)                 # read CONNACK
    c.disconnect()
    c.loop(timeout=0.05)
    sock_ms = (t_sock - t0) * 1000
    if "t" not in got:
        return sock_ms, None, "timeout"
    if got["rc"].is_failure:
        return sock_ms, None, str(got["rc"])
    return sock_ms, (got["t"] - t0) * 1000, str(got["rc"])

rows = []
for i in range(a.warmup + a.n):
    try:
        s, t, rc = one(i)
    except Exception as e:
        s, t, rc = None, None, f"error:{type(e).__name__}"
    rows.append((i, i < a.warmup, s, t, rc))
    time.sleep(a.pause)

measured = [r for r in rows if not r[1]]
ok = [r[3] for r in measured if r[3] is not None]
socks = [r[2] for r in measured if r[3] is not None]
failed = len(measured) - len(ok)
if len(ok) < 2:
    sys.exit(f"only {len(ok)} successful connects, last rc: {rows[-1][4]}")

raw_dir = os.path.join(os.path.dirname(a.out) or ".", "raw")
os.makedirs(raw_dir, exist_ok=True)
raw = os.path.join(raw_dir, f"connect_{a.stage}_run{a.run}.csv")
with open(raw, "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["i", "warmup", "sock_ms", "connect_ms", "rc"])
    for i, wu, s, t, rc in rows:
        w.writerow([i, int(wu),
                    "" if s is None else f"{s:.3f}",
                    "" if t is None else f"{t:.3f}", rc])

mean = statistics.mean(ok)
p95 = statistics.quantiles(ok, n=20)[18]
notes = (f"n={len(ok)};failed={failed};warmup={a.warmup};"
         f"p95_ms={p95:.3f};sock_ms={statistics.mean(socks):.3f}")
if a.notes:
    notes += ";" + a.notes
new = not os.path.exists(a.out)
with open(a.out, "a", newline="") as f:
    w = csv.writer(f)
    if new:
        w.writerow(["stage", "run", "connect_ms", "notes"])
    w.writerow([a.stage, a.run, f"{mean:.3f}", notes])
print(f"{a.stage} run {a.run}: connect_ms={mean:.3f} {notes} -> {raw}")
