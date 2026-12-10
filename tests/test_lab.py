"""Check provenance and boundary conditions for the local inference viewer."""

import json
import threading
import unittest
from functools import partial
from http.server import ThreadingHTTPServer
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from walker.lab import Handler

ROOT = Path(__file__).resolve().parents[1]


class LabChecks(unittest.TestCase):
    def test_checkpoint_comparison_provenance(self):
        data = json.loads((ROOT / "viewer/data/progress.json").read_text())
        records = data["checkpoints"]
        self.assertEqual(len(records), 12)
        starts = [r["frames"][0] for r in records]
        self.assertTrue(all(start == starts[0] for start in starts))
        for record in records:
            self.assertEqual(len(record["frames"]), 501)
            self.assertEqual(record["warnings"], 0)
            self.assertAlmostEqual(record["frames"][-1][17], record["displacement"], places=6)
        measured = json.loads((ROOT / "outputs/evaluation/summary.json").read_text())[0][
            "displacement_m"
        ]
        self.assertAlmostEqual(records[-1]["displacement"], measured, places=8)

    def test_local_endpoint_rejects_untrusted_origin_and_unknown_policy(self):
        server = ThreadingHTTPServer(
            ("127.0.0.1", 0), partial(Handler, directory=str(ROOT / "viewer"))
        )
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        url = f"http://127.0.0.1:{server.server_port}"
        try:
            with urlopen(url + "/api/status") as response:
                self.assertTrue(json.load(response)["live"])
            for headers, body, expected in [
                ({"Origin": "https://untrusted.example"}, b'{"id":"final"}', 403),
                ({}, b'{"id":"../../arbitrary-file"}', 400),
            ]:
                with self.assertRaises(HTTPError) as caught:
                    urlopen(Request(url + "/api/simulate", data=body, headers=headers))
                self.assertEqual(caught.exception.code, expected)
        finally:
            server.shutdown()
            server.server_close()
            thread.join()


if __name__ == "__main__":
    unittest.main()
