"""Backend の起動待ち: ログが進む限り待ち、止まったら諦めて自分で起こしたものを片付ける。"""

import sys
import tempfile
import time
import unittest
from pathlib import Path

from localdots.backend import Backend, BackendError
from localdots.config import BackendConfig

PY = sys.executable


class FakeBackend(Backend):
    def __init__(self, *a, ready_after: float, **kw):
        super().__init__(*a, **kw)
        self.ready_at = time.monotonic() + ready_after

    def healthy(self) -> bool:
        return self.started_here and time.monotonic() >= self.ready_at


class StartupWaitTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.log = self.tmp / "backend.log"
        self.stopped = self.tmp / "stopped"
        self.stop_cmd = [PY, "-c", f"open(r'{self.stopped}', 'w').close()"]

    def cfg(self, start_code: str, **kw) -> BackendConfig:
        return BackendConfig(base_url="http://127.0.0.1:9/v1", start_cmd=[PY, "-u", "-c", start_code],
                             stop_cmd=self.stop_cmd, **kw)

    def test_keeps_waiting_while_log_grows(self):
        # 1 秒ごとに進捗を書く。ログが止まってからの待ち時間 (2 秒) より長く (5 秒) かかっても待つ
        code = "import time\nfor i in range(30):\n print(i, flush=True); time.sleep(1)"
        b = FakeBackend(self.cfg(code, startup_timeout_s=2.5), self.log, log=lambda *_: None, ready_after=5)
        b.ensure()
        self.assertTrue(b.started_here)
        b.release()
        self.assertTrue(self.stopped.exists())

    def test_gives_up_when_log_stalls_and_stops_server(self):
        code = "import time\nprint('start', flush=True); time.sleep(60)"
        b = FakeBackend(self.cfg(code, startup_timeout_s=2), self.log, log=lambda *_: None, ready_after=999)
        with self.assertRaisesRegex(BackendError, "進みませんでした"):
            b.ensure()
        self.assertTrue(self.stopped.exists())
        self.assertFalse(b.started_here)

    def test_overall_cap(self):
        code = "import time\nfor i in range(60):\n print(i, flush=True); time.sleep(0.5)"
        b = FakeBackend(self.cfg(code, startup_timeout_s=10, startup_max_s=3), self.log, log=lambda *_: None,
                        ready_after=999)
        with self.assertRaisesRegex(BackendError, "応答しませんでした"):
            b.ensure()
        self.assertTrue(self.stopped.exists())


if __name__ == "__main__":
    unittest.main()
