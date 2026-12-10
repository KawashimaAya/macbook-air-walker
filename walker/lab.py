"""Local-only viewer and constrained on-demand PPO inference endpoint."""

import argparse
import json
import mimetypes
import re
import subprocess
import threading
import time
import webbrowser
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SIMULATION_LOCK = threading.Lock()


class Handler(SimpleHTTPRequestHandler):
    def log_message(self, fmt, *args):
        print(fmt % args, flush=True)

    def reply(self, code, data):
        body = json.dumps(data, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/api/status":
            self.reply(200, dict(live=True, engine="MuJoCo", policy="saved PPO checkpoints"))
        else:
            super().do_GET()

    def do_POST(self):
        host = self.headers.get("Host", "")
        origin = self.headers.get("Origin")
        if origin and origin != f"http://{host}":
            return self.reply(403, dict(error="Same-origin requests only"))
        if host.split(":")[0] not in {"localhost", "127.0.0.1"}:
            return self.reply(403, dict(error="Local access only"))
        if self.path.startswith("/api/render-frame/"):
            match = re.fullmatch(r"/api/render-frame/(\d{13})/(\d{4})", self.path)
            try:
                length = int(self.headers.get("Content-Length", 0))
            except ValueError:
                return self.reply(400, dict(error="Invalid request size"))
            if not match or not 0 < length < 8_000_000:
                return self.reply(400, dict(error="Invalid frame"))
            job, frame = match.groups()
            if int(frame) > 499:
                return self.reply(400, dict(error="Frame out of range"))
            folder = ROOT / "outputs/tmp" / f"export_{job}"
            folder.mkdir(exist_ok=True)
            body = self.rfile.read(length)
            if not body.startswith(b"\x89PNG\r\n\x1a\n"):
                return self.reply(400, dict(error="PNG required"))
            (folder / f"frame_{frame}.png").write_bytes(body)
            return self.reply(200, dict(ok=True))
        if self.path.startswith("/api/render-finish/"):
            match = re.fullmatch(r"/api/render-finish/(\d{13})", self.path)
            if not match:
                return self.reply(400, dict(error="Invalid export"))
            job = match.group(1)
            import imageio_ffmpeg

            folder = ROOT / "outputs/tmp" / f"export_{job}"
            if len(list(folder.glob("frame_*.png"))) != 500:
                return self.reply(400, dict(error="Expected 500 frames"))
            output = ROOT / "viewer/assets/ghost_terminal.mp4"
            result = subprocess.run(
                [
                    imageio_ffmpeg.get_ffmpeg_exe(),
                    "-y",
                    "-framerate",
                    "25",
                    "-i",
                    str(folder / "frame_%04d.png"),
                    "-c:v",
                    "libx264",
                    "-crf",
                    "19",
                    "-pix_fmt",
                    "yuv420p",
                    "-movflags",
                    "+faststart",
                    str(output),
                ],
                capture_output=True,
                timeout=180,
            )
            if result.returncode:
                return self.reply(500, dict(error="Video encoding failed"))
            return self.reply(200, dict(url="assets/ghost_terminal.mp4"))
        if self.path != "/api/simulate":
            return self.reply(404, dict(error="Unknown endpoint"))
        try:
            length = int(self.headers.get("Content-Length", 0))
            if length <= 0 or length > 256:
                return self.reply(400, dict(error="Invalid request size"))
            request = json.loads(self.rfile.read(length))
            from walker.export_progress import checkpoint_specs, simulate

            spec = next((s for s in checkpoint_specs() if s["id"] == request.get("id")), None)
            if spec is None:
                return self.reply(400, dict(error="Unknown checkpoint"))
            if not SIMULATION_LOCK.acquire(blocking=False):
                return self.reply(409, dict(error="Simulation already in progress"))
            try:
                result = simulate(spec)
            finally:
                SIMULATION_LOCK.release()
            self.reply(200, result)
        except (ValueError, TypeError):
            self.reply(400, dict(error="Invalid JSON request"))
        except Exception as exc:
            print(f"Simulation failed: {exc}", flush=True)
            self.reply(500, dict(error="Local simulation failed; see terminal log"))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--port", type=int, default=8765)
    p.add_argument("--open", action="store_true")
    args = p.parse_args()
    mimetypes.add_type("text/javascript", ".js")
    mimetypes.add_type("model/gltf-binary", ".glb")
    handler = partial(Handler, directory=str(ROOT / "viewer"))
    server = ThreadingHTTPServer(("127.0.0.1", args.port), handler)
    url = f"http://127.0.0.1:{args.port}/"
    print(f"Hinge Lab ready: {url}", flush=True)
    if args.open:
        threading.Thread(
            target=lambda: (time.sleep(0.5), webbrowser.open(url)), daemon=True
        ).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
