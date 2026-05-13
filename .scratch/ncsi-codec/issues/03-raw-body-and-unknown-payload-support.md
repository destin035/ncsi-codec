# Raw Body and Unknown Payload Support

Status: ready-for-agent

## Parent

.scratch/ncsi-codec/PRD.md

## What to build

Support wire-valid but unmodeled NC-SI Payloads without losing information. Unknown Control Commands, Control Responses, and Asynchronous Event Notifications should decode to structured envelopes with Raw Body bytes, preserve raw integer wire values, and be encodable through explicit raw paths in both the API and Codec CLI.

## Acceptance criteria

- [ ] Wire-valid unknown Control Commands decode successfully in Strict Decode with Raw Body.
- [ ] Wire-valid unknown Control Responses decode successfully in Strict Decode with Response Result where applicable and Raw Body.
- [ ] Wire-valid unknown Asynchronous Event Notifications decode successfully in Strict Decode with Raw Body.
- [ ] Known payloads with invalid known-body lengths still fail in Strict Decode rather than silently downgrading to Raw Body.
- [ ] Raw integer wire values are preserved separately from enum interpretation.
- [ ] Bitfield interpretation preserves raw values, known flags, and unknown masks where relevant to implemented payloads.
- [ ] API exposes explicit raw encode models or functions for unmodeled and deliberately malformed payloads.
- [ ] CLI exposes Raw Encode Subcommands or equivalent explicit low-level subcommands.
- [ ] Tests cover unknown command, response, and AEN decode; raw encode; unknown flag preservation; known-body length failures; and CLI/API equivalence.

## Blocked by

- .scratch/ncsi-codec/issues/01-get-version-id-codec-tracer.md
- .scratch/ncsi-codec/issues/02-strict-and-lenient-decode-behavior.md
