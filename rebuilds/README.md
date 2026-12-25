# Rebuilds

A rebuild answers the question "is this really the public source code?". We compile the source again and compare the result with the code that runs on mainnet. If both have the same hash, they are the same, byte for byte.

## Results

| Source | Contracts | Result |
|---|---|---|
| [`soroswap/core` at `42483fc`](https://github.com/soroswap/core/tree/42483fc4c1fc65d1a64b4b460383a3d937cf45e7) | factory, router, pair, token | All four have the hashes that Soroswap published for mainnet. The factory and the router also have the hashes that the network gives today |

This proves which source code runs. It does **not** prove that an auditor read exactly that code. The records in [`records/`](../records) are about that.

## Repeat it

GitHub repeats every rebuild once a month: [see the runs](https://github.com/auditmatch/audit-links/actions/workflows/rebuild.yml). To do it yourself on Linux (x86-64), with `git` and [`rustup`](https://rustup.rs):

```bash
sudo mkdir /workspace && sudo chown $USER /workspace
python3 tools/rebuild.py rebuilds/soroswap-core-mainnet.json
```

It takes a few minutes and runs the build scripts of another project, so use a machine or container without secrets.

## Why the compiler and the folder matter

The same source gives a different hash with another compiler. Even the folder can matter: outside `/workspace`, where the Soroswap team compiles, the pair gets another hash. A different hash alone therefore proves nothing. Work in this order:

1. **Find the compiler version.** The Soroban SDK writes it into the contract as `rsver`. `stellar contract info meta` shows it.
2. **Rebuild the version that was deployed.** If you get the hash that runs on the network, your tools are right.
3. **Only then rebuild another commit**, such as the audited one, with the same tools. Now a different hash means that the code is different.

## Add a rebuild

Copy a recipe, change it and run it. A recipe names a full commit, an exact Rust version, the folder and a checksum, because a branch or "stable" means something else next month. `python3 tools/test_rebuild.py` checks the format.
