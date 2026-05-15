import pathlib
import subprocess
import sys
import unittest

import ncsi_codec


class PackagingAndDocsTests(unittest.TestCase):
    def test_project_exposes_ncsi_codec_console_script(self):
        pyproject = pathlib.Path("pyproject.toml").read_text(encoding="utf-8")

        self.assertIn('name = "ncsi-codec"', pyproject)
        self.assertIn('requires-python = ">=3.9"', pyproject)
        self.assertIn("[project.scripts]", pyproject)
        self.assertIn('ncsi-codec = "ncsi_codec.cli:main"', pyproject)

    def test_project_has_no_runtime_third_party_dependencies(self):
        pyproject = pathlib.Path("pyproject.toml").read_text(encoding="utf-8")

        self.assertIn("dependencies = []", pyproject)

    def test_top_level_public_exports_stay_small(self):
        self.assertEqual(
            set(ncsi_codec.__all__),
            {
                "ChannelId",
                "DecodedPayload",
                "DecodeError",
                "EncodeError",
                "InstanceId",
                "NcsiCodecError",
                "PackageId",
                "ValidationError",
                "WireChecksum",
                "decode_payload",
                "encode_payload",
            },
        )

    def test_package_modules_import_without_site_packages(self):
        script = """
import pathlib
import sys
import sysconfig

before = set(sys.modules)
import ncsi_codec

site_packages = pathlib.Path(sysconfig.get_paths()["purelib"]).resolve()
third_party_imports = []
for name, module in sys.modules.items():
    if name in before:
        continue
    module_file = getattr(module, "__file__", None)
    if module_file:
        module_path = pathlib.Path(module_file).resolve()
        if site_packages in module_path.parents:
            third_party_imports.append(str(module_path))

if third_party_imports:
    print("\\n".join(third_party_imports))
    raise SystemExit(1)
"""
        result = subprocess.run(
            [sys.executable, "-c", script],
            check=False,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )

        self.assertEqual(result.stdout, "")
        self.assertEqual(result.stderr, "")
        self.assertEqual(result.returncode, 0)

    def test_cli_does_not_expose_ethernet_subcommands(self):
        result = subprocess.run(
            [sys.executable, "-m", "ncsi_codec", "ethernet-unwrap", "--hex", "00"],
            check=False,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )

        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "")
        self.assertIn("invalid choice", result.stderr)
        self.assertIn("ethernet-unwrap", result.stderr)

    def test_readme_documents_current_api_and_cli_basics(self):
        readme = pathlib.Path("README.md").read_text(encoding="utf-8")

        self.assertIn("Python 3.9", readme)
        self.assertIn("standard-library-only", readme)
        self.assertIn("decode_payload", readme)
        self.assertIn("encode_payload", readme)
        self.assertIn("GetVersionIdCommand", readme)
        self.assertIn("ncsi-codec encode get-version-id", readme)
        self.assertIn("python -m ncsi_codec", readme)
        self.assertIn("ncsi-codec decode --hex", readme)
        self.assertIn("Command Encode Subcommand", readme)
        self.assertNotIn("Only the Get Version ID tracer is implemented so far", readme)

    def test_readme_documents_decode_modes_raw_fallback_checksum_and_oem(self):
        readme = pathlib.Path("README.md").read_text(encoding="utf-8")

        self.assertIn("Strict Decode", readme)
        self.assertIn("Lenient Decode", readme)
        self.assertIn("Validation Diagnostics", readme)
        self.assertIn("Raw Body", readme)
        self.assertIn("Checksum Override", readme)
        self.assertIn("checksum_override", readme)
        self.assertIn("OEM Envelope", readme)
        self.assertIn("IANA Enterprise Number", readme)
        self.assertIn("raw vendor-specific", readme)
        self.assertIn("OemControlCommand", readme)

    def test_readme_documents_complete_standard_command_scope_and_opaque_standard_bodies(self):
        readme = pathlib.Path("README.md").read_text(encoding="utf-8")

        self.assertIn("Complete Standard Control Command Set", readme)
        self.assertIn("Target Specification", readme)
        self.assertIn("PLDM-over-NC-SI-over-RBT", readme)
        self.assertIn("Opaque Standard Body", readme)
        self.assertIn("not parsed as PLDM protocol semantics", readme)
        self.assertIn("not Raw Body fallback", readme)
        self.assertIn("PldmRequestOverNcsiOverRbtCommand", readme)
        self.assertIn("query-pending-nc-pldm-request", readme)
        self.assertNotIn("Bring-up Command Set-only", readme)
        self.assertNotIn("Bring-up Command Set only", readme)

    def test_readme_documents_payload_only_transport_boundaries(self):
        readme = pathlib.Path("README.md").read_text(encoding="utf-8")

        self.assertIn("NC-SI Payload", readme)
        self.assertIn("Ethernet Frames are outside", readme)
        self.assertIn("no Ethernet frame wrapping or unwrapping", readme)
        self.assertIn("no transport client", readme)
        self.assertIn("no raw socket", readme)
        self.assertIn("no packet capture", readme)
        self.assertIn("no session management", readme)
        self.assertIn("no automatic Instance ID allocation", readme)
        self.assertNotIn("Ethernet Wrap", readme)
        self.assertNotIn("Ethernet Unwrap", readme)
        self.assertNotIn("wrap_ethernet_frame", readme)
        self.assertNotIn("unwrap_ethernet_frame", readme)
        self.assertNotIn("ethernet-wrap", readme)
        self.assertNotIn("ethernet-unwrap", readme)

    def test_protocol_reference_documents_common_wire_model(self):
        reference = pathlib.Path("docs/ncsi-protocol-reference.md").read_text(encoding="utf-8")
        reference_lower = reference.lower()

        self.assertIn("DMTF DSP0222 NC-SI 1.2.0", reference)
        self.assertIn("normative source", reference)
        self.assertIn("original implementation-oriented reference", reference)
        self.assertIn("does not copy DSP0222 prose or tables verbatim", reference)
        self.assertIn("NC-SI Payload", reference)
        self.assertIn("Ethernet Frame", reference)
        self.assertIn("client/session/hardware transport behavior is out of scope", reference_lower)
        self.assertIn("network byte order", reference)
        self.assertIn("hexadecimal", reference_lower)
        self.assertIn("Payload Length", reference)
        self.assertIn("Payload Body", reference)
        self.assertIn("Wire Checksum", reference)
        self.assertIn("ASCII byte-layout diagrams", reference)
        self.assertIn("style commonly used in RFCs", reference)
        self.assertIn("+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+", reference)
        self.assertIn("|     MC ID     |      Rev      |    Reserved   |  Instance ID  |", reference)
        self.assertIn("|  Packet Type  |    Channel    |        Payload Length         |", reference)
        self.assertIn("~                         Payload Body                          ~", reference)
        self.assertIn("|                         Wire Checksum                         |", reference)

    def test_protocol_reference_ascii_layout_blocks_are_aligned(self):
        reference = pathlib.Path("docs/ncsi-protocol-reference.md").read_text(encoding="utf-8")
        text_blocks = reference.split("```text\n")[1:]

        self.assertGreaterEqual(len(text_blocks), 3)
        for block in text_blocks:
            diagram = block.split("```", 1)[0]
            layout_lines = [
                line for line in diagram.splitlines() if line.startswith(("+", "|", "~"))
            ]
            line_lengths = {len(line) for line in layout_lines}

            self.assertEqual(line_lengths, {len(layout_lines[0])})

    def test_protocol_reference_indexes_complete_standard_control_command_set(self):
        reference = pathlib.Path("docs/ncsi-protocol-reference.md").read_text(encoding="utf-8")
        command_index = reference.split("## Complete Standard Control Command Set Opcode Index", 1)[1]
        command_index = command_index.split("## Command Family Field Layout Placeholders", 1)[0]

        self.assertIn("## Complete Standard Control Command Set Opcode Index", reference)
        self.assertIn(
            "| Family | Control Command | Command Opcode | Control Response Opcode | Description |",
            reference,
        )
        expected_entries = (
            ("Lifecycle", "Clear Initial State", "0x00", "0x80"),
            ("Lifecycle", "Select Package", "0x01", "0x81"),
            ("Lifecycle", "Deselect Package", "0x02", "0x82"),
            ("Lifecycle", "Enable Channel", "0x03", "0x83"),
            ("Lifecycle", "Disable Channel", "0x04", "0x84"),
            ("Lifecycle", "Reset Channel", "0x05", "0x85"),
            ("Network TX", "Enable Channel Network TX", "0x06", "0x86"),
            ("Network TX", "Disable Channel Network TX", "0x07", "0x87"),
            ("AEN Enablement", "AEN Enable", "0x08", "0x88"),
            ("Link", "Set Link", "0x09", "0x89"),
            ("Link", "Get Link Status", "0x0A", "0x8A"),
            ("VLAN", "Set VLAN Filter", "0x0B", "0x8B"),
            ("VLAN", "Enable VLAN", "0x0C", "0x8C"),
            ("VLAN", "Disable VLAN", "0x0D", "0x8D"),
            ("MAC/Filtering", "Set MAC Address", "0x0E", "0x8E"),
            ("MAC/Filtering", "Enable Broadcast Filtering", "0x10", "0x90"),
            ("MAC/Filtering", "Disable Broadcast Filtering", "0x11", "0x91"),
            ("MAC/Filtering", "Enable Global Multicast Filtering", "0x12", "0x92"),
            ("MAC/Filtering", "Disable Global Multicast Filtering", "0x13", "0x93"),
            ("Flow Control", "Set NC-SI Flow Control", "0x14", "0x94"),
            ("Discovery and Parameters", "Get Version ID", "0x15", "0x95"),
            ("Discovery and Parameters", "Get Capabilities", "0x16", "0x96"),
            ("Discovery and Parameters", "Get Parameters", "0x17", "0x97"),
            ("Statistics", "Get Controller Packet Statistics", "0x18", "0x98"),
            ("Statistics", "Get NC-SI Statistics", "0x19", "0x99"),
            ("Statistics", "Get NC-SI Pass-through Statistics", "0x1A", "0x9A"),
            ("Package Information", "Get Package Status", "0x1B", "0x9B"),
            ("OEM", "OEM", "0x50", "0xD0"),
            ("PLDM-over-NC-SI-over-RBT", "PLDM Request over NC-SI over RBT", "0x51", "0xD1"),
            ("Package Information", "Get Package UUID", "0x52", "0xD2"),
            ("PLDM-over-NC-SI-over-RBT", "Query Pending NC PLDM Request", "0x56", "0xD6"),
            ("PLDM-over-NC-SI-over-RBT", "Send NC PLDM Reply", "0x57", "0xD7"),
            ("MC MAC Address", "Get MC MAC Address", "0x58", "0xD8"),
        )
        for family, command, command_opcode, response_opcode in expected_entries:
            self.assertIn(
                "| %s | `%s` | `%s` | `%s` | "
                % (family, command, command_opcode, response_opcode),
                reference,
            )

        for family in (
            "Lifecycle",
            "Network TX",
            "AEN Enablement",
            "Link",
            "VLAN",
            "MAC/Filtering",
            "Statistics",
            "Package Information",
            "OEM",
            "PLDM-over-NC-SI-over-RBT",
            "MC MAC Address",
        ):
            self.assertIn("### %s Messages" % family, reference)

        self.assertIn("filled incrementally from the Target Specification", reference)
        self.assertIn("must use ASCII byte-layout diagrams", reference)
        self.assertNotIn("| Implementation Status |", command_index)
        self.assertNotIn("| ncsi-codec Support |", command_index)
        self.assertNotIn("Python API support", command_index)
        self.assertNotIn("CLI support", command_index)

    def test_protocol_reference_documents_aen_oem_and_opaque_standard_boundaries(self):
        reference = pathlib.Path("docs/ncsi-protocol-reference.md").read_text(encoding="utf-8")

        self.assertIn("## Asynchronous Event Notification Reference", reference)
        self.assertIn("standard AEN taxonomy", reference)
        self.assertIn("separate from the repository's current Modeled AEN Set", reference)
        self.assertIn("| AEN Type | Asynchronous Event Notification | Description |", reference)
        for aen_type, name in (
            ("0x00", "Link Status Change"),
            ("0x01", "Configuration Required"),
            ("0x02", "Host Network Controller Driver Status Change"),
        ):
            self.assertIn("| `%s` | `%s` |" % (aen_type, name), reference)
        self.assertIn("AEN payloads use packet type `0xFF`", reference)
        self.assertIn("shared AEN payload shape", reference)
        self.assertIn("Per-event ASCII field diagrams", reference)
        self.assertIn("AEN field layouts are reserved for incremental completion", reference)

        self.assertIn("## OEM Extension and OEM Envelope", reference)
        self.assertIn("OEM Extension", reference)
        self.assertIn("OEM Envelope", reference)
        self.assertIn("IANA Enterprise Number", reference)
        self.assertIn("24-bit", reference)
        self.assertIn("vendor-specific bytes remain uninterpreted", reference)
        self.assertIn("Raw Body", reference)

        self.assertIn("## Opaque Standard Body Messages", reference)
        self.assertIn("PLDM-over-NC-SI-over-RBT", reference)
        self.assertIn("standard NC-SI messages", reference)
        self.assertIn("Opaque Standard Body", reference)
        self.assertIn("not parsed as PLDM protocol semantics", reference)
        self.assertIn("not Raw Body fallback", reference)

    def test_protocol_reference_documents_validation_guidance_and_wire_examples(self):
        reference = pathlib.Path("docs/ncsi-protocol-reference.md").read_text(encoding="utf-8")

        self.assertIn("## Protocol Validation Guidance", reference)
        self.assertIn("checksum placement and calculation expectations", reference)
        self.assertIn("checksum is calculated over the NC-SI common header and Payload Body", reference)
        self.assertIn("not over an Ethernet Frame", reference)
        self.assertIn("Payload Length must be consistent", reference)
        self.assertIn("trailing bytes", reference)
        self.assertIn("reserved-field handling", reference)
        self.assertIn("illegal-value validation", reference)
        self.assertIn("Strict Decode", reference)
        self.assertIn("Lenient Decode", reference)
        self.assertIn("Validation Diagnostic", reference)
        self.assertNotIn("ValidationError", reference)
        self.assertNotIn("DecodeError", reference)

        self.assertIn("## Canonical Wire Examples", reference)
        self.assertIn("illustrative protocol examples", reference)
        self.assertIn("not exhaustive test-vector coverage", reference)
        expected_examples = (
            ("Control Command", "Get Version ID", "0001002a152200000000000000000000ffffeab3"),
            (
                "Control Response",
                "Get Version ID Response",
                "0001002a952200280000000000000000"
                "00000000010203000000000066772d312e30000000000000"
                "01020304123456789abcdef000000157fffcbcfc",
            ),
            ("Asynchronous Event Notification", "Configuration Required", "0001002aff220004000000000000000000000001ffff00ae"),
            ("Malformed", "Invalid checksum", "0001002a152200000000000000000000ffffea00"),
        )
        for kind, name, payload_hex in expected_examples:
            self.assertIn(kind, reference)
            self.assertIn(name, reference)
            self.assertIn(payload_hex, reference)

        self.assertIn("NC-SI Payload example", reference)
        self.assertIn("Wire Checksum", reference)

    def test_protocol_reference_separates_ncsi_codec_support_status_audit(self):
        reference = pathlib.Path("docs/ncsi-protocol-reference.md").read_text(encoding="utf-8")

        self.assertIn("## ncsi-codec Support Status Audit", reference)
        support_audit = reference.split("## ncsi-codec Support Status Audit", 1)[1]
        protocol_index = reference.split("## Complete Standard Control Command Set Opcode Index", 1)[1]
        protocol_index = protocol_index.split("## Command Family Field Layout Placeholders", 1)[0]

        self.assertIn("does not redefine protocol semantics", support_audit)
        self.assertIn("protocol reference first", support_audit)
        self.assertIn(
            "| Area | Protocol covered | Modeled | CLI encode | Decode | Tests | Gap |",
            support_audit,
        )
        for label in ("Protocol covered", "Modeled", "CLI encode", "Decode", "Tests", "Gap"):
            self.assertIn(label, support_audit)
        for area in (
            "Complete Standard Control Command Set",
            "Standard AEN handling",
            "OEM Envelope handling",
            "PLDM-over-NC-SI-over-RBT Opaque Standard Body handling",
        ):
            self.assertIn(area, support_audit)
        self.assertIn("PLDM/RBT Opaque Standard Body messages", support_audit)
        self.assertIn("Opaque Standard Body from Raw Body fallback", support_audit)
        self.assertIn("public Python models", support_audit)
        self.assertIn("parameterized Codec CLI encode subcommands", support_audit)
        self.assertIn("public decode behavior", support_audit)
        self.assertNotIn("_decode", support_audit)
        self.assertNotIn("_encode", support_audit)
        self.assertNotIn("| Protocol covered |", protocol_index)


if __name__ == "__main__":
    unittest.main()
