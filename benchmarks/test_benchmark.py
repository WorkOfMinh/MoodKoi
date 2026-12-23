import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import benchmark_llm as b


def stream(*items):
    return io.BytesIO(b"\n".join(json.dumps(i).encode() for i in items))


class BenchmarkTests(unittest.TestCase):
    def test_visible(self):
        data = stream({"message":{"thinking":"hidden"}}, {"message":{"content":"OK"}},
                      {"done":True,"eval_count":10,"eval_duration":500000000})
        with patch.object(b,"request",return_value=data), patch.object(b.time,"perf_counter",side_effect=[0,2,3]):
            row = b.measure({})
        self.assertEqual((row["answer"],row["ttft_s"],row["tokens_s"]), ("OK",2,20))

    def test_empty(self):
        with patch.object(b,"request",return_value=stream({"done":True,"message":{"thinking":"hidden"}})):
            self.assertIsNone(b.measure({})["ttft_s"])

    def test_truncated(self):
        with patch.object(b,"request",return_value=stream({"done":True,"message":{"content":"x"},"done_reason":"length"})):
            self.assertFalse(b.measure({})["usable"])

    def test_interrupted(self):
        with patch.object(b,"request",return_value=stream({"done":False})):
            with self.assertRaises(RuntimeError):
                b.measure({})

    def test_both(self):
        def fake(route,payload=None):
            if route=="tags":
                return stream({"models":[{"name":"qwen3:1.7b"}]})
            if route=="ps":
                return stream({"models":[]})
            return stream({"done":True,"message":{"content":"ok"},"done_reason":"stop"})
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            (root/"test_cases.json").write_bytes((b.ROOT/"test_cases.json").read_bytes())
            with patch.object(b,"ROOT",root), patch.object(b,"request",fake), patch.object(b,"sample_gpu"), patch("sys.argv",["bench","--thinking","both"]), patch("builtins.print"):
                b.main()
            report=json.loads(next(root.rglob("summary.json")).read_text())
            for mode in ("off","on"):
                self.assertEqual(report["modes"][mode]["warm"]["requests"],10)


if __name__=="__main__":
    unittest.main()
