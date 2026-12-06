# Measurement setup (identical for every stage)
- Broker VM: 4 vCPU, 3.8Gi RAM, Ubuntu 24.04.5, Mosquitto 2.1.4 in Docker
- Background load: 5 simulated sensors, 1 msg/s each, QoS 0, JSON ~110 bytes
- Probe: 10 msg/s, QoS 0, 60 s per run, JSON ~40 bytes, on its own topic
- Probe publisher and subscriber run on the broker VM and connect via 192.168.128.10
  (same clock, so no time sync needed); latency = receive time - send time
- Broker CPU: psutil cpu_percent of the mosquitto process, sampled every 1 s, averaged per run
- Runs: 3 per stage, 10 s pause between runs
- Script: lab/bench/measure.py (first 10 messages per run excluded from latency_ms, raw keeps all)
