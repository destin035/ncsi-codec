# Remove Ethernet Helpers

Accepted: Remove Ethernet wrapping and unwrapping from the public Python API and **Codec CLI** as a breaking boundary change. The project now treats **NC-SI Payloads** as its only wire artifact, while **Ethernet Frames**, VLAN tags, packet capture records, and link-layer transmission remain caller-owned concerns outside the codec.
