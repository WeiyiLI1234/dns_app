
import socket, json, os, time
from dns_util import parse_dns_text

DB_FILE = os.environ.get("AS_DB_FILE", "records.json")
UDP_PORT = int(os.environ.get("AS_PORT", "53533"))
HOST = "0.0.0.0"

def load_db():
    if os.path.exists(DB_FILE):
        try:
            with open(DB_FILE, "r") as f:
                return json.load(f)
        except Exception:
            return {}
    return {}

def save_db(db):
    tmp = DB_FILE + ".tmp"
    with open(tmp, "w") as f:
        json.dump(db, f)
    os.replace(tmp, DB_FILE)

def format_response(name, value, ttl=10, type_="A"):
    return f"TYPE={type_}\nNAME={name} VALUE={value} TTL={ttl}\n"

def main():
    db = load_db()
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind((HOST, UDP_PORT))
    print(f"[AS] Listening UDP on {HOST}:{UDP_PORT}. DB file: {DB_FILE}", flush=True)
    while True:
        data, addr = sock.recvfrom(2048)
        msg = data.decode("utf-8", errors="ignore")
        info = parse_dns_text(msg)
        type_ = info.get("TYPE", "A")
        name = info.get("NAME")
        value = info.get("VALUE")
        ttl = int(info.get("TTL", "10"))
        # Registration if VALUE present; otherwise it's a query
        if name and value:
            # Registration
            db[name] = {"TYPE": type_, "VALUE": value, "TTL": ttl, "ts": time.time()}
            save_db(db)
            resp = format_response(name, value, ttl, type_)
            print(f"[AS] Registered {name} -> {value} (TTL={ttl}) from {addr}", flush=True)
        elif name:
            # Query
            rec = db.get(name)
            if rec:
                resp = format_response(name, rec["VALUE"], rec.get("TTL", 10), rec.get("TYPE","A"))
                print(f"[AS] Query {name} -> {rec['VALUE']} to {addr}", flush=True)
            else:
                resp = format_response(name, "NOT_FOUND", 0, type_)
                print(f"[AS] Query {name} -> NOT_FOUND", flush=True)
        else:
            resp = "TYPE=A\nNAME=INVALID VALUE=INVALID TTL=0\n"
        sock.sendto(resp.encode("utf-8"), addr)

if __name__ == "__main__":
    main()
