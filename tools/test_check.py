import json
import pathlib
import tempfile
import unittest

from check import problems_with


class ProblemsWith(unittest.TestCase):
    def check(self, files):
        with tempfile.TemporaryDirectory() as folder:
            paths = {}
            for name, content in files:
                path = pathlib.Path(folder) / name
                path.write_text(content if isinstance(content, str) else json.dumps(content))
                paths[path] = "mainnet"
            return list(problems_with(list(paths), paths))

    def test_good(self):
        one = dict(network="mainnet", contract_id="C1", report_url="https://a.example")
        self.assertEqual(self.check([("a-pool--firm.json", one), ("a-pool--other.json", dict(one, report_url="https://b.example"))]), [])

    def test_each_problem(self):
        one = dict(network="mainnet", contract_id="C1", report_url="https://a.example")
        for expected, files in {
            "the name must look like": [("A pool.json", one)],
            "not JSON": [("a--b.json", "{")],
            "cannot be in the folder": [("a--b.json", dict(one, network="testnet"))],
            "already in": [("a--b.json", one), ("a--c.json", one)],
        }.items():
            with self.subTest(expected):
                found = self.check(files)
                self.assertEqual(len(found), 1, found)
                self.assertIn(expected, found[0])


if __name__ == "__main__":
    unittest.main()
