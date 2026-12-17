"""Silicon Soul server: serves the page and live system signals for it (optional; the page also runs from any
static host and can be driven by its host page with postMessage, see README).

    python server.py            -> http://127.0.0.1:8770/   (HOLOGRAM_PORT, HOLOGRAM_HOST change port and interface)

GET  /metrics?since=N  -> {"cpu","ram","swap","cores":[..],"procs":[{name,cpu,mem}],"gpus":[{"util","vram"}],
                           "net_kbps","disk_kbps","voice","now" (epoch ms),"events":[...], "last"}
POST /event?type=...&level=0..1&text=...&id=...&t0=...   (query or form body; env=0.1,0.4,... in the body)
     types: task, task_start, task_end (id), speak (level, text, env, t0), think, idle, alert, spin,
            io (level), proc, voice (level)
POST /voice?level=0..1   live speech level (up to ~20/s); decays to 0 after 0.5 s without updates
POST /voice?bands=lo,lomid,himid,hi   (v5) live band levels 0..1 (3-4 values, e.g. from an FFT); level defaults to
     their max; /metrics returns them as "voice_bands" while fresh. speak events also take bands=f1;f2;... (frames of
     band values in 20 ms steps, frame values comma separated).
"""
import http.server, json, os, pathlib, subprocess, threading, time, urllib.parse
import psutil

HERE = pathlib.Path(__file__).resolve().parent
PORT = int(os.environ.get("HOLOGRAM_PORT", "8770"))
state = {"cpu": 0.0, "ram": 0.0, "swap": 0.0, "cores": [], "procs": [], "gpus": [], "net_kbps": 0.0, "disk_kbps": 0.0}
voice = {"level": 0.0, "t": 0.0, "bands": None}
events, ev_lock = [], threading.Lock()


def bands_of(s):
    """'0.1,0.4,0.3,0.2' -> up to 4 floats clamped to 0..1 (None if empty or bad)."""
    try:
        b = [max(0.0, min(1.0, float(x))) for x in str(s or "").split(",") if x.strip()][:4]
    except ValueError:
        return None
    return b or None
ev_id = 0


def sampler():
    last_net = psutil.net_io_counters()
    last_disk = psutil.disk_io_counters()
    last_t = time.time()
    gpu_t = proc_t = 0
    while True:
        time.sleep(0.5)
        now = time.time()
        n = psutil.net_io_counters()
        state["net_kbps"] = ((n.bytes_sent + n.bytes_recv) - (last_net.bytes_sent + last_net.bytes_recv)) / 1024 / max(now - last_t, 1e-3)
        try:
            dk = psutil.disk_io_counters()
            state["disk_kbps"] = ((dk.read_bytes + dk.write_bytes) - (last_disk.read_bytes + last_disk.write_bytes)) / 1024 / max(now - last_t, 1e-3)
            last_disk = dk
        except Exception:
            pass
        last_net, last_t = n, now
        cores = psutil.cpu_percent(percpu=True)
        state["cores"] = [c / 100 for c in cores]
        state["cpu"] = sum(cores) / max(1, len(cores)) / 100
        state["ram"] = psutil.virtual_memory().percent / 100
        state["swap"] = psutil.swap_memory().percent / 100
        if now - proc_t > 2:
            proc_t = now
            try:
                ps = []
                for p in psutil.process_iter(["name", "cpu_percent", "memory_percent"]):
                    i = p.info
                    if i["name"] and i["name"] != "System Idle Process":
                        ps.append({"name": i["name"], "cpu": (i["cpu_percent"] or 0) / 100 / psutil.cpu_count(), "mem": (i["memory_percent"] or 0) / 100})
                state["procs"] = sorted(ps, key=lambda x: -x["cpu"])[:6]
            except Exception:
                pass
        if now - gpu_t > 1.5:
            gpu_t = now
            try:
                out = subprocess.run(["nvidia-smi", "--query-gpu=utilization.gpu,memory.used,memory.total",
                                      "--format=csv,noheader,nounits"], capture_output=True, text=True, timeout=5,
                                     creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0)).stdout
                gpus = []
                for line in out.strip().splitlines():
                    u, used, tot = (float(x) for x in line.split(","))
                    gpus.append({"util": u / 100, "vram": used / tot})
                state["gpus"] = gpus
            except Exception:
                pass


class H(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k):
        super().__init__(*a, directory=str(HERE), **k)

    def log_message(self, *a):
        pass

    def _json(self, obj, code=200):
        b = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Content-Length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def do_GET(self):
        u = urllib.parse.urlparse(self.path)
        if u.path == "/metrics":
            since = int(urllib.parse.parse_qs(u.query).get("since", ["0"])[0])
            with ev_lock:
                evs = [e for e in events if e["id"] > since]
            fresh = time.time() - voice["t"] < 0.5
            v = voice["level"] if fresh else 0.0
            extra = {"voice_bands": voice["bands"]} if fresh and voice["bands"] else {}
            return self._json({**state, "voice": v, **extra, "now": int(time.time() * 1000), "events": evs, "last": ev_id})
        if u.path == "/voices":   # your own recordings in voices/ (git-ignored), listed in the page's "Try it" panel
            d = HERE / "voices"
            names = sorted(p.name for p in d.iterdir() if p.suffix.lower() in (".wav", ".mp3", ".ogg", ".m4a", ".webm")) if d.is_dir() else []
            return self._json({"voices": ["voices/" + n for n in names]})
        if u.path == "/" and not (HERE / "index.html").exists():
            self.send_response(302)
            self.send_header("Location", "/sphere.html" + ("?" + u.query if u.query else ""))
            self.end_headers()
            return
        return super().do_GET()

    def do_POST(self):
        global ev_id
        u = urllib.parse.urlparse(self.path)
        q = {k: v[0] for k, v in urllib.parse.parse_qs(u.query).items()}
        n = int(self.headers.get("Content-Length") or 0)
        if n:
            body = self.rfile.read(n).decode("utf-8", "replace")
            try:
                if body.lstrip().startswith("{"):
                    q.update({k: (";".join(",".join(map(str, f)) for f in v) if k == "bands" and v and isinstance(v[0], list)
                                  else ",".join(map(str, v)) if isinstance(v, list) else v) for k, v in json.loads(body).items()})
                else:
                    q.update({k: v[0] for k, v in urllib.parse.parse_qs(body).items()})
            except Exception:
                pass
        if u.path == "/voice":
            bands = bands_of(q.get("bands"))
            lvl = float(q["level"]) if "level" in q else (max(bands) if bands else 0.0)
            voice["level"], voice["bands"], voice["t"] = max(0.0, min(1.0, lvl)), bands, time.time()
            return self._json({"ok": True})
        if u.path != "/event":
            return self._json({"error": "not found"}, 404)
        ev = {"type": q.get("type", "task"), "level": float(q.get("level", 1)), "text": q.get("text", ""), "t": time.time()}
        if "id" in q:
            ev["id_"] = q["id"]
        if "t0" in q:
            ev["t0"] = float(q["t0"])
        if "env" in q:
            ev["env"] = [max(0.0, min(1.0, float(x))) for x in str(q["env"]).split(",") if x.strip()][:3000]
        if "bands" in q:
            fr = [bands_of(f) for f in str(q["bands"]).split(";")]
            ev["bands"] = ";".join(",".join(f"{x:.3f}" for x in f) for f in fr if f)[:60000]
        if "dur" in q:
            ev["dur"] = float(q["dur"])
        with ev_lock:
            ev_id += 1
            ev["id"] = ev_id
            events.append(ev)
            del events[:-200]
        self._json({"ok": True, "id": ev_id})

    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST")
        self.end_headers()


if __name__ == "__main__":
    threading.Thread(target=sampler, daemon=True).start()
    print(f"Silicon Soul on http://127.0.0.1:{PORT}/")
    http.server.ThreadingHTTPServer((os.environ.get("HOLOGRAM_HOST", "0.0.0.0"), PORT), H).serve_forever()
