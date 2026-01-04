# Kafka Template Application

A secure, containerized Kafka broker template pre-configured with KRaft to remove Zookeeper dependency, SASL/PLAIN authentication, and ACL-based authorization.

## Features

- **Protocol**: Kafka Raft (KRaft) mode (Controller + Broker).
- **Security**: SASL/PLAIN Authentication with JAAS configuration.
- **Authorization**: Standard Authorizer (ACLs). `User:ANONYMOUS` is restricted.
- **Dockerized**: Easy setup with `docker-compose`.
- **Port**: Exposed on port `9094` (to avoid conflicting with common `9092` usage).

## Prerequisites

- Docker & Docker Compose
- Python 3.10+ (for usage examples)
- Poetry (for dependency management)

## Quick Start

### 1. Start the Infrastructure

```bash
docker-compose up -d --wait
```

This starts a single-node Kafka cluster listening on `localhost:9094`.

### 2. Configuration

**Users** are defined in `config/kafka_server_jaas.conf`.

- `admin` / `admin-secret` (Super User) - Defined in static JAAS file.
- `user` / `password` (Standard User) - Defined via SCRAM (see Integration Tests).

**Ports**:

- `9094`: External access (SASL_PLAINTEXT).
- `9092`: Internal access (SASL_PLAINTEXT).
- `9093`: Internal Controller (PLAINTEXT, protected by network).

### 3. Running Examples

Initialize the environment:

```bash
poetry install
```

Run the demo application:

```bash
export PYTHONPATH=$PYTHONPATH:.
poetry run python examples/demo_usage.py
```

_Note: The demo app requires the topic `demo-topic` to be created or auto-creation enabled (default auto-create is enabled)._

## Architecture

```mermaid
graph TD
    Client[External Client] -->|SASL/PLAIN :9094| Proxy[Docker Port Mapped]
    Proxy -->|SASL/PLAIN :9092| Broker[Kafka Broker]
    Broker -->|PLAINTEXT :9093| Controller[Kafka Controller]

    subgraph Docker Container
    Broker
    Controller
    JAAS[JAAS Config File]
    end

    Broker -.-> JAAS
```

## Testing

Integration tests verify the end-to-end flow including Topic creation (Admin) and Pub/Sub (User).

```bash
export PYTHONPATH=$PYTHONPATH:.
poetry run pytest tests/test_integration.py
```

## Security Details

- **Inter-Broker Protocol**: PLAIN (Internal).
- **Client Protocol**: SASL_PLAINTEXT (SCRAM-SHA-256 or PLAIN mechanism).
- **Authorization**: `StandardAuthorizer`.
- **Super Users**: `admin` and `ANONYMOUS` (Required for internal Controller communication in this specific Docker setup).

### Managing Users (SCRAM)

Users are managed via the Kafka Admin API (or CLI `kafka-configs`).
See `tests/test_integration.py` for a programmatic example using Python.

### Managing ACLs

ACLs are managed via the Kafka Admin API (or CLI `kafka-acls`).
Permissions can be granted to specific Users for specific Topics.

## Troubleshooting

- **Authentication Failed**: Check `config/kafka_server_jaas.conf` permissions and content.
- **Connection Refused**: Ensure connecting to port `9094`.
- **Invalid Response (HTTP)**: You might be connecting to the wrong port (e.g., if you have another service on 9092). Use 9094.
