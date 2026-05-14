# Variable-list Response Descriptors

Status: ready-for-agent
Category: architecture

## What to build

Move variable-list **Control Responses** onto **Payload Descriptor** schema so callers provide list fields while descriptors derive count fields on encode and validate observed count fields on decode. The slice should cover variable MAC address and VLAN tag bodies end-to-end through the **NC-SI Codec** and **Codec CLI**.

## Acceptance criteria

- [ ] Public models for migrated variable-list responses expose list fields without requiring callers to supply matching count fields for normal encode paths.
- [ ] Descriptors derive count fields during encode and validate or report **Validation Diagnostic** entries for inconsistent observed counts during decode.
- [ ] The **Codec CLI** accepts repeated list inputs and renders list values through descriptor metadata.
- [ ] Descriptor tests cover count derivation, observed count validation, wire order, and list element widths.
- [ ] Codec, CLI, and coverage tests verify the migrated variable-list payloads.

## Blocked by

- .scratch/ncsi-codec/issues/26-get-version-id-payload-descriptor-tracer.md
