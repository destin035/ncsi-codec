# Migrate Ordinary Payload Descriptors To Payload Fields

Status: ready-for-agent
Category: architecture

## What to build

Migrate ordinary **Payload Descriptors** to **Payload Fields** so most strongly modeled **Control Commands**, **Control Responses**, and **Asynchronous Event Notifications** derive body behavior and presentation from one field description. Keep custom descriptor Implementation only where the payload is genuinely non-ordinary, such as **OEM Envelope**, **Opaque Standard Body**, or special variable-length behavior that cannot yet be expressed cleanly with **Payload Fields**.

## Acceptance criteria

- [ ] Ordinary fixed-layout **Control Commands** and **Control Responses** use **Payload Fields** rather than payload-specific encode/decode/render functions.
- [ ] Ordinary **Asynchronous Event Notifications** use **Payload Fields** where their body shape fits the field model.
- [ ] Custom descriptor Implementation remains only for documented non-ordinary payload shapes.
- [ ] Coverage tests prove every strongly modeled payload still has a descriptor and still crosses the descriptor seam.
- [ ] Obsolete tests that only protect old shallow helper functions are removed or rewritten through public codec, CLI, or descriptor behavior.

## Blocked by

- .scratch/ncsi-codec/issues/36-response-result-behind-payload-descriptor-seam.md
- .scratch/ncsi-codec/issues/37-reserved-and-count-fields-from-payload-fields.md
- .scratch/ncsi-codec/issues/38-decode-output-presentation-from-payload-fields.md
