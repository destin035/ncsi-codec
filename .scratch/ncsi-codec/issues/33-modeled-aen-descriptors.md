# Modeled AEN Descriptors

Status: ready-for-human
Category: architecture

## What to build

Move the **Modeled AEN Set** onto **Payload Descriptor** schema so asynchronous event body layouts, semantic bitfields, names, and render metadata use the same seam as commands and responses. Unknown AEN types should continue to use codec-core **Raw Body** fallback.

## Acceptance criteria

- [x] Link status change, configuration required, and host network controller driver status change **Asynchronous Event Notification** bodies encode and decode through descriptors.
- [x] Semantic bitfield wrappers remain available for modeled AEN fields where they carry domain meaning.
- [x] Unknown AEN types still decode as **Raw Body** through codec core when their wire representation is valid.
- [x] The **Codec CLI** uses descriptor metadata for modeled AEN decode output.
- [x] Descriptor, codec, CLI, and coverage tests verify modeled and unknown AEN behavior.

## Blocked by

- .scratch/ncsi-codec/issues/26-get-version-id-payload-descriptor-tracer.md
