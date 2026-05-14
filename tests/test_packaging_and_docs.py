import pathlib
import sys
import sysconfig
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
                "EthernetFrameInfo",
                "InstanceId",
                "NcsiCodecError",
                "PackageId",
                "ValidationError",
                "WireChecksum",
                "decode_payload",
                "encode_payload",
                "unwrap_ethernet_frame",
                "wrap_ethernet_frame",
            },
        )

    def test_package_modules_import_without_site_packages(self):
        site_packages = pathlib.Path(sysconfig.get_paths()["purelib"]).resolve()
        imported_paths = []
        for module in list(sys.modules.values()):
            module_file = getattr(module, "__file__", None)
            if module_file:
                imported_paths.append(pathlib.Path(module_file).resolve())

        third_party_imports = [path for path in imported_paths if site_packages in path.parents]

        self.assertEqual(third_party_imports, [])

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

    def test_readme_documents_ethernet_helpers_and_boundaries(self):
        readme = pathlib.Path("README.md").read_text(encoding="utf-8")

        self.assertIn("Ethernet Wrap", readme)
        self.assertIn("Ethernet Unwrap", readme)
        self.assertIn("wrap_ethernet_frame", readme)
        self.assertIn("unwrap_ethernet_frame", readme)
        self.assertIn("ethernet-wrap", readme)
        self.assertIn("ethernet-unwrap", readme)
        self.assertIn("single 802.1Q VLAN", readme)
        self.assertIn("multi-tag", readme)
        self.assertIn("NC-SI Payload", readme)
        self.assertIn("Ethernet Frame", readme)
        self.assertIn("no transport client", readme)
        self.assertIn("no raw socket", readme)
        self.assertIn("no packet capture", readme)
        self.assertIn("no session management", readme)
        self.assertIn("no automatic Instance ID allocation", readme)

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


if __name__ == "__main__":
    unittest.main()
