# Microservices Quality Engineering

A production-oriented, Python-based microservices quality engineering project focusing on consumer-driven contract testing, asynchronous message verification and performance engineering.

The project uses an e-commerce domain to demonstrate independently developed microservices, secure inter-service communication, relational database transactions, contract compatibility and performance testing.

## 1. Project Objectives

- Consumer-driven contract testing using Pact.
- HTTP and asynchronous message contract verification.
- Contract publication, provider verification and compatibility gates using Pact Broker.
- Performance engineering using Locust.
- Independently deployable microservices using FastAPI.
- Authentication, authorization and secure service-to-service communication.
- Database transaction management and concurrency control.
- Secure, containerized infrastructure on Microsoft Azure (future phase).
- Automated CI/CD pipelines and quality gates (future phase).
- Centralized logging, monitoring and distributed tracing (future phase).

## 2. Project Status

**Under active development — HTTP microservices and contract testing milestone completed.**

| Component | Status |
|---|---|
| Product Service | Implemented and verified |
| Inventory Service | Implemented and verified |
| Order Service | Implemented and verified |
| Payment Service | Planned |
| PostgreSQL database isolation | Implemented |
| Alembic database migrations | Implemented |
| JWT authentication and authorization | Implemented and verified for covered scenarios |
| Synchronous service integration | Implemented and verified |
| Pact HTTP consumer contracts | 10 passed |
| Pact HTTP provider interactions | 10 passed |
| Pact Broker integration | Implemented and verified |
| Combined compatibility gate | Passed |
| Kafka asynchronous communication | Planned |
| Pact message contracts | Planned |
| Locust performance engineering | Planned |
| Azure infrastructure and CI/CD | Future phase |
| Full observability | Future phase |

## 3. Technology Stack

| Category | Technology |
|---|---|
| Programming language | Python 3.13 |
| API framework | FastAPI |
| ASGI server | Uvicorn |
| Data validation | Pydantic |
| Configuration management | Pydantic Settings |
| Relational database | PostgreSQL 17 |
| ORM | SQLAlchemy |
| Database driver | Psycopg |
| Database migrations | Alembic |
| HTTP communication | HTTPX |
| Authentication | PyJWT, RSA, RS256 |
| Test framework | pytest, pytest-asyncio |
| Contract testing | Pact Python |
| Contract management | Pact Broker |
| Dependency management | uv |
| Local supporting infrastructure | Docker Compose |
| Version control | Git and GitHub |
| Event streaming | Apache Kafka — planned |
| Performance testing | Locust — planned |
| Cloud infrastructure | Microsoft Azure — future phase |

## 4. Microservices Architecture

### Current synchronous architecture

```mermaid
flowchart TD
    Customer["Customer / API Client"]
    Order["Order Service"]
    Product["Product Service"]
    Inventory["Inventory Service"]

    OrderDB[("order_db")]
    ProductDB[("product_db")]
    InventoryDB[("inventory_db")]

    Customer -->|"Customer JWT"| Order
    Order -->|"HTTP + Service JWT"| Product
    Order -->|"HTTP + Service JWT"| Inventory

    Order --> OrderDB
    Product --> ProductDB
    Inventory --> InventoryDB
```

Each implemented microservice owns its application logic, dependencies, database schema, migrations and database credentials.

Services communicate through defined API contracts rather than directly accessing another service's database.

### Planned asynchronous architecture

Payment Service will be introduced through Kafka-based asynchronous communication.

The planned workflow includes order creation events, payment processing, payment outcome events and subsequent order and inventory status transitions.

This asynchronous workflow has not yet been implemented.

## 5. Microservice Responsibilities

### 5.1 Product Service

Responsible for product information and authoritative pricing.

Implemented capabilities:

- Product creation.
- Individual product retrieval.
- Batch product retrieval.
- Product availability status.
- Duplicate product validation.
- Missing product handling.
- Batch request validation.
- JWT authentication and scope-based authorization.

| Method | Endpoint |
|---|---|
| POST | `/api/v1/products` |
| GET | `/api/v1/products/{product_id}` |
| POST | `/api/v1/products/batch` |
| GET | `/health` |

### 5.2 Inventory Service

Responsible for stock availability and reservation management.

Implemented capabilities:

- Inventory creation and retrieval.
- Multi-product stock reservation.
- Atomic, all-or-nothing reservation behavior.
- Insufficient stock handling.
- PostgreSQL row-level locking.
- Concurrent reservation control.
- Reservation release.
- Idempotent release behavior.
- JWT authentication and scope-based authorization.

| Method | Endpoint |
|---|---|
| POST | `/api/v1/inventory` |
| GET | `/api/v1/inventory/{product_id}` |
| POST | `/api/v1/inventory/reservations` |
| POST | `/api/v1/inventory/reservations/{reservation_id}/release` |
| GET | `/health` |

### 5.3 Order Service

Responsible for order creation and orchestration across Product and Inventory Services.

Implemented capabilities:

- Customer-authenticated order creation.
- Batch retrieval of authoritative product information.
- Product activity and currency validation.
- Order amount calculation.
- Inventory reservation.
- Order and order item persistence.
- Historical product name and price snapshots.
- Customer-specific order retrieval.
- Service-to-service authentication.
- Best-effort compensating transactions for failures before order commit.

| Method | Endpoint |
|---|---|
| POST | `/api/v1/orders` |
| GET | `/api/v1/orders/{order_id}` |
| GET | `/health` |

New orders are created with the `PENDING_PAYMENT` status. Payment-driven lifecycle transitions are planned.

### 5.4 Payment Service

Planned responsibilities:

- Consume order creation events.
- Simulate payment processing.
- Publish payment outcome events.
- Support asynchronous message contract verification.

Payment Service is not yet implemented. Integration with a real payment gateway is outside the current scope.

## 6. Database Architecture

The local environment uses a shared PostgreSQL instance with separate logical databases and database credentials for each service and environment.

| Service | Local database | Test database |
|---|---|---|
| Product | `product_db` | `product_test_db` |
| Inventory | `inventory_db` | `inventory_test_db` |
| Order | `order_db` | `order_test_db` |

Pact Broker uses a separate database.

### Implemented database practices

- Service-specific database ownership.
- Separate local and test databases.
- Restricted database connectivity.
- SQLAlchemy connection pooling.
- Repository and service layer separation.
- Alembic schema migrations.
- Primary keys, foreign keys, unique constraints and check constraints.
- Transaction commit and rollback.
- PostgreSQL row-level locking for inventory reservations.
- Logical references across independently owned databases.
- Controlled schema evolution and data backfill.

### Database tables

| Service | Tables |
|---|---|
| Product | `products` |
| Inventory | `inventory`, `reservations`, `reservation_items` |
| Order | `orders`, `order_items` |

## 7. Authentication and Authorization

The current implementation uses locally issued JWT access tokens signed with RSA using the RS256 algorithm.

Microservices validate tokens using the public key. The private signing key is used by a local testing utility and is not required by the service authentication modules.

### Supported security controls

- JWT signature validation.
- Issuer and audience validation.
- Token expiration validation.
- Mandatory claim validation.
- Role-based authorization.
- Scope-based authorization.
- Customer ownership validation.
- Protection against unauthorized order access.
- Dedicated service-to-service identity.

### Authorization policy

| Operation | Role | Required scope |
|---|---|---|
| Create order | customer | `orders:create` |
| Retrieve own order | customer | `orders:read` |
| Create product | admin | `products:create` |
| Retrieve products | service | `products:read` |
| Create inventory | admin | `inventory:create` |
| Retrieve inventory | service | `inventory:read` |
| Reserve stock | service | `inventory:reserve` |
| Release stock | service | `inventory:release` |

### Verified security scenarios

- Missing token — HTTP 401.
- Expired token — HTTP 401.
- Incorrect role — HTTP 403.
- Missing required scope — HTTP 403.
- Access to another customer's order — HTTP 404.
- Authorized order retrieval — HTTP 200.
- Authenticated three-service order creation — HTTP 201.

The local token generator is a testing utility, not a production identity provider.

Production-grade identity management, automatic token renewal, environment-specific credentials and secure secret injection remain future improvements.

## 8. Contract Testing

The project implements consumer-driven contract testing using Pact Python and Pact Broker.

### Current contract relationships

```mermaid
flowchart LR
    Order["Order Service — Consumer"]
    Product["Product Service — Provider"]
    Inventory["Inventory Service — Provider"]
    Broker["Pact Broker"]

    Order -->|"Product contract"| Broker
    Order -->|"Inventory contract"| Broker
    Broker -->|"Contract verification"| Product
    Broker -->|"Contract verification"| Inventory
    Product -->|"Verification result"| Broker
    Inventory -->|"Verification result"| Broker
```

### Implemented contract testing capabilities

- Consumer-side mock servers.
- Actual application HTTP client testing.
- Pact JSON generation.
- Exact value matching.
- String, integer and Boolean matchers.
- Regular expression matchers.
- Parameterized provider states.
- Isolated provider test databases.
- Positive and negative contract scenarios.
- Authenticated HTTP interactions.
- Local provider verification.
- Broker-based provider verification.
- Contract publication and versioning.
- Verification result publication.
- Breaking-change detection.
- Compatibility gates using `can-i-deploy`.

### HTTP contract scenarios

| ID | Provider | Scenario | Expected HTTP | Status |
|---|---|---|---|---|
| CTS01 | Product | Retrieve existing product | 200 | PASS |
| CTS02 | Product | Retrieve nonexistent product | 404 | PASS |
| CTS03 | Product | Batch product retrieval | 200 | PASS |
| CTS04 | Product | Batch containing nonexistent product | 404 | PASS |
| CTS05 | Product | Empty product batch | 422 | PASS |
| CTS06 | Inventory | Successful multi-product reservation | 201 | PASS |
| CTS07 | Inventory | Insufficient stock | 409 | PASS |
| CTS08 | Inventory | Missing inventory | 404 | PASS |
| CTS09 | Inventory | Successful reservation release | 200 | PASS |
| CTS10 | Inventory | Release nonexistent reservation | 404 | PASS |

### Authenticated contract verification

Consumer contracts contain synthetic Bearer token values rather than real credentials.

During provider verification, Pact's custom header mechanism injects a valid service token. Provider authentication remains enabled throughout verification.

Real JWT credentials and private signing keys must never be published to Pact Broker or committed to Git.

### Provider state isolation

Provider states prepare the data required for individual contract interactions.

Database reset operations explicitly check that the connected database is the designated test database before deleting records.

Provider verification must not run concurrently with other tests that use the same test databases.

## 9. Functional and Integration Verification

In addition to contract testing, selected API and database behaviors have been verified.

| Scenario | Result |
|---|---|
| Product creation and retrieval | PASS |
| Multi-product inventory reservation | PASS |
| Inventory reservation release | PASS |
| Repeated release idempotency | PASS |
| Atomic reservation rejection | PASS |
| Initial concurrent reservation experiment | PASS |
| Three-service order creation | PASS |
| Order persistence and retrieval | PASS |
| Inventory side-effect verification | PASS |
| Cross-database reference consistency | PASS |
| Customer ownership enforcement | PASS |
| Authenticated three-service integration | PASS |

The concurrent reservation experiment verified that two requests competing for insufficient stock did not both succeed.

These results represent selected functional and integration checks, not comprehensive regression or performance coverage.

## 10. Repository Structure

```text
MicroservicesQualityEngineering/
├── services/
│   ├── order-service/
│   ├── product-service/
│   ├── inventory-service/
│   └── payment-service/
├── quality/
│   ├── smoke/
│   ├── integration/
│   ├── end-to-end/
│   ├── performance/
│   └── common/
├── infrastructure/
│   ├── docker/
│   ├── terraform/
│   ├── networking/
│   └── deployment/
├── observability/
├── shared/
├── artifacts/
├── docs/
├── .github/
├── .gitignore
└── README.md
```

The structure represents the intended project organization. Some directories are reserved for planned functionality and may not yet appear in Git because they are empty or excluded.

Each implemented microservice maintains independent dependencies, application code, migrations and service-specific tests.

## 11. Local Environment

### Prerequisites

- Python 3.13
- uv
- Docker Desktop with Docker Compose
- Git
- PowerShell for the example commands

### Service ports

| Component | Local port | Test port |
|---|---:|---:|
| Order Service | 8000 | 8001 |
| Product Service | 8002 | 8003 |
| Inventory Service | 8004 | 8005 |
| PostgreSQL | 5432 | Shared instance |
| Pact Broker | 9292 | Shared instance |

### 11.1 Start supporting infrastructure

From the repository root:

```powershell
Set-Location infrastructure/docker/supporting-services
```

Create a local `.env` file using the corresponding `.env.example` as a reference.

Start PostgreSQL and Pact Broker:

```powershell
docker compose up -d
docker compose ps
```

The current setup requires manual provisioning of the Pact Broker database, service databases and database users. Automated database provisioning is a future improvement.

### 11.2 Configure service environments

Each implemented service uses:

- `.env` for local development.
- `.env.test` for isolated testing.
- `.env.example` as a configuration template.

Configure the database credentials and downstream service URLs appropriate to each environment.

Order Service must communicate with the corresponding Product and Inventory environments.

Actual environment files are excluded from version control.

### 11.3 Install service dependencies

From each implemented service directory:

```powershell
uv sync
```

### 11.4 Apply database migrations

From each implemented service directory, apply local migrations:

```powershell
$env:APP_ENV = "local"
uv run alembic upgrade head
```

Apply test database migrations:

```powershell
$env:APP_ENV = "test"
uv run alembic upgrade head
```

### 11.5 Configure local authentication

The current implementation requires the following locally provisioned files:

```text
secrets/
├── jwt_private.pem
├── jwt_public.pem
└── order_service_token.txt
```

Generate a local RSA key pair and use the token generator at:

```text
quality/common/utilities/token_generator.py
```

The Order Service token must have the service role and the following scopes:

- `products:read`
- `inventory:reserve`
- `inventory:release`

The current local service token must be regenerated when it expires.

The `secrets/` directory is excluded from Git.

### 11.6 Start local microservices

Run each service in its own terminal from the corresponding service directory.

**Product Service**

```powershell
$env:APP_ENV = "local"
uv run uvicorn app.main:app --host 127.0.0.1 --port 8002
```

**Inventory Service**

```powershell
$env:APP_ENV = "local"
uv run uvicorn app.main:app --host 127.0.0.1 --port 8004
```

**Order Service**

```powershell
$env:APP_ENV = "local"
uv run uvicorn app.main:app --host 127.0.0.1 --port 8000
```

### API documentation

- Order Service: http://localhost:8000/docs
- Product Service: http://localhost:8002/docs
- Inventory Service: http://localhost:8004/docs
- Pact Broker: http://localhost:9292

Product and inventory records must be created before submitting an order.

## 12. Execute Contract Tests

### 12.1 Consumer tests

From the repository root:

```powershell
Set-Location services/order-service
uv run python -m pytest tests/contract/consumer -v
```

Expected current result: **10 passed**.

Generated Pact contracts:

```text
services/order-service/tests/contract/pacts/
├── order-service-product-service.json
└── order-service-inventory-service.json
```

Execute the complete consumer suite before publishing contracts. The current cleanup fixture removes previously generated Pact files at the beginning of a test session.

### 12.2 Start provider test servers

Run each provider in a separate terminal from its corresponding service directory.

**Product test server**

```powershell
$env:APP_ENV = "test"
uv run uvicorn app.main:app --host 127.0.0.1 --port 8003
```

**Inventory test server**

```powershell
$env:APP_ENV = "test"
uv run uvicorn app.main:app --host 127.0.0.1 --port 8005
```

### 12.3 Local provider verification

From the Product Service directory:

```powershell
$env:APP_ENV = "test"
$env:PACT_VERIFICATION_MODE = "local"

uv run python -m pytest tests/contract/provider/test_product_provider.py -v
```

From the Inventory Service directory:

```powershell
$env:APP_ENV = "test"
$env:PACT_VERIFICATION_MODE = "local"

uv run python -m pytest tests/contract/provider/test_inventory_provider.py -v
```

Each provider verification test currently covers five HTTP interactions.

## 13. Pact Broker Workflow

### 13.1 Publish consumer contracts

From the repository root, after executing the complete consumer suite and committing the corresponding source version:

```powershell
$consumerVersion = git rev-parse HEAD

$pactDirectory = (
    Resolve-Path "services/order-service/tests/contract/pacts"
).Path

docker run --rm `
    --network microservices-quality-engineering_default `
    --mount "type=bind,source=$pactDirectory,target=/pacts,readonly" `
    pactfoundation/pact-cli:latest `
    publish /pacts `
    --consumer-app-version $consumerVersion `
    --branch main `
    --broker-base-url http://pact-broker:9292
```

### 13.2 Publish provider verification results

Configure the following environment variables in each provider's test execution terminal:

```powershell
$env:APP_ENV = "test"
$env:PACT_VERIFICATION_MODE = "broker"
$env:PACT_BROKER_BASE_URL = "http://localhost:9292"
$env:PACT_PROVIDER_VERSION = git rev-parse HEAD
$env:PACT_PROVIDER_BRANCH = "main"
```

Execute the corresponding Product or Inventory provider verification test.

Verification results are published to Pact Broker under the specified provider version.

### 13.3 Combined compatibility gate

From the repository root:

```powershell
$version = git rev-parse HEAD

docker run --rm `
    --network microservices-quality-engineering_default `
    pactfoundation/pact-cli:latest `
    pact-broker can-i-deploy `
    --pacticipant order-service --version $version `
    --pacticipant product-service --version $version `
    --pacticipant inventory-service --version $version `
    --broker-base-url http://pact-broker:9292
```

This example uses a shared monorepo commit SHA for all three services. For independently versioned deployments, specify the actual version of each service.

The compatibility gate evaluates published contract verification evidence. It does not establish overall production readiness.

## 14. Verified Milestone

**Date:** December 30, 2026

**Implementation commit:** `15f28b2cd328c78bbdc29e6626bdc1cab377c2ba`

| Metric | Result |
|---|---|
| Implemented microservices | 3 |
| HTTP consumer contract tests | 10/10 passed |
| HTTP provider interactions | 10/10 passed |
| Published consumer-provider contracts | 2 |
| Broker-based provider verification | Successful |
| Combined compatibility gate | PASS |
| Compatibility gate exit code | 0 |
| GitHub publication | Successful |

## 15. Remaining Implementation

The remaining local project scope focuses on:

- Kafka fundamentals and asynchronous communication.
- Payment Service implementation.
- Order and payment event processing.
- Asynchronous message contract testing using Pact.
- Locust workload design and performance testing.
- Load, stress, spike and time-bounded soak testing.
- Performance analysis and documentation.

## 16. Current Limitations and Future Enhancements

The current implementation is a local engineering and learning project. It is not presented as a production-ready e-commerce platform.

Outstanding improvements include:

- Durable compensation and distributed failure reconciliation.
- Production identity provider integration.
- Automatic service token renewal.
- Secure deployment-time secret injection.
- Application-level HTTP connection pooling.
- Comprehensive automated API regression coverage.
- Automated database and authentication setup.
- Dependency and container image hardening.
- Pact Broker authentication and TLS.
- Deployment environment tracking and automated compatibility gates.
- Azure infrastructure provisioning.
- GitHub Actions CI/CD pipelines.
- Centralized logging, monitoring and distributed tracing.

These improvements are not prerequisites for completing the current local contract and performance engineering milestone.

---

**Project focus:** Contract testing, asynchronous message verification and performance engineering through practical microservices implementation.