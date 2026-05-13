# Ethernet Wrap and Unwrap Helpers

Status: ready-for-agent

## Parent

.scratch/ncsi-codec/PRD.md

## What to build

Add explicit Ethernet Wrap and Ethernet Unwrap helper behavior without changing the core NC-SI Payload codec boundary. The API and Codec CLI should support untagged and single 802.1Q VLAN-tagged Ethernet Frames, validate NC-SI EtherType, parse and render MAC addresses for CLI usage, handle Ethernet padding during unwrap, and reject unsupported multi-tag frames clearly.

## Acceptance criteria

- [ ] Public helper API can wrap an encoded NC-SI Payload into an untagged Ethernet Frame.
- [ ] Public helper API can wrap an encoded NC-SI Payload into a single 802.1Q VLAN-tagged Ethernet Frame.
- [ ] Public helper API can unwrap NC-SI Payload bytes from untagged and single VLAN-tagged Ethernet Frames.
- [ ] Ethernet Unwrap validates EtherType `0x88F8` and rejects non-NC-SI Ethernet Frames.
- [ ] Ethernet Unwrap ignores Ethernet padding based on the NC-SI payload length.
- [ ] Direct payload decode still treats extra padding bytes as trailing data according to strict/lenient rules.
- [ ] Unsupported QinQ or multi-tag Ethernet Frames fail clearly.
- [ ] CLI exposes explicit Ethernet Wrap and Ethernet Unwrap options rather than auto-detecting Ethernet Frames.
- [ ] CLI accepts MAC addresses in standard colon notation and human output renders them the same way.
- [ ] Tests cover untagged wrap/unwrap, VLAN wrap/unwrap, EtherType failure, too-short frame failure, padding behavior, unsupported multi-tag frames, MAC parsing, and API/CLI equivalence.

## Blocked by

- .scratch/ncsi-codec/issues/01-get-version-id-codec-tracer.md
- .scratch/ncsi-codec/issues/02-strict-and-lenient-decode-behavior.md
- .scratch/ncsi-codec/issues/10-cli-payload-input-and-output-completeness.md
