# planta-ot

Simulated renewable energy plant with industrial (OT) protocols and a security-first design, built as a hands-on lab for SCADA and OT cybersecurity.

## Goal

Reproduce, on a single laptop, the data flow of a real renewable plant (field devices, control, SCADA, DMZ and corporate network) and then secure it following **IEC 62443** (zones and conduits, risk assessment, security requirements).

## Architecture (target)

```mermaid
flowchart LR
    SIM["Plant simulator<br/>(Python)"] -->|Modbus TCP| GW["Gateway"]
    GW -->|MQTT| BROKER["MQTT broker<br/>(Mosquitto)"]
    SIM -->|OPC UA| OPC["OPC UA server"]
    BROKER --> DB[("Time-series<br/>database")]
    DB --> GRAF["Grafana<br/>dashboards and alerts"]
    FW{{"Virtual firewall<br/>zones and conduits"}} -.- BROKER
```

## Status

- [x] Linux VM (Ubuntu Server) with Docker and Git
- [x] MQTT broker (Mosquitto) running with Docker Compose
- [ ] Python plant simulator (solar: power, irradiance, temperature)
- [ ] Modbus TCP and OPC UA servers
- [ ] Time-series database and Grafana dashboards
- [ ] DNP3 outstation
- [ ] Segmented OT network and firewall
- [ ] IEC 62443 risk assessment and documentation

## Run it

```bash
cd infra
docker compose up -d
```

## Tech stack

Ubuntu Server, Docker Compose, Mosquitto (MQTT), Python. More to come as the project grows.

## Security note

The MQTT broker currently allows anonymous connections because this is a local lab. Authentication and TLS are planned for the security phase.
