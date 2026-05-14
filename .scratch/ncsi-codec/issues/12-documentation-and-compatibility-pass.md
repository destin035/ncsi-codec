# Documentation and Compatibility Pass

Status: ready-for-human
Category: enhancement

## Parent

.scratch/ncsi-codec/PRD.md

## What to build

Finalize the first-version NC-SI Codec as a documented, coherent, Python 3.9 standard-library-only library and equivalent Codec CLI. This slice should align README, public exports, packaging metadata, examples, out-of-scope boundaries, and regression tests with the PRD, glossary, and accepted ADR.

## Acceptance criteria

- [x] README documents installation and execution through both console script and module entry point.
- [x] README includes Python API encode/decode examples for NC-SI Payloads.
- [x] README includes Codec CLI encode/decode examples using parameterized subcommands.
- [x] README documents Strict Decode, Lenient Decode, Validation Diagnostics, Raw Body fallback, and Checksum Override.
- [x] README documents OEM Envelope behavior, IANA Enterprise Number handling, and raw vendor-specific payload preservation.
- [x] README documents Ethernet Wrap and Ethernet Unwrap, including untagged and single VLAN support and multi-tag out-of-scope behavior.
- [x] README states Python 3.9 and no third-party runtime dependency constraints.
- [x] README and public API docs clearly state no transport client, raw socket, packet capture, session management, or automatic Instance ID allocation.
- [x] Top-level public exports match the agreed policy, with detailed command models available from the model namespace rather than overcrowding the top-level API.
- [x] Packaging metadata exposes the expected package import name and CLI executable name.
- [x] Full regression suite passes for all implemented slices.
- [x] Tests confirm there are no runtime third-party dependencies beyond the Python standard library.
- [x] Documentation terminology follows the glossary distinction between NC-SI Payload and Ethernet Frame.

## Blocked by

- .scratch/ncsi-codec/issues/04-discovery-and-capabilities-commands.md
- .scratch/ncsi-codec/issues/05-package-and-channel-lifecycle-commands.md
- .scratch/ncsi-codec/issues/06-link-network-tx-and-aen-enable-commands.md
- .scratch/ncsi-codec/issues/07-statistics-commands.md
- .scratch/ncsi-codec/issues/08-modeled-aen-set.md
- .scratch/ncsi-codec/issues/09-oem-command-and-response-envelopes.md
- .scratch/ncsi-codec/issues/10-cli-payload-input-and-output-completeness.md
- .scratch/ncsi-codec/issues/11-ethernet-wrap-and-unwrap-helpers.md
