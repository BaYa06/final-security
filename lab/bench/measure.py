#!/usr/bin/env python3
"""One measurement run: MQTT end-to-end latency + broker CPU -> results/results.csv"""
import argparse, csv, json, os, statistics, subprocess, threading, time, uuid
import paho.mqtt.client as mqtt
import psutil

STAGES = ["baseline", "auth", "acl", "tls", "mtls", "limits"]
p = argparse.ArgumentParser()
p.add_argument("--stage", required=True, choices=STAGES)
p.add_argument("--run", type=int, required=True)
p.add_argument("--host", default="192.168.128.10")
p.add_argument("--port", type=int, default=1883)
p.add_argument("--rate", type=float, default=10, help="probe messages per second")
p.add_argument("--duration", type=float, default=60, help="seconds")
p.add_argument("--qos", type=int, default=0)
p.add_argument("--user"); p.add_argument("--password")
p.add_argument("--cafile"); p.add_argument("--cert"); p.add_argument("--key")
p.add_argument("--container", default="mosquitto")
p.add_argument("--out", default="results/results.csv")
p.add_argument("--notes", default="")
p.add_argument("--warmup", type=int, default=10,
               help="first N messages excluded from latency stats (agreed with B)")
a = p.parse_args()

# refuse to write the same stage/run twice
if os.path.exists(a.out):
    with open(a.out, encoding="utf-8") as f:
        if any(r["stage"] == a.stage and r["run"] == str(a.run) for r in csv.DictReader(f)):
            raise SystemExit(f"{a.stage} run {a.run} already in {a.out}")

def make_client(cid):
    c = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id=cid)
    if a.user:
        c.username_pw_set(a.user, a.password)
    if a.cafile:
        c.tls_set(ca_certs=a.cafile, certfile=a.cert, keyfile=a.key)
    return c

topic = f"bench/probe/{uuid.uuid4().hex[:8]}"
latencies, lock = [], threading.Lock()
subscribed = threading.Event()

def on_message(c, userdata, m):
    now = time.time()
    sent_at = json.loads(m.payload)["ts"]
    with lock:
        latencies.append((now - sent_at) * 1000)

sub = make_client(f"bench-sub-{a.stage}-{a.run}")
sub.on_message = on_message
sub.on_subscribe = lambda c, u, mid, rc, props: subscribed.set()
sub.connect(a.host, a.port)
sub.loop_start()
sub.subscribe(topic, qos=a.qos)
if not subscribed.wait(5):
    raise SystemExit("subscribe failed: check credentials / ACL / TLS")

pub = make_client(f"bench-pub-{a.stage}-{a.run}")
pub.connect(a.host, a.port)
pub.loop_start()

# broker CPU: sample the mosquitto process once per second
pid = int(subprocess.check_output(["docker", "inspect", "-f", "{{.State.Pid}}", a.container]))
proc = psutil.Process(pid)
proc.cpu_percent(None)
cpu, stop = [], threading.Event()
def sample_cpu():
    while not stop.wait(1.0):
        cpu.append(proc.cpu_percent(None))
threading.Thread(target=sample_cpu, daemon=True).start()

sent, period = 0, 1.0 / a.rate
start = next_at = time.time()
while time.time() - start < a.duration:
    pub.publish(topic, json.dumps({"seq": sent, "ts": time.time()}), qos=a.qos)
    sent += 1
    next_at += period
    time.sleep(max(0.0, next_at - time.time()))
time.sleep(2)  # let in-flight messages arrive
stop.set()
for c in (pub, sub):
    c.loop_stop(); c.disconnect()

received = len(latencies)
stats = latencies[a.warmup:]  # warm-up excluded; raw file keeps everything
lat_mean = statistics.mean(stats) if stats else float("nan")
p95 = statistics.quantiles(stats, n=20)[18] if len(stats) >= 20 else float("nan")
cpu_mean = statistics.mean(cpu) if cpu else float("nan")
notes = f"sent={sent};lost={sent - received};p95_ms={p95:.2f};warmup={a.warmup}" + (f";{a.notes}" if a.notes else "")

os.makedirs(os.path.dirname(a.out), exist_ok=True)
new = not os.path.exists(a.out)
with open(a.out, "a", newline="", encoding="utf-8") as f:
    w = csv.writer(f, lineterminator="\n")
    if new:
        w.writerow(["stage", "run", "latency_ms", "cpu_percent", "notes"])
    w.writerow([a.stage, a.run, f"{lat_mean:.2f}", f"{cpu_mean:.2f}", notes])

# agreed format: results/raw/<stage>_run<N>.csv; other output files get their name as prefix
prefix = os.path.splitext(os.path.basename(a.out))[0]
raw_name = f"{a.stage}_run{a.run}.csv" if prefix == "results" else f"{prefix}_{a.stage}_run{a.run}.csv"
raw = os.path.join(os.path.dirname(a.out), "raw", raw_name)
os.makedirs(os.path.dirname(raw), exist_ok=True)
with open(raw, "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["latency_ms"])
    w.writerows([[f"{x:.3f}"] for x in latencies])

print(f"{a.stage} run {a.run}: latency {lat_mean:.2f} ms (p95 {p95:.2f}), "
      f"cpu {cpu_mean:.2f} %, sent {sent}, lost {sent - received}")
