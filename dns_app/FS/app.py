
from flask import Flask, request, jsonify, Response
import socket
from dns_util import build_dns_registration, parse_dns_text

app = Flask(__name__)

def fib(n: int) -> int:
    if n < 0:
        raise ValueError("n must be non-negative")
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a

def send_udp(host, port, message, timeout=2.0):
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.settimeout(timeout)
    try:
        sock.sendto(message.encode("utf-8"), (host, int(port)))
        data, _ = sock.recvfrom(2048)
        return data.decode("utf-8", errors="ignore")
    finally:
        sock.close()

@app.put("/register")
def register():
    """
    Body JSON:
    {
      "hostname": "fibonacci.com",
      "ip": "172.18.0.2",
      "as_ip": "10.9.10.2",
      "as_port": "53533"
    }
    """
    data = request.get_json(silent=True) or {}
    hostname = data.get("hostname")
    ip = data.get("ip")
    as_ip = data.get("as_ip") or "127.0.0.1"
    as_port = data.get("as_port") or "53533"

    if not hostname:
        return jsonify(error="hostname required"), 400

    # If IP not provided, attempt to determine container/host IP automatically
    if not ip:
        try:
            ip = socket.gethostbyname(socket.gethostname())
        except Exception:
            ip = "127.0.0.1"

    reg_msg = build_dns_registration(hostname, ip, ttl=10)
    try:
        resp = send_udp(as_ip, as_port, reg_msg)
        parsed = parse_dns_text(resp)
        if parsed.get("VALUE") == ip and parsed.get("NAME") == hostname:
            return jsonify(message="registered", hostname=hostname, ip=ip), 201
        return jsonify(error="registration failed", response=resp), 500
    except Exception as e:
        return jsonify(error=f"UDP error: {e}"), 500

@app.get("/fibonacci")
def fibonacci():
    num = request.args.get("number")
    if num is None:
        return jsonify(error="missing number"), 400
    try:
        n = int(num)
    except Exception:
        return jsonify(error="number must be integer"), 400
    try:
        val = fib(n)
    except Exception as e:
        return jsonify(error=str(e)), 400
    # Return as plain text per spec
    return Response(str(val), status=200, mimetype="text/plain")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=9090)
