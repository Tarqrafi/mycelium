# mycelium — a rule library that grows

> Named after mycelium: no center, spreads, regrows from a broken point.
> Rules are inherited, forked, and merged in a similar way.

[中文](README.md) | **English**

## What it is

Not a document collection, but **behavioral conventions an agent can read and execute**:

- Entry: `AGENTS.md` (protocol + pointers)
- Index: `shared/INDEX.md`
- Rule families: `E` environment, `P` principles, `K` epistemics, `D` discipline, `G` lifecycle, `M` self-knowledge, `L` language
- Tools: verify, tidy, predict, dream, secret scan

## How it differs

| Ordinary rule library | This library |
| --- | --- |
| Only grows | Growth includes pruning (`G-19`, `G-02`) |
| Trusted by memory | Verifiable (hashes, citations, INDEX coverage) |
| Checked by humans | Self-check catalog (gaps, conflicts, probation, processes) |
| Copy-paste | Inheritable (`bootstrap.py`) |

## Quick start

1. Place the repository anywhere;
2. Point your project's `AGENTS.md` to this repo's `AGENTS.md`, or run `bootstrap.py`;
3. The agent reads `shared/INDEX.md` in blocks — no need to read everything each turn.

## Status

- Public seed: `1.5.0.9`
- Public and private libraries version **independently**
- Changes go through PR + gate; see `SECURITY.md`

## Contributing

See `CONTRIBUTING.md`. Report vulnerabilities privately.

## Vaccine note

This version is the reference for first-time pullers (a "vaccine version"):

- **Update**: CONTRIBUTING, version/tag rules, pull-more-push-less
- **Self-check**: gate (`check_pr` / `verify` / `test_bootstrap` / `scan_secrets`), `settings/checks.md`
- **Defense**: branch/tag rules, Secret Protection, PVR, Dependabot
