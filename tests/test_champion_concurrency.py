import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import Barrier

from engram.verified_store import VerifiedMemoryStore


class ChampionConcurrencyTests(unittest.TestCase):
    def test_concurrent_connections_preserve_maximum(self):
        with tempfile.TemporaryDirectory() as directory:
            path = str(Path(directory) / "memory.sqlite")
            stores = [VerifiedMemoryStore(path) for _ in range(8)]
            barrier = Barrier(len(stores))

            def promote(index):
                barrier.wait(timeout=10)
                return stores[index].promote_champion(
                    "task", "base", "verifier", score=index,
                    output={"index": index},
                )

            try:
                with ThreadPoolExecutor(max_workers=len(stores)) as pool:
                    list(pool.map(promote, range(len(stores))))
                record = stores[0].get_champion("task", "base", "verifier")
                self.assertEqual(record.score, 7)
                self.assertEqual(record.output, {"index": 7})
                for score in (7, 6):
                    self.assertFalse(stores[1].promote_champion(
                        "task", "base", "verifier", score=score, output=None,
                    ))
                self.assertEqual(
                    stores[0].get_champion("task", "base", "verifier"), record
                )
            finally:
                for store in stores:
                    store.close()
