#!/usr/bin/env python3
"""Rate-capped MQTT publish flood for the P13 lab (scope: <=2000 msg/s, <=60 s)."""
import argparse, time
import paho.mqtt.client as mqtt

MAX_RATE, MAX_DURATION = 2000, 60          # limits from the approved scope
p = argparse.ArgumentParser()
p.add_argument("--host", default="192.168.128.10")
p.add_argument("--port", type=int, default=1883)
p.add_argument("--rate", type=int, required=True, help="messages per second")
p.add_argument("--duration", type=int, default=45, help="seconds")
p.add_argument("--size", type=int, default=100, help="payload bytes")
p.add_argument("--topic", default="flood/test")
p.add_argument("--user"); p.add_argument("--password")
p.add_argument("--cafile"); p.add_argument("--cert"); p.add_argument("--key")
a = p.parse_args()

if a.host != "192.168.128.10":
    raise SystemExit("target outside approved scope")
if a.rate > MAX_RATE or a.duration > MAX_DURATION:
    raise SystemExit(f"exceeds approved scope ({MAX_RATE} msg/s, {MAX_DURATION} s)")

c = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id=f"flood-{a.rate}")
if a.user:
    c.username_pw_set(a.user, a.password)
if a.cafile:
    c.tls_set(ca_certs=a.cafile, certfile=a.cert, keyfile=a.key)
c.connect(a.host, a.port)
c.loop_start()

payload = b"x" * a.size
sent = failed = 0
period = 1.0 / a.rate
start = next_at = time.time()
while time.time() - start < a.duration:
    if c.publish(a.topic, payload, qos=0).rc != mqtt.MQTT_ERR_SUCCESS:
        failed += 1
    sent += 1
    next_at += period
    delay = next_at - time.time()
    if delay > 0:
        time.sleep(delay)
elapsed = time.time() - start
c.loop_stop(); c.disconnect()
print(f"target {a.rate} msg/s: sent {sent} in {elapsed:.1f} s "
      f"= {sent/elapsed:.0f} msg/s achieved, failed {failed}")
