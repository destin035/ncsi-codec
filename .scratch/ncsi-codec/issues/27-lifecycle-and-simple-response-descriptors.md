# Lifecycle and Simple Response Descriptors

Status: ready-for-agent
Category: architecture

## What to build

Move lifecycle-style empty-body **Control Commands** and simple **Control Responses** onto the **Payload Descriptor** seam. A completed slice should demonstrate that repeated empty body and response-result-only behavior is expressed once through descriptors and reused by the **NC-SI Codec** and **Codec CLI**.

## Acceptance criteria

- [ ] Lifecycle empty-body **Control Commands** encode and decode through descriptors without duplicating empty-body validation in command-specific branches.
- [ ] Simple **Control Responses** encode and decode through descriptors while preserving **Response Result** behavior.
- [ ] The **Codec CLI** derives names, encode subcommands, response parameters, **JSON Decode Output**, and **Human-readable Decode Output** for this payload group from descriptor metadata.
- [ ] Descriptor tests cover empty body validation, response-result body layout, and strict versus lenient body diagnostics for this group.
- [ ] Coverage tests can observe that the migrated lifecycle and simple response payloads have descriptors.

## Blocked by

- .scratch/ncsi-codec/issues/26-get-version-id-payload-descriptor-tracer.md
