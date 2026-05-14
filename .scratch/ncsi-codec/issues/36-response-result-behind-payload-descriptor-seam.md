# Response Result Behind Payload Descriptor Seam

Status: ready-for-agent
Category: architecture

## What to build

Move **Response Result** handling behind the **Payload Descriptor** seam for migrated **Control Responses**. Callers should not need to model response code and reason code as ordinary public body fields for those payloads; the descriptor should own their wire representation and decode presentation while preserving equivalent **NC-SI Codec** and **Codec CLI** behavior.

## Acceptance criteria

- [ ] A migrated **Control Response** public model no longer requires callers to pass `response_result` as an ordinary model field.
- [ ] Encoding still writes the response code and reason code according to the descriptor-owned behavior.
- [ ] Decoding still exposes response code and reason code in **JSON Decode Output** and **Human-readable Decode Output**.
- [ ] Strict and lenient decode behavior for malformed response-result-bearing bodies remains covered.

## Blocked by

- .scratch/ncsi-codec/issues/35-payload-field-control-response-tracer.md
