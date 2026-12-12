# Lab versions (recorded 2026-12-06)
- Host: macOS, UTM 4.7.5 (118), Apple Silicon (arm64)
- Broker VM OS: Ubuntu 24.04.5 LTS, kernel 6.8.0-155-generic
- Docker: Docker version 29.10.1, build c48360f
- Docker Compose: 5.8.1
- Mosquitto broker (container): mosquitto 2.1.4, image eclipse-mosquitto@sha256:fa12172a051310efe5bcb7a6a11b77bd5faacb82cbacd7742aa758bf024fd8e4
- mosquitto-clients (host): 2.0.18-1build3
- Sensor simulator: python:3.12-slim, paho-mqtt 2.1.0

## Broker rebuild (2026-12-12)
The broker VM disk was overwritten by an accidental Ubuntu reinstall; the broker was rebuilt from the repository following lab/README.md (clean-machine test).
- Ubuntu 24.04.5 LTS, kernel 7.0.0-44-generic (aarch64); Docker Engine 29.10.2, Compose v5.8.1; Mosquitto image unchanged (same digest).
- New secrets: new credentials, CA, server and client certificates (operator keeps the deliberately weak password).
- All measurements in results/ were taken on 2026-12-06 on the previous build (Docker 29.10.1) and were not re-run.
