#!/usr/bin/env python3
"""Tests for rebuild.py that need no network and build nothing."""
import copy
import json
import pathlib
import unittest

from rebuild import recipe_problems

RECIPES = sorted((pathlib.Path(__file__).resolve().parent.parent / "rebuilds").glob("*.json"))


class Recipes(unittest.TestCase):
    def test_every_recipe_is_complete(self):
        self.assertTrue(RECIPES)
        for path in RECIPES:
            self.assertEqual(recipe_problems(json.loads(path.read_text())), [], path.name)

    def test_what_could_change_later_is_refused(self):
        good = json.loads(RECIPES[0].read_text())
        for key, bad in [("commit", "main"), ("commit", "42483fc"), ("rust", "stable"), ("rust_source", ""),
                         ("repository", "http://example.org/a"), ("cli_url", "https://example.org/cli.tar.gz"),
                         ("cli_sha256", ""), ("contracts", []), ("folder", ""), ("folder", "/"), ("folder", "/home/me"), ("folder", "/../etc"), ("title", None)]:
            with self.subTest(key=key, bad=bad):
                self.assertTrue(recipe_problems({**good, key: bad}))

    def test_a_contract_cannot_point_outside(self):
        good = json.loads(RECIPES[0].read_text())
        for key, bad in [("path", "../other"), ("path", "/etc"), ("wasm", "../a"), ("expected", "5db738b0")]:
            with self.subTest(key=key, bad=bad):
                recipe = copy.deepcopy(good)
                recipe["contracts"][0][key] = bad
                self.assertTrue(recipe_problems(recipe))


if __name__ == "__main__":
    unittest.main()
