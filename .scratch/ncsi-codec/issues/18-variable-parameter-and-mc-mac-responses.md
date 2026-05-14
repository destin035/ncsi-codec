# Variable Parameter and MC MAC Responses

Status: ready-for-agent
Category: enhancement

## Parent

.scratch/ncsi-codec/PRD.md

## What to build

Correct `Get Parameters` Control Response modeling to support variable-length MAC address and VLAN tag lists, and add end-to-end strong modeling for the DSP0222 NC-SI 1.2.0 `Get MC MAC Address` Control Command and matching variable-length Control Response. Variable-length response models should preserve wire count fields and validate during encoding that counts match list lengths.

## Acceptance criteria

- [ ] `Get Parameters` response decodes and encodes zero or more MAC addresses and zero or more VLAN tags according to the carried counts.
- [ ] Existing single-value `Get Parameters` response behavior is replaced by list fields rather than duplicated with compatibility aliases.
- [ ] `Get Parameters` response encoding rejects count/list mismatches.
- [ ] Python models exist for `Get MC MAC Address` Control Command and Control Response.
- [ ] `Get MC MAC Address` response preserves address count and all MAC addresses as raw six-byte values.
- [ ] Codec CLI response encode subcommands accept MAC addresses and VLAN tags through repeated options.
- [ ] Human-readable Decode Output and JSON Decode Output render variable-length MAC and VLAN lists without losing count information.
- [ ] Regression tests cover zero-item, one-item, and multi-item variable-length responses.

## Blocked by

None - can start immediately
