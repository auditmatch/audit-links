#!/usr/bin/env python3
"""Rebuilds contracts from public source and compares the result, byte for byte.

    python3 tools/rebuild.py rebuilds/soroswap-core-mainnet.json

It needs Linux on x86-64, git and rustup. It downloads the source, the compiler
and the Stellar command line in the versions that the recipe names.

This runs the build scripts of another project. Use a machine that holds no
secrets, for example GitHub Actions, or a container.

Exit codes: 0 every hash is the expected one, 1 a hash is different, 2 the
rebuild could not be done.
"""
import hashlib
import io
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import urllib.request

TARGET = "wasm32-unknown-unknown"
HASH = re.compile(r"[0-9a-f]{64}")


def recipe_problems(recipe):
    """Every reason why a recipe cannot be trusted or repeated."""
    found = []
    text = {k: recipe.get(k) if isinstance(recipe.get(k), str) else "" for k in
            ("title", "repository", "commit", "rust", "rust_source", "folder", "cli_url", "cli_sha256")}
    if not text["title"]:
        found.append("title is missing")
    if not text["repository"].startswith("https://"):
        found.append("repository must be an https link")
    # A branch or a tag can be moved later. A full commit cannot.
    if not re.fullmatch(r"[0-9a-f]{40}", text["commit"]):
        found.append("commit must be the full 40 characters")
    if not re.fullmatch(r"\d+\.\d+\.\d+", text["rust"]):
        found.append("rust must be an exact version such as 1.75.0, not a name such as stable")
    if not text["rust_source"]:
        found.append("rust_source must say how you know the compiler version")
    # Only a folder of its own, because its content is deleted afterwards.
    if not re.fullmatch(r"/[a-z][a-z0-9-]*", text["folder"]):
        found.append("folder must be the full path of the source while it is compiled, such as /workspace")
    if not text["cli_url"].startswith("https://github.com/stellar/stellar-cli/releases/download/"):
        found.append("cli_url must be a release of github.com/stellar/stellar-cli")
    if not HASH.fullmatch(text["cli_sha256"]):
        found.append("cli_sha256 must be 64 hex characters")
    contracts = recipe.get("contracts") or []
    if not contracts:
        found.append("contracts is empty")
    for c in contracts:
        name = c.get("wasm", "")
        if not re.fullmatch(r"\w+", name):
            found.append(f"wasm must be a plain name: {name!r}")
        parts = pathlib.PurePosixPath(c.get("path", "/")).parts
        if not parts or parts[0] == "/" or ".." in parts:
            found.append(f"{name}: path must be inside the repository")
        if not HASH.fullmatch(c.get("expected", "")):
            found.append(f"{name}: expected must be 64 hex characters")
    return found


def run(*command, cwd=None, env=None):
    done = subprocess.run(command, cwd=cwd, env=env, capture_output=True, text=True)
    if done.returncode:
        raise RuntimeError(f"{' '.join(map(str, command))}\n{(done.stderr or done.stdout).strip()[-2000:]}")


def install_cli(url, digest, folder):
    with urllib.request.urlopen(url, timeout=120) as reply:
        data = reply.read()
    got = hashlib.sha256(data).hexdigest()
    if got != digest:
        raise RuntimeError(f"{url} has the checksum {got}, not the one in the recipe")
    with tarfile.open(fileobj=io.BytesIO(data)) as archive:
        archive.extractall(folder, filter="data")
    for name in ("stellar", "soroban"):
        if (folder / name).is_file():
            return folder / name
    raise RuntimeError("there is no stellar or soroban program in the download")


def rebuild(recipe, tools, source):
    """Yields each contract with the hash that was built."""
    cli = install_cli(recipe["cli_url"], recipe["cli_sha256"], tools)
    run("git", "clone", "-q", recipe["repository"], source)
    run("git", "checkout", "-q", recipe["commit"], cwd=source)
    run("rustup", "toolchain", "install", recipe["rust"], "--profile", "minimal", "--target", TARGET, "--no-self-update")
    # This wins over a rust-toolchain file, which may only say "stable".
    env = {**os.environ, "RUSTUP_TOOLCHAIN": recipe["rust"]}
    # Some contracts read the file of an earlier one, so the order matters.
    for contract in recipe["contracts"]:
        at = source / contract["path"]
        run("cargo", "build", "-q", "--locked", "--release", "--target", TARGET, cwd=at, env=env)
        name = f"{TARGET}/release/{contract['wasm']}"
        # The compiled files are in the folder of the contract or of its workspace.
        built = next((p / "target" / f"{name}.wasm" for p in [at, *at.parents]
                      if (p / "target" / f"{name}.wasm").is_file()), None)
        if built is None:
            raise RuntimeError(f"{contract['wasm']}.wasm was not built")
        run(cli, "contract", "optimize", "--wasm", built, cwd=at, env=env)
        yield contract, hashlib.sha256(built.with_suffix(".optimized.wasm").read_bytes()).hexdigest()


def main(path):
    recipe = json.loads(pathlib.Path(path).read_text())
    problems = recipe_problems(recipe)
    if problems:
        raise RuntimeError(f"{path}:\n  " + "\n  ".join(problems))
    print(f"{recipe['title']}\n{recipe['repository']} at {recipe['commit']}, Rust {recipe['rust']}")
    # The place of the source can end up in the compiled code. In another folder
    # the Soroswap pair gets another hash.
    source = pathlib.Path(recipe["folder"])
    if not source.is_dir() or any(source.iterdir()):
        raise RuntimeError(f"{source} must exist and be empty: sudo mkdir {source} && sudo chown $USER {source}")
    different = 0
    try:
        with tempfile.TemporaryDirectory() as tools:
            for contract, got in rebuild(recipe, pathlib.Path(tools), source):
                same = got == contract["expected"]
                different += not same
                print(f"{'same     ' if same else 'DIFFERENT'} {contract['wasm']}  {got}", flush=True)
    finally:
        # Only what we put there: the folder was empty before.
        for path in source.iterdir():
            shutil.rmtree(path) if path.is_dir() and not path.is_symlink() else path.unlink()
    return 1 if different else 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("usage: rebuild.py RECIPE", file=sys.stderr)
        sys.exit(2)
    try:
        sys.exit(main(sys.argv[1]))
    except (RuntimeError, OSError, ValueError) as error:
        print(f"could not rebuild: {error}", file=sys.stderr)
        sys.exit(2)
