
from flask import Flask, request, jsonify, Response
import socket, requests
from dns_util import build_dns_query, parse_dns_text

app = Flask(__name__)

def udp_query(host, port, message, timeout=2.0):
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.settimeout(timeout)
    try:
        sock.sendto(message.encode("utf-8"), (host, int(port)))
        data, _ = sock.recvfrom(2048)
        return data.decode("utf-8", errors="ignore")
    finally:
        sock.close()

@app.get("/fibonacci")
def route_fibonacci():
    # Required query params
    hostname = request.args.get("hostname")
    fs_port = request.args.get("fs_port")
    number = request.args.get("number")
    as_ip = request.args.get("as_ip")
    as_port = request.args.get("as_port")

    if not all([hostname, fs_port, number, as_ip, as_port]):
        return jsonify(error="missing parameter(s). Required: hostname, fs_port, number, as_ip, as_port"), 400

    # DNS Query to AS
    try:
        dns_req = build_dns_query(hostname)
        resp = udp_query(as_ip, as_port, dns_req)
        parsed = parse_dns_text(resp)
        ip = parsed.get("VALUE")
        if not ip or ip == "NOT_FOUND":
            return jsonify(error=f"hostname {hostname} not found", response=resp), 404
    except Exception as e:
        return jsonify(error=f"DNS query failed: {e}"), 502

    # Request Fibonacci from FS
    url = f"http://{ip}:{int(fs_port)}/fibonacci"
    try:
        r = requests.get(url, params={"number": number}, timeout=3.0)
        content = r.text
        status = r.status_code
    except Exception as e:
        return jsonify(error=f"FS request failed: {e}", fs_url=url), 502

    if status == 200:
        return Response(content, status=200, mimetype="text/plain")
    else:
        # Bubble up FS errors
        return Response(content, status=status, mimetype="text/plain")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
