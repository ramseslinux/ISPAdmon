# ISP Management Stack

Sistema de gestión y automatización para un ISP construido con Docker, FastAPI,
PostgreSQL, Redis, MikroTik CHR, Telegram y Prometheus.

## Arquitectura

```text
                         INTERNET
                            │
                            ▼
                    ┌───────────────┐
                    │  MikroTik CHR │
                    │    ISP-CORE   │
                    └───────┬───────┘
                            │
                 ┌──────────┴──────────┐
                 │                     │
                 ▼                     ▼
          CLIENTES / HOTSPOT       SERVERS
           10.66.7.0/24          10.66.20.0/24
                                      │
                                      ▼
                              ┌───────────────┐
                              │    APP-ISP    │
                              │ 10.66.20.10   │
                              └───────┬───────┘
                                      │
                    ┌─────────────────┼─────────────────┐
                    │                 │                 │
                    ▼                 ▼                 ▼
                FastAPI          PostgreSQL           Redis
                    │
                    ├──────────────► MikroTik API
                    │
                    ▼
              Telegram Bot

                 Prometheus
                    │
                    ├── Node Exporter
                    ├── Blackbox Exporter
                    └── SNMP Exporter

