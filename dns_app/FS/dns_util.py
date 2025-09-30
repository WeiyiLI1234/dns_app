
import re

def parse_dns_text(msg: str):
    """
    Parse our simplified DNS text protocol into a dict.
    Accepts lines like:
      TYPE=A
      NAME=fibonacci.com VALUE=172.18.0.2 TTL=10
    or the query form:
      TYPE=A
      NAME=fibonacci.com
    Returns: {"TYPE":"A","NAME":"fibonacci.com","VALUE":"172.18.0.2","TTL":"10"}
    Missing keys won't be present.
    """
    msg = msg.strip()
    lines = [l.strip() for l in msg.splitlines() if l.strip()]
    result = {}
    for line in lines:
        # Split key=value pairs separated by spaces
        parts = line.split()
        for p in parts:
            if "=" in p:
                k, v = p.split("=", 1)
                result[k.strip().upper()] = v.strip()
            else:
                # Allow bare TYPE=A or NAME=fibonacci.com on its own line
                if line.startswith("TYPE="):
                    _, v = line.split("=", 1)
                    result["TYPE"] = v.strip()
                    break
                if line.startswith("NAME="):
                    _, v = line.split("=", 1)
                    result["NAME"] = v.strip()
                    break
    return result

def build_dns_registration(name: str, value_ip: str, ttl: int = 10):
    # Two-line format matching the spec
    return f"TYPE=A\nNAME={name} VALUE={value_ip} TTL={ttl}\n"

def build_dns_query(name: str):
    return f"TYPE=A\nNAME={name}\n"
