# Retire Duplicate Golden Tests

Status: ready-for-agent
Category: architecture

## What to build

Replace redundant per-payload CLI and public API golden tests with representative smoke coverage once descriptor contract coverage protects the corresponding behavior. The test suite should keep a small number of golden hex examples per payload shape while relying on structured assertions for ordinary behavior.

## Acceptance criteria

- [ ] Duplicate per-payload golden tests are removed or rewritten only after equivalent descriptor contract coverage exists.
- [ ] Representative golden hex smoke tests remain for the important payload shape categories.
- [ ] **JSON Decode Output** assertions parse JSON and compare structured values instead of matching incidental string fragments.
- [ ] **Human-readable Decode Output** assertions check selected semantic lines instead of duplicating complete renderings.
- [ ] The full test suite remains green after redundant tests are retired.

## Blocked by

- .scratch/ncsi-codec/issues/43-descriptor-migration-quality-gate.md
