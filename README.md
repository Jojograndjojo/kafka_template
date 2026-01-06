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

### 1. Setup Environment

Create a `.env` file with necessary secrets:

```bash
cp .env.example .env
# Edit .env and set BOOTSTRAP_SERVERS, SASL_USERNAME, SASL_PASSWORD, etc.
```

Install dependencies:

```bash
poetry install
```

### 2. Start Infrastructure

Start the Kafka cluster in Docker:

```bash
docker-compose up -d --wait
```

### 3. Bootstrap Cluster (Topics & Users)

Provision the cluster with topics and SCRAM users defined in `config.yml`:

```bash
export PYTHONPATH=$PYTHONPATH:.
poetry run python bootstrap/main.py --config config.yml
```

### 4. Run Demo

Verify the setup by running the demo producer/consumer:

```bash
poetry run python examples/demo_usage.py
```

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

- **Invalid Response (HTTP)**: You might be connecting to the wrong port (e.g., if you have another service on 9092). Use 9094.

## Bootstrapping

The project includes a Python-based bootstrap service to provision the Kafka cluster with topics, users (SCRAM-SHA-256), and ACLs in a declarative way.

### Usage

Run the bootstrap script using `poetry`:

```bash
export PYTHONPATH=$PYTHONPATH:.
poetry run python bootstrap/main.py --config config.yml
```

### Arguments

- `--config`: Path to the YAML configuration file (default: `config.yml`).

### Configuration (`config.yml`)

The bootstrap logic uses a declarative YAML file to define the desired state. It is idempotent, meaning you can run it multiple times without errors (existing resources are skipped).

**Structure:**

- **genesis_root**: Connection details for the initial "Super User" (usually `admin`) used to execute the bootstrapping commands.
- **admin**: Definition for a secondary admin user to be created (optional, but good practice).
- **topics**: List of topics to create (partitions, replication).
- **users**: List of service users to create with SCRAM credentials and their specific ACLs (Topic permissions).

**Example:**

```yaml
genesis_root:
  bootstrap.servers: "localhost:9094"
  security.protocol: SASL_PLAINTEXT
  sasl.mechanism: PLAIN
  sasl.username: admin
  sasl.password: ${ADMIN_PASSWORD}

admin:
  bootstrap.servers: "localhost:9094"
  security.protocol: SASL_PLAINTEXT
  sasl.mechanism: SCRAM-SHA-256
  sasl.username: admin
  sasl.password: ${ADMIN_PASSWORD}

topics:
  - name: my-topic
    num_partitions: 3
    replication_factor: 1

users:
  - name: my-app-user
    password: "${MY_APP_PASSWORD}" # Supports env vars
    topics:
      - name: my-topic
        permissions:
          - operation: WRITE
            permission_type: ALLOW
```
