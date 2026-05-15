import pathlib
import subprocess
import sys

import ncsi_codec

try:
    import tomllib
except ModuleNotFoundError:
    import tomli as tomllib


class PackagingAndDocsTests:
    def test_project_exposes_ncsi_codec_console_script(self):
        pyproject = pathlib.Path("pyproject.toml").read_text(encoding="utf-8")

        assert 'name = "ncsi-codec"' in pyproject
        assert 'requires-python = ">=3.9"' in pyproject
        assert "[project.scripts]" in pyproject
        assert 'ncsi-codec = "ncsi_codec.cli:main"' in pyproject

    def test_project_has_no_runtime_third_party_dependencies(self):
        pyproject = pathlib.Path("pyproject.toml").read_text(encoding="utf-8")

        assert "dependencies = []" in pyproject

    def test_project_uses_uv_managed_pytest_development_environment(self):
        pyproject = tomllib.loads(pathlib.Path("pyproject.toml").read_text(encoding="utf-8"))

        assert "pytest" in pyproject["dependency-groups"]["dev"]
        assert pyproject["tool"]["pytest"]["ini_options"]["testpaths"] == ["tests"]
        assert pyproject["tool"]["pytest"]["ini_options"]["python_classes"] == ["*Tests"]
        assert pathlib.Path(".python-version").read_text(encoding="utf-8").strip() == "3.9"

        uv_lock = pathlib.Path("uv.lock").read_text(encoding="utf-8")
        assert 'name = "pytest"' in uv_lock
        assert "[package.dev-dependencies]" in uv_lock

    def test_top_level_public_exports_stay_small(self):
        assert set(ncsi_codec.__all__) == \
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
            }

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

        assert result.stdout == ""
        assert result.stderr == ""
        assert result.returncode == 0

    def test_cli_does_not_expose_ethernet_subcommands(self):
        result = subprocess.run(
            [sys.executable, "-m", "ncsi_codec", "ethernet-unwrap", "--hex", "00"],
            check=False,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )

        assert result.returncode != 0
        assert result.stdout == ""
        assert "invalid choice" in result.stderr
        assert "ethernet-unwrap" in result.stderr

    def test_readme_documents_current_api_and_cli_basics(self):
        readme = pathlib.Path("README.md").read_text(encoding="utf-8")

        assert "Python 3.9" in readme
        assert "standard-library-only" in readme
        assert "decode_payload" in readme
        assert "encode_payload" in readme
        assert "GetVersionIdCommand" in readme
        assert "ncsi-codec encode get-version-id" in readme
        assert "python -m ncsi_codec" in readme
        assert "ncsi-codec decode --hex" in readme
        assert "Command Encode Subcommand" in readme
        assert "Only the Get Version ID tracer is implemented so far" not in readme

    def test_readme_documents_uv_pytest_development_entrypoint(self):
        readme = pathlib.Path("README.md").read_text(encoding="utf-8")

        assert "## Development" in readme
        assert "uv sync" in readme
        assert "uv run pytest" in readme

    def test_readme_documents_decode_modes_raw_fallback_checksum_and_oem(self):
        readme = pathlib.Path("README.md").read_text(encoding="utf-8")

        assert "Strict Decode" in readme
        assert "Lenient Decode" in readme
        assert "Validation Diagnostics" in readme
        assert "Raw Body" in readme
        assert "Checksum Override" in readme
        assert "checksum_override" in readme
        assert "OEM Envelope" in readme
        assert "IANA Enterprise Number" in readme
        assert "raw vendor-specific" in readme
        assert "OemControlCommand" in readme

    def test_readme_documents_complete_standard_command_scope_and_opaque_standard_bodies(self):
        readme = pathlib.Path("README.md").read_text(encoding="utf-8")

        assert "Complete Standard Control Command Set" in readme
        assert "Target Specification" in readme
        assert "PLDM-over-NC-SI-over-RBT" in readme
        assert "Opaque Standard Body" in readme
        assert "not parsed as PLDM protocol semantics" in readme
        assert "not Raw Body fallback" in readme
        assert "PldmRequestOverNcsiOverRbtCommand" in readme
        assert "query-pending-nc-pldm-request" in readme
        assert "Bring-up Command Set-only" not in readme
        assert "Bring-up Command Set only" not in readme

    def test_readme_documents_payload_only_transport_boundaries(self):
        readme = pathlib.Path("README.md").read_text(encoding="utf-8")

        assert "NC-SI Payload" in readme
        assert "Ethernet Frames are outside" in readme
        assert "no Ethernet frame wrapping or unwrapping" in readme
        assert "no transport client" in readme
        assert "no raw socket" in readme
        assert "no packet capture" in readme
        assert "no session management" in readme
        assert "no automatic Instance ID allocation" in readme
        assert "Ethernet Wrap" not in readme
        assert "Ethernet Unwrap" not in readme
        assert "wrap_ethernet_frame" not in readme
        assert "unwrap_ethernet_frame" not in readme
        assert "ethernet-wrap" not in readme
        assert "ethernet-unwrap" not in readme

    def test_protocol_reference_documents_common_wire_model(self):
        reference = pathlib.Path("docs/ncsi-protocol-reference.md").read_text(encoding="utf-8")
        reference_lower = reference.lower()

        assert "DMTF DSP0222 NC-SI 1.2.0" in reference
        assert "normative source" in reference
        assert "original implementation-oriented reference" in reference
        assert "does not copy DSP0222 prose or tables verbatim" in reference
        assert "NC-SI Payload" in reference
        assert "Ethernet Frame" in reference
        assert "client/session/hardware transport behavior is out of scope" in reference_lower
        assert "network byte order" in reference
        assert "hexadecimal" in reference_lower
        assert "Payload Length" in reference
        assert "Payload Body" in reference
        assert "Wire Checksum" in reference
        assert "ASCII byte-layout diagrams" in reference
        assert "style commonly used in RFCs" in reference
        assert "+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+" in reference
        assert "|     MC ID     |      Rev      |    Reserved   |  Instance ID  |" in reference
        assert "|  Packet Type  |    Channel    |        Payload Length         |" in reference
        assert "~                         Payload Body                          ~" in reference
        assert "|                         Wire Checksum                         |" in reference

    def test_protocol_reference_ascii_layout_blocks_are_aligned(self):
        reference = pathlib.Path("docs/ncsi-protocol-reference.md").read_text(encoding="utf-8")
        text_blocks = reference.split("```text\n")[1:]

        assert len(text_blocks) >= 3
        for block in text_blocks:
            diagram = block.split("```", 1)[0]
            layout_lines = [
                line for line in diagram.splitlines() if line.startswith(("+", "|", "~"))
            ]
            line_lengths = {len(line) for line in layout_lines}

            assert line_lengths == {len(layout_lines[0])}

    def test_protocol_reference_indexes_complete_standard_control_command_set(self):
        reference = pathlib.Path("docs/ncsi-protocol-reference.md").read_text(encoding="utf-8")
        command_index = reference.split("## Complete Standard Control Command Set Opcode Index", 1)[1]
        command_index = command_index.split("## Command Family Field Layout Placeholders", 1)[0]

        assert "## Complete Standard Control Command Set Opcode Index" in reference
        assert "| Family | Control Command | Command Opcode | Control Response Opcode | Description |" in \
            reference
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
            assert "| %s | `%s` | `%s` | `%s` | " \
                % (family, command, command_opcode, response_opcode) in \
                reference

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
            assert "### %s Messages" % family in reference

        assert "filled incrementally from the Target Specification" in reference
        assert "must use ASCII byte-layout diagrams" in reference
        assert "| Implementation Status |" not in command_index
        assert "| ncsi-codec Support |" not in command_index
        assert "Python API support" not in command_index
        assert "CLI support" not in command_index

    def test_protocol_reference_documents_aen_oem_and_opaque_standard_boundaries(self):
        reference = pathlib.Path("docs/ncsi-protocol-reference.md").read_text(encoding="utf-8")

        assert "## Asynchronous Event Notification Reference" in reference
        assert "standard AEN taxonomy" in reference
        assert "separate from the repository's current Modeled AEN Set" in reference
        assert "| AEN Type | Asynchronous Event Notification | Description |" in reference
        for aen_type, name in (
            ("0x00", "Link Status Change"),
            ("0x01", "Configuration Required"),
            ("0x02", "Host Network Controller Driver Status Change"),
        ):
            assert "| `%s` | `%s` |" % (aen_type, name) in reference
        assert "AEN payloads use packet type `0xFF`" in reference
        assert "shared AEN payload shape" in reference
        assert "Per-event ASCII field diagrams" in reference
        assert "AEN field layouts are reserved for incremental completion" in reference

        assert "## OEM Extension and OEM Envelope" in reference
        assert "OEM Extension" in reference
        assert "OEM Envelope" in reference
        assert "IANA Enterprise Number" in reference
        assert "24-bit" in reference
        assert "vendor-specific bytes remain uninterpreted" in reference
        assert "Raw Body" in reference

        assert "## Opaque Standard Body Messages" in reference
        assert "PLDM-over-NC-SI-over-RBT" in reference
        assert "standard NC-SI messages" in reference
        assert "Opaque Standard Body" in reference
        assert "not parsed as PLDM protocol semantics" in reference
        assert "not Raw Body fallback" in reference

    def test_protocol_reference_documents_validation_guidance_and_wire_examples(self):
        reference = pathlib.Path("docs/ncsi-protocol-reference.md").read_text(encoding="utf-8")

        assert "## Protocol Validation Guidance" in reference
        assert "checksum placement and calculation expectations" in reference
        assert "checksum is calculated over the NC-SI common header and Payload Body" in reference
        assert "not over an Ethernet Frame" in reference
        assert "Payload Length must be consistent" in reference
        assert "trailing bytes" in reference
        assert "reserved-field handling" in reference
        assert "illegal-value validation" in reference
        assert "Strict Decode" in reference
        assert "Lenient Decode" in reference
        assert "Validation Diagnostic" in reference
        assert "ValidationError" not in reference
        assert "DecodeError" not in reference

        assert "## Canonical Wire Examples" in reference
        assert "illustrative protocol examples" in reference
        assert "not exhaustive test-vector coverage" in reference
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
            assert kind in reference
            assert name in reference
            assert payload_hex in reference

        assert "NC-SI Payload example" in reference
        assert "Wire Checksum" in reference

    def test_protocol_reference_separates_ncsi_codec_support_status_audit(self):
        reference = pathlib.Path("docs/ncsi-protocol-reference.md").read_text(encoding="utf-8")

        assert "## ncsi-codec Support Status Audit" in reference
        support_audit = reference.split("## ncsi-codec Support Status Audit", 1)[1]
        protocol_index = reference.split("## Complete Standard Control Command Set Opcode Index", 1)[1]
        protocol_index = protocol_index.split("## Command Family Field Layout Placeholders", 1)[0]

        assert "does not redefine protocol semantics" in support_audit
        assert "protocol reference first" in support_audit
        assert "| Area | Protocol covered | Modeled | CLI encode | Decode | Tests | Gap |" in \
            support_audit
        for label in ("Protocol covered", "Modeled", "CLI encode", "Decode", "Tests", "Gap"):
            assert label in support_audit
        for area in (
            "Complete Standard Control Command Set",
            "Standard AEN handling",
            "OEM Envelope handling",
            "PLDM-over-NC-SI-over-RBT Opaque Standard Body handling",
        ):
            assert area in support_audit
        assert "PLDM/RBT Opaque Standard Body messages" in support_audit
        assert "Opaque Standard Body from Raw Body fallback" in support_audit
        assert "public Python models" in support_audit
        assert "parameterized Codec CLI encode subcommands" in support_audit
        assert "public decode behavior" in support_audit
        assert "_decode" not in support_audit
        assert "_encode" not in support_audit
        assert "| Protocol covered |" not in protocol_index
