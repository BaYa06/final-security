import json, os, random, threading, time
import paho.mqtt.client as mqtt

HOST = os.getenv("BROKER_HOST", "mosquitto")
PORT = int(os.getenv("BROKER_PORT", "1883"))
N = int(os.getenv("N_SENSORS", "5"))
RATE = float(os.getenv("RATE_HZ", "1"))
CREDS_FILE = os.getenv("CREDS_FILE", "/run/creds/credentials.txt")
TLS = os.getenv("MQTT_TLS", "0") == "1"
CA_FILE = os.getenv("CA_FILE", "/run/certs/ca.crt")
CLIENT_CERTS = os.getenv("MQTT_CLIENT_CERTS", "0") == "1"
CLIENT_DIR = os.getenv("CLIENT_CERT_DIR", "/run/clients")

def password_for(user):
    """Look up this device's password in the mounted credentials file (user:password per line)."""
    try:
        with open(CREDS_FILE) as f:
            for line in f:
                u, _, p = line.strip().partition(":")
                if u == user:
                    return p
    except FileNotFoundError:
        pass
    return None

def make_client(cid):
    c = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id=cid)
    pw = password_for(cid)
    if pw:
        c.username_pw_set(cid, pw)   # username = device id
    if TLS:
        cert = f"{CLIENT_DIR}/{cid}.crt" if CLIENT_CERTS else None
        key = f"{CLIENT_DIR}/{cid}.key" if CLIENT_CERTS else None
        # verify the broker against our lab CA; in mtls also prove our own identity
        c.tls_set(ca_certs=CA_FILE, certfile=cert, keyfile=key)
    def on_connect(cl, userdata, flags, rc, props):
        print(f"[{cid}] connect: {rc}", flush=True)
    c.on_connect = on_connect
    while True:
        try:
            c.connect(HOST, PORT, keepalive=30)
            return c
        except OSError as e:
            print(f"[{cid}] broker not ready ({e}), retry in 2 s", flush=True)
            time.sleep(2)

def sensor(i):
    cid = f"sensor-{i:02d}"
    c = make_client(cid)
    c.loop_start()
    seq = 0
    while True:
        msg = {"sensor": cid, "seq": seq, "ts": time.time(),
               "temp": round(random.uniform(18, 28), 2),
               "hum": round(random.uniform(30, 60), 1)}
        c.publish(f"sensors/{cid}/telemetry", json.dumps(msg), qos=0)
        seq += 1
        time.sleep(1.0 / RATE)

def actuator():
    c = make_client("valve-01")
    def on_connect(cl, userdata, flags, rc, props):
        print(f"[valve-01] connect: {rc}", flush=True)
        if not rc.is_failure:
            cl.subscribe("actuators/valve-01/cmd")
            print("[valve-01] listening on actuators/valve-01/cmd", flush=True)
    def on_message(cl, userdata, m):
        cmd = m.payload.decode(errors="replace")
        print(f"[valve-01] command received: {cmd}", flush=True)
        cl.publish("actuators/valve-01/state", cmd, retain=True)
    c.on_connect = on_connect
    c.on_message = on_message
    c.loop_forever()

if __name__ == "__main__":
    for i in range(1, N + 1):
        threading.Thread(target=sensor, args=(i,), daemon=True).start()
    actuator()
