
# dns_app (US / FS / AS)

Three services to emulate a tiny DNS + Fibonacci system.

- **AS**: Authoritative Server (UDP, port 53533). Stores `A` records and answers queries.
- **FS**: Fibonacci Server (HTTP, port 9090). Implements:
  - `PUT /register` → registers its hostname and IP with AS via UDP
  - `GET /fibonacci?number=X` → returns Fibonacci(X) as plain text
- **US**: User Server (HTTP, port 8080). Implements:
  - `GET /fibonacci?...` → queries AS for hostname → calls FS by IP → returns result

## Run locally (no Docker)

Open three terminals:

### 1) Start AS
```bash
cd AS
python as_server.py
```

### 2) Start FS
```bash
cd FS
python app.py
```
Then register FS with AS (replace as_ip if needed):
```bash
curl -X PUT "http://localhost:9090/register" -H "Content-Type: application/json"   -d '{"hostname":"fibonacci.com","ip":"127.0.0.1","as_ip":"127.0.0.1","as_port":"53533"}'
```

### 3) Start US
```bash
cd US
python app.py
```

### 4) Query through US
```bash
curl "http://localhost:8080/fibonacci?hostname=fibonacci.com&fs_port=9090&number=8&as_ip=127.0.0.1&as_port=53533"
# 21
```

## Run with Docker

Create a network:
```bash
docker network create dns_net
```

### Build images
```bash
docker build -t yourname/as ./AS
docker build -t yourname/fs ./FS
docker build -t yourname/us ./US
```

### Run containers
```bash
docker run -d --name as --network dns_net -p 53533:53533/udp yourname/as
docker run -d --name fs --network dns_net -p 9090:9090 yourname/fs
docker run -d --name us --network dns_net -p 8080:8080 yourname/us
```

### Register FS with AS (inside Docker)
Use the service name **as** as the AS address, and FS will auto-detect its IP if you omit "ip":
```bash
curl -X PUT "http://localhost:9090/register" -H "Content-Type: application/json"   -d '{"hostname":"fibonacci.com","as_ip":"as","as_port":"53533"}'
```

### Query through US
```bash
curl "http://localhost:8080/fibonacci?hostname=fibonacci.com&fs_port=9090&number=8&as_ip=as&as_port=53533"
```

## Message formats

**Registration (FS → AS over UDP):**
```
TYPE=A
NAME=fibonacci.com VALUE=172.18.0.2 TTL=10
```

**Query (US → AS over UDP):**
```
TYPE=A
NAME=fibonacci.com
```

**Response (AS → client over UDP):**
```
TYPE=A
NAME=fibonacci.com VALUE=172.18.0.2 TTL=10
```
