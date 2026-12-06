import os, socket, struct, time, json
from http.server import BaseHTTPRequestHandler, HTTPServer

STUN = [("stun.l.google.com", 19302), ("stun1.l.google.com", 19302)]


def stun_test(host, port):
    try:
        ip = socket.gethostbyname(host)
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.settimeout(3)
        req = struct.pack("!HHI", 0x0001, 0, 0x2112A442) + os.urandom(12)
        s.sendto(req, (ip, port))
        data, _ = s.recvfrom(2048)
        s.close()
        ok = len(data) >= 20 and struct.unpack("!H", data[:2])[0] == 0x0101
        return "UDP OK (got STUN reply)" if ok else "UDP got a reply but not STUN"
    except Exception as e:
        return "UDP FAILED: " + repr(e)


def tcp_test(host, port):
    try:
        s = socket.create_connection((host, port), timeout=4)
        s.close()
        return "TCP OK"
    except Exception as e:
        return "TCP FAILED: " + repr(e)


def report():
    out = {"cpus": os.cpu_count(), "time": time.strftime("%H:%M:%S")}
    for h, p in STUN:
        out["stun " + h] = stun_test(h, p)
    out["telegram tcp 149.154.167.50:443"] = tcp_test("149.154.167.50", 443)
    return out


class H(BaseHTTPRequestHandler):
    def do_GET(self):
        body = json.dumps(report() if self.path != "/health" else {"ok": 1}, indent=2).encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "10000"))
    print("UDP/TCP test server on", port, flush=True)
    print(json.dumps(report(), indent=2), flush=True)
    HTTPServer(("0.0.0.0", port), H).serve_forever()
