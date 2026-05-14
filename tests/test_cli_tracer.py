import json
import subprocess
import sys
import unittest


class CliTracerTests(unittest.TestCase):
    def run_cli(self, *args):
        return subprocess.run(
            [sys.executable, "-m", "ncsi_codec", *args],
            check=False,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )

    def test_cli_help_lists_complete_standard_encode_subcommands(self):
        result = self.run_cli("encode", "--help")

        self.assertEqual(result.returncode, 0, result.stderr)
        expected_subcommands = (
            "clear-initial-state",
            "clear-initial-state-response",
            "select-package",
            "select-package-response",
            "deselect-package",
            "deselect-package-response",
            "enable-channel",
            "enable-channel-response",
            "disable-channel",
            "disable-channel-response",
            "reset-channel",
            "reset-channel-response",
            "enable-channel-network-tx",
            "enable-channel-network-tx-response",
            "disable-channel-network-tx",
            "disable-channel-network-tx-response",
            "aen-enable",
            "aen-enable-response",
            "set-link",
            "set-link-response",
            "get-link-status",
            "get-link-status-response",
            "set-vlan-filter",
            "set-vlan-filter-response",
            "enable-vlan",
            "enable-vlan-response",
            "disable-vlan",
            "disable-vlan-response",
            "set-mac-address",
            "set-mac-address-response",
            "enable-broadcast-filtering",
            "enable-broadcast-filtering-response",
            "disable-broadcast-filtering",
            "disable-broadcast-filtering-response",
            "enable-global-multicast-filtering",
            "enable-global-multicast-filtering-response",
            "disable-global-multicast-filtering",
            "disable-global-multicast-filtering-response",
            "set-ncsi-flow-control",
            "set-ncsi-flow-control-response",
            "get-version-id",
            "get-version-id-response",
            "get-capabilities",
            "get-capabilities-response",
            "get-parameters",
            "get-parameters-response",
            "get-controller-packet-statistics",
            "get-controller-packet-statistics-response",
            "get-ncsi-statistics",
            "get-ncsi-statistics-response",
            "get-ncsi-pass-through-statistics",
            "get-ncsi-pass-through-statistics-response",
            "get-package-status",
            "get-package-status-response",
            "oem-command",
            "oem-response",
            "pldm-request-over-ncsi-over-rbt",
            "pldm-request-over-ncsi-over-rbt-response",
            "get-package-uuid",
            "get-package-uuid-response",
            "query-pending-nc-pldm-request",
            "query-pending-nc-pldm-request-response",
            "send-nc-pldm-reply",
            "send-nc-pldm-reply-response",
            "get-mc-mac-address",
            "get-mc-mac-address-response",
        )
        for subcommand in expected_subcommands:
            with self.subTest(subcommand=subcommand):
                self.assertIn(subcommand, result.stdout)

    def test_cli_encodes_newly_exposed_standard_responses(self):
        examples = [
            (
                (
                    "select-package-response",
                    "--response-code",
                    "0",
                    "--reason-code",
                    "0",
                ),
                "0001002a81220004000000000000000000000000ffff7eaf",
            ),
            (
                (
                    "get-link-status-response",
                    "--response-code",
                    "0",
                    "--reason-code",
                    "0",
                    "--link-status",
                    "0x80000001",
                    "--other-indications",
                    "0x40000000",
                    "--oem-link-status",
                    "0x12345678",
                ),
                "0001002a8a220010000000000000000000000000800000014000000012345678fffe4cf6",
            ),
        ]
        for command_args, expected_hex in examples:
            with self.subTest(command=command_args[0]):
                result = self.run_cli(
                    "encode",
                    *command_args,
                    "--package-id",
                    "1",
                    "--channel-id",
                    "2",
                    "--instance-id",
                    "42",
                )

                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(result.stdout.strip(), expected_hex)

    def test_cli_encodes_get_version_id_command_as_normalized_hex(self):
        result = self.run_cli(
            "encode",
            "get-version-id",
            "--package-id",
            "1",
            "--channel-id",
            "2",
            "--instance-id",
            "42",
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            result.stdout.strip(),
            "0001002a152200000000000000000000ffffeab3",
        )
        self.assertEqual(result.stderr, "")

    def test_cli_encode_supports_explicit_checksum_override(self):
        result = self.run_cli(
            "encode",
            "get-version-id",
            "--package-id",
            "1",
            "--channel-id",
            "2",
            "--instance-id",
            "42",
            "--checksum-override",
            "0x12345678",
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            result.stdout.strip(),
            "0001002a15220000000000000000000012345678",
        )

    def test_cli_encodes_lifecycle_commands_as_normalized_hex(self):
        examples = [
            (
                ("clear-initial-state",),
                "0001002a002200000000000000000000ffffffb3",
            ),
            (
                ("select-package", "--hardware-arbitration", "1"),
                "0001002a01220004000000000000000000000001fffffeae",
            ),
            (
                ("deselect-package",),
                "0001002a022200000000000000000000fffffdb3",
            ),
            (
                ("enable-channel",),
                "0001002a032200000000000000000000fffffcb3",
            ),
            (
                ("disable-channel", "--allow-link-down", "1"),
                "0001002a04220004000000000000000000000001fffffbae",
            ),
            (
                ("reset-channel",),
                "0001002a05220004000000000000000000000000fffffaaf",
            ),
        ]
        for command_args, expected_hex in examples:
            with self.subTest(command=command_args[0]):
                result = self.run_cli(
                    "encode",
                    *command_args,
                    "--package-id",
                    "1",
                    "--channel-id",
                    "2",
                    "--instance-id",
                    "42",
                )

                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(result.stdout.strip(), expected_hex)

    def test_cli_encodes_link_tx_and_aen_commands_as_normalized_hex(self):
        examples = [
            (
                ("set-link", "--link-mode", "1", "--oem-link-mode", "2"),
                "0001002a0922000800000000000000000000000100000002fffff6a8",
            ),
            (
                ("get-link-status",),
                "0001002a0a2200000000000000000000fffff5b3",
            ),
            (
                ("disable-channel-network-tx",),
                "0001002a072200000000000000000000fffff8b3",
            ),
            (
                ("enable-channel-network-tx",),
                "0001002a062200000000000000000000fffff9b3",
            ),
            (
                ("aen-enable", "--mc-id", "5", "--mode", "0x80000007"),
                "0001002a0822000800000000000000000000000580000007ffff779f",
            ),
        ]
        for command_args, expected_hex in examples:
            with self.subTest(command=command_args[0]):
                result = self.run_cli(
                    "encode",
                    *command_args,
                    "--package-id",
                    "1",
                    "--channel-id",
                    "2",
                    "--instance-id",
                    "42",
                )

                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(result.stdout.strip(), expected_hex)

    def test_cli_encodes_vlan_commands_and_responses_as_normalized_hex(self):
        examples = [
            (
                ("set-vlan-filter", "--vlan-id", "0x1234", "--filter-index", "5", "--enable", "1"),
                "0001002a0b22000800000000000000000000123400000501ffffdd76",
            ),
            (
                ("enable-vlan", "--mode", "3"),
                "0001002a0c220004000000000000000000000003fffff3ac",
            ),
            (
                ("disable-vlan",),
                "0001002a0d2200000000000000000000fffff2b3",
            ),
            (
                ("set-vlan-filter-response", "--response-code", "1", "--reason-code", "2"),
                "0001002a8b220004000000000000000000010002ffff74ac",
            ),
            (
                ("enable-vlan-response", "--response-code", "1", "--reason-code", "2"),
                "0001002a8c220004000000000000000000010002ffff73ac",
            ),
            (
                ("disable-vlan-response", "--response-code", "1", "--reason-code", "2"),
                "0001002a8d220004000000000000000000010002ffff72ac",
            ),
        ]
        for command_args, expected_hex in examples:
            with self.subTest(command=command_args[0]):
                result = self.run_cli(
                    "encode",
                    *command_args,
                    "--package-id",
                    "1",
                    "--channel-id",
                    "2",
                    "--instance-id",
                    "42",
                )

                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(result.stdout.strip(), expected_hex)

    def test_cli_encodes_mac_and_filter_commands_as_normalized_hex(self):
        examples = [
            (
                (
                    "set-mac-address",
                    "--mac-address",
                    "0a:0b:0c:0d:0e:0f",
                    "--mac-address-index",
                    "5",
                    "--address-type-and-operation",
                    "1",
                ),
                "0001002a0e22000800000000000000000a0b0c0d0e0f0501ffffc883",
            ),
            (
                ("enable-broadcast-filtering", "--mode", "0x11223344"),
                "0001002a10220004000000000000000011223344ffffab49",
            ),
            (
                ("disable-broadcast-filtering",),
                "0001002a112200000000000000000000ffffeeb3",
            ),
            (
                ("enable-global-multicast-filtering", "--mode", "0x55667788"),
                "0001002a12220004000000000000000055667788ffff20c1",
            ),
            (
                ("disable-global-multicast-filtering",),
                "0001002a132200000000000000000000ffffecb3",
            ),
        ]
        for command_args, expected_hex in examples:
            with self.subTest(command=command_args[0]):
                result = self.run_cli(
                    "encode",
                    *command_args,
                    "--package-id",
                    "1",
                    "--channel-id",
                    "2",
                    "--instance-id",
                    "42",
                )

                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(result.stdout.strip(), expected_hex)

    def test_cli_encodes_mac_and_filter_responses_as_normalized_hex(self):
        examples = [
            (
                ("set-mac-address-response", "--response-code", "1", "--reason-code", "2"),
                "0001002a8e220004000000000000000000010002ffff71ac",
            ),
            (
                ("enable-broadcast-filtering-response", "--response-code", "1", "--reason-code", "2"),
                "0001002a90220004000000000000000000010002ffff6fac",
            ),
            (
                ("disable-broadcast-filtering-response", "--response-code", "1", "--reason-code", "2"),
                "0001002a91220004000000000000000000010002ffff6eac",
            ),
            (
                ("enable-global-multicast-filtering-response", "--response-code", "1", "--reason-code", "2"),
                "0001002a92220004000000000000000000010002ffff6dac",
            ),
            (
                ("disable-global-multicast-filtering-response", "--response-code", "1", "--reason-code", "2"),
                "0001002a93220004000000000000000000010002ffff6cac",
            ),
        ]
        for command_args, expected_hex in examples:
            with self.subTest(command=command_args[0]):
                result = self.run_cli(
                    "encode",
                    *command_args,
                    "--package-id",
                    "1",
                    "--channel-id",
                    "2",
                    "--instance-id",
                    "42",
                )

                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(result.stdout.strip(), expected_hex)

    def test_cli_encodes_flow_control_command_and_response_as_normalized_hex(self):
        examples = [
            (
                ("set-ncsi-flow-control", "--mode", "3"),
                "0001002a14220004000000000000000000000003ffffebac",
            ),
            (
                ("set-ncsi-flow-control-response", "--response-code", "1", "--reason-code", "2"),
                "0001002a94220004000000000000000000010002ffff6bac",
            ),
        ]
        for command_args, expected_hex in examples:
            with self.subTest(command=command_args[0]):
                result = self.run_cli(
                    "encode",
                    *command_args,
                    "--package-id",
                    "1",
                    "--channel-id",
                    "2",
                    "--instance-id",
                    "42",
                )

                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(result.stdout.strip(), expected_hex)

    def test_cli_encodes_statistics_commands_as_normalized_hex(self):
        examples = [
            (
                "get-controller-packet-statistics",
                "0001002a182200000000000000000000ffffe7b3",
            ),
            (
                "get-ncsi-statistics",
                "0001002a192200000000000000000000ffffe6b3",
            ),
            (
                "get-ncsi-pass-through-statistics",
                "0001002a1a2200000000000000000000ffffe5b3",
            ),
            (
                "get-package-status",
                "0001002a1b2200000000000000000000ffffe4b3",
            ),
            (
                "get-package-uuid",
                "0001002a522200000000000000000000ffffadb3",
            ),
            (
                "get-mc-mac-address",
                "0001002a582200000000000000000000ffffa7b3",
            ),
        ]
        for command, expected_hex in examples:
            with self.subTest(command=command):
                result = self.run_cli(
                    "encode",
                    command,
                    "--package-id",
                    "1",
                    "--channel-id",
                    "2",
                    "--instance-id",
                    "42",
                )

                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(result.stdout.strip(), expected_hex)

    def test_cli_encodes_package_status_and_uuid_responses_as_normalized_hex(self):
        examples = [
            (
                (
                    "get-package-status-response",
                    "--response-code",
                    "0",
                    "--reason-code",
                    "0",
                    "--hardware-arbitration-status",
                    "0x11223344",
                ),
                "0001002a9b22000800000000000000000000000011223344ffff2045",
            ),
            (
                (
                    "get-package-uuid-response",
                    "--response-code",
                    "0",
                    "--reason-code",
                    "0",
                    "--uuid",
                    "00112233445566778899aabbccddeeff",
                ),
                "0001002ad22200140000000000000000"
                "0000000000112233445566778899aabbccddeefffffb715f",
            ),
        ]
        for command_args, expected_hex in examples:
            with self.subTest(command=command_args[0]):
                result = self.run_cli(
                    "encode",
                    *command_args,
                    "--package-id",
                    "1",
                    "--channel-id",
                    "2",
                    "--instance-id",
                    "42",
                )

                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(result.stdout.strip(), expected_hex)

    def test_cli_encodes_pass_through_statistics_response_as_normalized_hex(self):
        result = self.run_cli(
            "encode",
            "get-ncsi-pass-through-statistics-response",
            "--package-id",
            "1",
            "--channel-id",
            "2",
            "--instance-id",
            "42",
            "--response-code",
            "0",
            "--reason-code",
            "0",
            "--tx-packets",
            "1",
            "--tx-dropped-packets",
            "2",
            "--tx-channel-errors",
            "3",
            "--tx-undersize-errors",
            "4",
            "--rx-packets",
            "5",
            "--rx-dropped-packets",
            "6",
            "--rx-channel-errors",
            "7",
            "--rx-undersize-errors",
            "8",
            "--rx-oversize-errors",
            "9",
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            result.stdout.strip(),
            "0001002a9a2200280000000000000000"
            "0000000000000001000000020000000300000004"
            "0000000500000006000000070000000800000009ffff655e",
        )

    def test_cli_encodes_get_parameters_response_with_repeated_lists_as_normalized_hex(self):
        result = self.run_cli(
            "encode",
            "get-parameters-response",
            "--package-id",
            "1",
            "--channel-id",
            "2",
            "--instance-id",
            "42",
            "--response-code",
            "0",
            "--reason-code",
            "0",
            "--mac-address-count",
            "2",
            "--mac-address-enable-flags",
            "0xa5",
            "--vlan-tag-count",
            "2",
            "--vlan-tag-enable-flags",
            "0x0003",
            "--link-mode",
            "0x00010001",
            "--broadcast-filter-mode",
            "0x00010203",
            "--valid-modes",
            "0x04000001",
            "--vlan-mode",
            "5",
            "--flow-control-mode",
            "6",
            "--aen-control-mode",
            "0x00000009",
            "--mac-address",
            "0a:0b:0c:0d:0e:0f",
            "--mac-address",
            "1a:1b:1c:1d:1e:1f",
            "--vlan-tag",
            "0x1234",
            "--vlan-tag",
            "0x5678",
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            result.stdout.strip(),
            "0001002a972200300000000000000000"
            "00000000020000a5020000030001000100010203"
            "0400000105060000000000090a0b0c0d0e0f"
            "1a1b1c1d1e1f12345678fffe779b",
        )

    def test_cli_encodes_get_mc_mac_address_response_with_repeated_addresses_as_normalized_hex(self):
        result = self.run_cli(
            "encode",
            "get-mc-mac-address-response",
            "--package-id",
            "1",
            "--channel-id",
            "2",
            "--instance-id",
            "42",
            "--response-code",
            "0",
            "--reason-code",
            "0",
            "--address-count",
            "2",
            "--mac-address",
            "0a:0b:0c:0d:0e:0f",
            "--mac-address",
            "1a:1b:1c:1d:1e:1f",
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            result.stdout.strip(),
            "0001002ad82200140000000000000000"
            "00000000020000000a0b0c0d0e0f1a1b1c1d1e1ffffead21",
        )

    def test_cli_encodes_link_status_change_aen_as_normalized_hex(self):
        result = self.run_cli(
            "encode",
            "link-status-change-aen",
            "--package-id",
            "1",
            "--channel-id",
            "2",
            "--instance-id",
            "42",
            "--link-status",
            "0x80000001",
            "--oem-link-status",
            "0x11223344",
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), "0001002aff22000c0000000000000000000000008000000111223344fffe3c40")

    def test_cli_encodes_configuration_required_aen_as_normalized_hex(self):
        result = self.run_cli(
            "encode",
            "configuration-required-aen",
            "--package-id",
            "1",
            "--channel-id",
            "2",
            "--instance-id",
            "42",
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), "0001002aff220004000000000000000000000001ffff00ae")

    def test_cli_encodes_host_driver_status_change_aen_as_normalized_hex(self):
        result = self.run_cli(
            "encode",
            "host-driver-status-change-aen",
            "--package-id",
            "1",
            "--channel-id",
            "2",
            "--instance-id",
            "42",
            "--host-driver-status",
            "0x80000001",
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), "0001002aff22000800000000000000000000000280000001fffe80a8")

    def test_cli_encodes_oem_command_as_normalized_hex(self):
        result = self.run_cli(
            "encode",
            "oem-command",
            "--package-id",
            "1",
            "--channel-id",
            "2",
            "--instance-id",
            "42",
            "--iana-enterprise-number",
            "0x112233",
            "--body",
            "deadbeef",
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), "0001002a50220008000000000000000000112233deadbeeffffdefcb")

    def test_cli_encodes_oem_response_as_normalized_hex(self):
        result = self.run_cli(
            "encode",
            "oem-response",
            "--package-id",
            "1",
            "--channel-id",
            "2",
            "--instance-id",
            "42",
            "--response-code",
            "1",
            "--reason-code",
            "2",
            "--iana-enterprise-number",
            "1122867",
            "--body",
            "cafebabe",
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), "0001002ad022000c00000000000000000001000200112233cafebabefffd87a4")

    def test_cli_encodes_pldm_request_over_ncsi_over_rbt_command_as_normalized_hex(self):
        result = self.run_cli(
            "encode",
            "pldm-request-over-ncsi-over-rbt",
            "--package-id",
            "1",
            "--channel-id",
            "2",
            "--instance-id",
            "42",
            "--opaque-body",
            "80010203deadbe",
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), "0001002a51220007000000000000000080010203deadbe00fffd8ffb")

    def test_cli_encodes_pldm_rbt_messages_as_normalized_hex(self):
        examples = [
            (
                (
                    "pldm-request-over-ncsi-over-rbt-response",
                    "--response-code",
                    "0",
                    "--reason-code",
                    "0",
                    "--opaque-body",
                    "8001020300cafeba",
                ),
                "0001002ad122000c0000000000000000000000008001020300cafebafffdad1f",
            ),
            (
                ("query-pending-nc-pldm-request",),
                "0001002a562200000000000000000000ffffa9b3",
            ),
            (
                (
                    "query-pending-nc-pldm-request-response",
                    "--response-code",
                    "0",
                    "--reason-code",
                    "0",
                    "--opaque-body",
                    "",
                ),
                "0001002ad6220004000000000000000000000000ffff29af",
            ),
            (
                (
                    "send-nc-pldm-reply",
                    "--opaque-body",
                    "8001020300cafeba",
                ),
                "0001002a5722000800000000000000008001020300cafebafffe2723",
            ),
            (
                (
                    "send-nc-pldm-reply-response",
                    "--response-code",
                    "0",
                    "--reason-code",
                    "0",
                    "--pending-request",
                    "1",
                ),
                "0001002ad722000800000000000000000000000000000001ffff28aa",
            ),
        ]
        for command_args, expected_hex in examples:
            with self.subTest(command=command_args[0]):
                result = self.run_cli(
                    "encode",
                    *command_args,
                    "--package-id",
                    "1",
                    "--channel-id",
                    "2",
                    "--instance-id",
                    "42",
                )

                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(result.stdout.strip(), expected_hex)

    def test_cli_encodes_get_capabilities_command_as_normalized_hex(self):
        result = self.run_cli(
            "encode",
            "get-capabilities",
            "--package-id",
            "1",
            "--channel-id",
            "2",
            "--instance-id",
            "42",
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            result.stdout.strip(),
            "0001002a162200000000000000000000ffffe9b3",
        )

    def test_cli_encodes_get_parameters_command_as_normalized_hex(self):
        result = self.run_cli(
            "encode",
            "get-parameters",
            "--package-id",
            "1",
            "--channel-id",
            "2",
            "--instance-id",
            "42",
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            result.stdout.strip(),
            "0001002a172200000000000000000000ffffe8b3",
        )

    def test_cli_encodes_raw_command(self):
        result = self.run_cli(
            "encode",
            "raw-command",
            "--type",
            "0x30",
            "--package-id",
            "1",
            "--channel-id",
            "2",
            "--instance-id",
            "42",
            "--body",
            "de ad be ef",
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            result.stdout.strip(),
            "0001002a302200040000000000000000deadbeeffffe3213",
        )

    def test_cli_encodes_raw_response(self):
        result = self.run_cli(
            "encode",
            "raw-response",
            "--type",
            "0xb0",
            "--package-id",
            "1",
            "--channel-id",
            "2",
            "--instance-id",
            "42",
            "--response-code",
            "1",
            "--reason-code",
            "2",
            "--body",
            "deadbeef",
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            result.stdout.strip(),
            "0001002ab0220008000000000000000000010002deadbeeffffdb20c",
        )

    def test_cli_encodes_raw_aen(self):
        result = self.run_cli(
            "encode",
            "raw-aen",
            "--aen-type",
            "0x99",
            "--package-id",
            "1",
            "--channel-id",
            "2",
            "--instance-id",
            "42",
            "--body",
            "aabbccdd",
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            result.stdout.strip(),
            "0001002aff220008000000000000000000000099aabbccddfffd887a",
        )

    def test_cli_decodes_get_version_id_command_as_json(self):
        result = self.run_cli(
            "decode",
            "--hex",
            "0001002a152200000000000000000000ffffeab3",
            "--json",
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        decoded = json.loads(result.stdout)
        self.assertEqual(decoded["kind"], "control_command")
        self.assertEqual(decoded["name"], "Get Version ID")
        self.assertEqual(decoded["package_id"], 1)
        self.assertEqual(decoded["channel_id"], 2)
        self.assertEqual(decoded["instance_id"], 42)
        self.assertEqual(decoded["wire_checksum"]["hex"], "ffffeab3")
        self.assertTrue(decoded["wire_checksum"]["valid"])
        self.assertEqual(decoded["raw_hex"], "0001002a152200000000000000000000ffffeab3")

    def test_cli_decodes_get_version_id_command_as_human_readable_output(self):
        result = self.run_cli(
            "decode",
            "--hex",
            "0001002a152200000000000000000000ffffeab3",
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Control Command: Get Version ID", result.stdout)
        self.assertIn("Package ID: 1", result.stdout)
        self.assertIn("Channel ID: 2", result.stdout)
        self.assertIn("Instance ID: 42", result.stdout)
        self.assertIn("Wire Checksum: 0xffffeab3 (valid)", result.stdout)

    def test_cli_decodes_pldm_rbt_command_as_json_with_opaque_standard_body(self):
        result = self.run_cli(
            "decode",
            "--hex",
            "0001002a51220007000000000000000080010203deadbe00fffd8ffb",
            "--json",
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        decoded = json.loads(result.stdout)
        self.assertEqual(decoded["kind"], "control_command")
        self.assertEqual(decoded["name"], "PLDM Request over NC-SI over RBT")
        self.assertEqual(decoded["body_kind"], "opaque_standard_body")
        self.assertEqual(decoded["opaque_body_hex"], "80010203deadbe")
        self.assertNotEqual(decoded["kind"], "raw_payload")

    def test_cli_decodes_pldm_rbt_response_as_human_readable_output(self):
        result = self.run_cli(
            "decode",
            "--hex",
            "0001002ad122000c0000000000000000000000008001020300cafebafffdad1f",
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Control Response: PLDM Request over NC-SI over RBT", result.stdout)
        self.assertIn("Opaque Standard Body: 8001020300cafeba", result.stdout)
        self.assertIn("Response Code: 0", result.stdout)
        self.assertIn("Wire Checksum: 0xfffdad1f (valid)", result.stdout)

    def test_cli_decodes_query_pending_nc_pldm_request_command_as_json(self):
        result = self.run_cli(
            "decode",
            "--hex",
            "0001002a562200000000000000000000ffffa9b3",
            "--json",
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        decoded = json.loads(result.stdout)
        self.assertEqual(decoded["kind"], "control_command")
        self.assertEqual(decoded["name"], "Query Pending NC PLDM Request")
        self.assertNotEqual(decoded["kind"], "raw_payload")

    def test_cli_decodes_send_nc_pldm_reply_response_as_json(self):
        result = self.run_cli(
            "decode",
            "--hex",
            "0001002ad722000800000000000000000000000000000001ffff28aa",
            "--json",
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        decoded = json.loads(result.stdout)
        self.assertEqual(decoded["kind"], "control_response")
        self.assertEqual(decoded["name"], "Send NC PLDM Reply")
        self.assertEqual(decoded["response_result"], {"code": 0, "reason": 0})
        self.assertEqual(decoded["pending_request"], 1)
        self.assertNotEqual(decoded["kind"], "raw_payload")

    def test_cli_decodes_lifecycle_command_as_json(self):
        result = self.run_cli(
            "decode",
            "--hex",
            "0001002a01220004000000000000000000000001fffffeae",
            "--json",
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        decoded = json.loads(result.stdout)
        self.assertEqual(decoded["kind"], "control_command")
        self.assertEqual(decoded["name"], "Select Package")
        self.assertEqual(decoded["hardware_arbitration"], 1)
        self.assertTrue(decoded["wire_checksum"]["valid"])

    def test_cli_decodes_lifecycle_response_as_json(self):
        result = self.run_cli(
            "decode",
            "--hex",
            "0001002a84220004000000000000000000010002ffff7bac",
            "--json",
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        decoded = json.loads(result.stdout)
        self.assertEqual(decoded["kind"], "control_response")
        self.assertEqual(decoded["name"], "Disable Channel")
        self.assertEqual(decoded["response_result"], {"code": 1, "reason": 2})
        self.assertTrue(decoded["wire_checksum"]["valid"])

    def test_cli_decodes_lifecycle_response_as_human_readable_output(self):
        result = self.run_cli(
            "decode",
            "--hex",
            "0001002a84220004000000000000000000010002ffff7bac",
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Control Response: Disable Channel", result.stdout)
        self.assertIn("Response Code: 1", result.stdout)
        self.assertIn("Reason Code: 2", result.stdout)
        self.assertIn("Wire Checksum: 0xffff7bac (valid)", result.stdout)

    def test_cli_decodes_get_link_status_response_with_bitfields_as_json(self):
        result = self.run_cli(
            "decode",
            "--hex",
            "0001002a8a2200100000000000000000"
            "00000000800000014000000012345678fffe4cf6",
            "--json",
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        decoded = json.loads(result.stdout)
        self.assertEqual(decoded["kind"], "control_response")
        self.assertEqual(decoded["name"], "Get Link Status")
        self.assertEqual(decoded["link_status"], {
            "raw": 0x80000001,
            "known_flags": ["link_up"],
            "unknown_mask": 0x80000000,
        })
        self.assertEqual(decoded["other_indications"], 0x40000000)
        self.assertEqual(decoded["oem_link_status"], 0x12345678)
        self.assertTrue(decoded["wire_checksum"]["valid"])

    def test_cli_decodes_aen_enable_command_with_bitfields_as_json(self):
        result = self.run_cli(
            "decode",
            "--hex",
            "0001002a0822000800000000000000000000000580000007ffff779f",
            "--json",
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        decoded = json.loads(result.stdout)
        self.assertEqual(decoded["kind"], "control_command")
        self.assertEqual(decoded["name"], "AEN Enable")
        self.assertEqual(decoded["mc_id"], 5)
        self.assertEqual(decoded["mode"], {
            "raw": 0x80000007,
            "known_flags": ["link_status_change", "configuration_required", "host_driver_status_change"],
            "unknown_mask": 0x80000000,
        })

    def test_cli_decodes_set_vlan_filter_command_as_json(self):
        result = self.run_cli(
            "decode",
            "--hex",
            "0001002a0b22000800000000000000000000123400000501ffffdd76",
            "--json",
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        decoded = json.loads(result.stdout)
        self.assertEqual(decoded["kind"], "control_command")
        self.assertEqual(decoded["name"], "Set VLAN Filter")
        self.assertEqual(decoded["vlan_id"], 0x1234)
        self.assertEqual(decoded["filter_index"], 5)
        self.assertEqual(decoded["enable"], 1)
        self.assertTrue(decoded["wire_checksum"]["valid"])

    def test_cli_decodes_set_mac_address_command_as_json(self):
        result = self.run_cli(
            "decode",
            "--hex",
            "0001002a0e22000800000000000000000a0b0c0d0e0f0501ffffc883",
            "--json",
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        decoded = json.loads(result.stdout)
        self.assertEqual(decoded["kind"], "control_command")
        self.assertEqual(decoded["name"], "Set MAC Address")
        self.assertEqual(decoded["mac_address_hex"], "0a0b0c0d0e0f")
        self.assertEqual(decoded["mac_address_index"], 5)
        self.assertEqual(decoded["address_type_and_operation"], 1)
        self.assertTrue(decoded["wire_checksum"]["valid"])

    def test_cli_decodes_enable_broadcast_filtering_as_human_readable_output(self):
        result = self.run_cli(
            "decode",
            "--hex",
            "0001002a10220004000000000000000011223344ffffab49",
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Control Command: Enable Broadcast Filtering", result.stdout)
        self.assertIn("Broadcast Filtering Mode: 0x11223344", result.stdout)
        self.assertIn("Wire Checksum: 0xffffab49 (valid)", result.stdout)

    def test_cli_decodes_filter_response_as_json(self):
        result = self.run_cli(
            "decode",
            "--hex",
            "0001002a92220004000000000000000000010002ffff6dac",
            "--json",
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        decoded = json.loads(result.stdout)
        self.assertEqual(decoded["kind"], "control_response")
        self.assertEqual(decoded["name"], "Enable Global Multicast Filtering")
        self.assertEqual(decoded["response_result"], {"code": 1, "reason": 2})
        self.assertTrue(decoded["wire_checksum"]["valid"])

    def test_cli_decodes_flow_control_command_as_json(self):
        result = self.run_cli(
            "decode",
            "--hex",
            "0001002a14220004000000000000000000000003ffffebac",
            "--json",
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        decoded = json.loads(result.stdout)
        self.assertEqual(decoded["kind"], "control_command")
        self.assertEqual(decoded["name"], "Set NC-SI Flow Control")
        self.assertEqual(decoded["mode"], 3)
        self.assertTrue(decoded["wire_checksum"]["valid"])

    def test_cli_decodes_flow_control_command_as_human_readable_output(self):
        result = self.run_cli(
            "decode",
            "--hex",
            "0001002a14220004000000000000000000000003ffffebac",
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Control Command: Set NC-SI Flow Control", result.stdout)
        self.assertIn("Flow Control Mode: 3", result.stdout)
        self.assertIn("Wire Checksum: 0xffffebac (valid)", result.stdout)

    def test_cli_decodes_flow_control_response_as_human_readable_output(self):
        result = self.run_cli(
            "decode",
            "--hex",
            "0001002a94220004000000000000000000010002ffff6bac",
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Control Response: Set NC-SI Flow Control", result.stdout)
        self.assertIn("Response Code: 1", result.stdout)
        self.assertIn("Reason Code: 2", result.stdout)
        self.assertIn("Wire Checksum: 0xffff6bac (valid)", result.stdout)

    def test_cli_decodes_enable_vlan_response_as_human_readable_output(self):
        result = self.run_cli(
            "decode",
            "--hex",
            "0001002a8c220004000000000000000000010002ffff73ac",
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Control Response: Enable VLAN", result.stdout)
        self.assertIn("Response Code: 1", result.stdout)
        self.assertIn("Reason Code: 2", result.stdout)
        self.assertIn("Wire Checksum: 0xffff73ac (valid)", result.stdout)

    def test_cli_decodes_get_link_status_response_as_human_readable_output(self):
        result = self.run_cli(
            "decode",
            "--hex",
            "0001002a8a2200100000000000000000"
            "00000000800000014000000012345678fffe4cf6",
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Control Response: Get Link Status", result.stdout)
        self.assertIn("Link Status: 0x80000001", result.stdout)
        self.assertIn("Known Link Status Flags: link_up", result.stdout)
        self.assertIn("Unknown Link Status Mask: 0x80000000", result.stdout)
        self.assertIn("Wire Checksum: 0xfffe4cf6 (valid)", result.stdout)

    def test_cli_decodes_get_ncsi_statistics_response_as_json(self):
        result = self.run_cli(
            "decode",
            "--hex",
            "0001002a992200200000000000000000"
            "0000000000000001000000020000000300000004"
            "000000050000000600000007ffff6677",
            "--json",
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        decoded = json.loads(result.stdout)
        self.assertEqual(decoded["kind"], "control_response")
        self.assertEqual(decoded["name"], "Get NC-SI Statistics")
        self.assertEqual(decoded["response_result"], {"code": 0, "reason": 0})
        self.assertEqual(decoded["rx_commands"], 1)
        self.assertEqual(decoded["dropped_commands"], 2)
        self.assertEqual(decoded["tx_aen_packets"], 7)
        self.assertTrue(decoded["wire_checksum"]["valid"])

    def test_cli_decodes_get_ncsi_pass_through_statistics_response_as_json(self):
        result = self.run_cli(
            "decode",
            "--hex",
            "0001002a9a2200280000000000000000"
            "0000000000000001000000020000000300000004"
            "0000000500000006000000070000000800000009ffff655e",
            "--json",
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        decoded = json.loads(result.stdout)
        self.assertEqual(decoded["kind"], "control_response")
        self.assertEqual(decoded["name"], "Get NC-SI Pass-through Statistics")
        self.assertEqual(decoded["response_result"], {"code": 0, "reason": 0})
        self.assertEqual(decoded["tx_packets"], 1)
        self.assertEqual(decoded["tx_dropped_packets"], 2)
        self.assertEqual(decoded["tx_channel_errors"], 3)
        self.assertEqual(decoded["tx_undersize_errors"], 4)
        self.assertEqual(decoded["rx_packets"], 5)
        self.assertEqual(decoded["rx_dropped_packets"], 6)
        self.assertEqual(decoded["rx_channel_errors"], 7)
        self.assertEqual(decoded["rx_undersize_errors"], 8)
        self.assertEqual(decoded["rx_oversize_errors"], 9)
        self.assertTrue(decoded["wire_checksum"]["valid"])

    def test_cli_decodes_get_ncsi_pass_through_statistics_response_as_human_readable_output(self):
        result = self.run_cli(
            "decode",
            "--hex",
            "0001002a9a2200280000000000000000"
            "0000000000000001000000020000000300000004"
            "0000000500000006000000070000000800000009ffff655e",
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Control Response: Get NC-SI Pass-through Statistics", result.stdout)
        self.assertIn("TX Packets: 1", result.stdout)
        self.assertIn("TX Dropped Packets: 2", result.stdout)
        self.assertIn("RX Oversize Errors: 9", result.stdout)
        self.assertIn("Wire Checksum: 0xffff655e (valid)", result.stdout)

    def test_cli_decodes_get_package_status_response_as_json(self):
        result = self.run_cli(
            "decode",
            "--hex",
            "0001002a9b22000800000000000000000000000011223344ffff2045",
            "--json",
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        decoded = json.loads(result.stdout)
        self.assertEqual(decoded["kind"], "control_response")
        self.assertEqual(decoded["name"], "Get Package Status")
        self.assertEqual(decoded["response_result"], {"code": 0, "reason": 0})
        self.assertEqual(decoded["hardware_arbitration_status"], 0x11223344)
        self.assertTrue(decoded["wire_checksum"]["valid"])

    def test_cli_decodes_get_package_uuid_response_as_human_readable_output(self):
        result = self.run_cli(
            "decode",
            "--hex",
            "0001002ad22200140000000000000000"
            "0000000000112233445566778899aabbccddeefffffb715f",
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Control Response: Get Package UUID", result.stdout)
        self.assertIn("UUID: 00112233445566778899aabbccddeeff", result.stdout)
        self.assertIn("Wire Checksum: 0xfffb715f (valid)", result.stdout)

    def test_cli_decodes_get_controller_packet_statistics_response_as_human_readable_output(self):
        result = self.run_cli(
            "decode",
            "--hex",
            "0001002a982200cc0000000000000000"
            "0000000000000000000000010000000000000002"
            "000000000000000300000000000000040000000000000005"
            "000000000000000600000000000000070000000000000008"
            "00000000000000090000000a0000000b0000000c0000000d"
            "0000000e0000000f00000010000000110000001200000013"
            "000000140000001500000016000000170000001800000019"
            "0000001a0000001b0000001c0000001d0000001e0000001f"
            "000000200000002100000022000000230000002400000025"
            "00000000000000260000002700000028ffff63b3",
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Control Response: Get Controller Packet Statistics", result.stdout)
        self.assertIn("RX Bytes: 2", result.stdout)
        self.assertIn("TX Broadcast Packets: 9", result.stdout)
        self.assertIn("RX Valid Bytes: 38", result.stdout)
        self.assertIn("Wire Checksum: 0xffff63b3 (valid)", result.stdout)

    def test_cli_strict_decode_reports_protocol_errors_on_stderr(self):
        result = self.run_cli(
            "decode",
            "--hex",
            "0001002a152200000000000000000000ffffea00",
        )

        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout, "")
        self.assertIn("checksum", result.stderr)

    def test_cli_lenient_decode_returns_diagnostics(self):
        result = self.run_cli(
            "decode",
            "--hex",
            "0001002a152200000000000000000000ffffea00",
            "--lenient",
            "--json",
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        decoded = json.loads(result.stdout)
        self.assertEqual(decoded["diagnostics"], ["invalid checksum"])
        self.assertFalse(decoded["wire_checksum"]["valid"])

    def test_cli_lenient_decode_can_render_raw_known_body(self):
        malformed = (
            "0001002a952200240000000000000000"
            "00000000010203000000000066772d312e30000000000000"
            "01020304123456789abcdef0ffff0000"
        )

        result = self.run_cli("decode", "--hex", malformed, "--lenient", "--json")

        self.assertEqual(result.returncode, 0, result.stderr)
        decoded = json.loads(result.stdout)
        self.assertEqual(decoded["kind"], "raw_payload")
        self.assertEqual(decoded["name"], "Get Version ID")
        self.assertEqual(decoded["diagnostics"], ["invalid checksum", "invalid known body length"])
        self.assertEqual(
            decoded["raw_body_hex"],
            "00000000010203000000000066772d312e3000000000000001020304123456789abcdef0",
        )

    def test_cli_decodes_get_capabilities_response_as_json(self):
        result = self.run_cli(
            "decode",
            "--hex",
            "0001002a962200200000000000000000"
            "000000000000008300000011000000410000010000000009"
            "0403020100000502ffff5caf",
            "--json",
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        decoded = json.loads(result.stdout)
        self.assertEqual(decoded["kind"], "control_response")
        self.assertEqual(decoded["name"], "Get Capabilities")
        self.assertEqual(decoded["response_result"], {"code": 0, "reason": 0})
        self.assertEqual(decoded["capabilities"], 0x83)
        self.assertEqual(decoded["broadcast_filter_capabilities"], 0x11)
        self.assertEqual(decoded["multicast_filter_capabilities"], 0x41)
        self.assertEqual(decoded["buffering_capabilities"], 0x100)
        self.assertEqual(decoded["aen_control_support"], 0x9)
        self.assertEqual(decoded["vlan_mode"], 5)
        self.assertEqual(decoded["channel_count"], 2)
        self.assertTrue(decoded["wire_checksum"]["valid"])

    def test_cli_decodes_get_parameters_response_as_json(self):
        result = self.run_cli(
            "decode",
            "--hex",
            "0001002a972200300000000000000000"
            "00000000020000a5020000030001000100010203"
            "0400000105060000000000090a0b0c0d0e0f"
            "1a1b1c1d1e1f12345678fffe779b",
            "--json",
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        decoded = json.loads(result.stdout)
        self.assertEqual(decoded["kind"], "control_response")
        self.assertEqual(decoded["name"], "Get Parameters")
        self.assertEqual(decoded["response_result"], {"code": 0, "reason": 0})
        self.assertEqual(decoded["mac_address_count"], 2)
        self.assertEqual(decoded["mac_address_enable_flags"], 0xA5)
        self.assertEqual(decoded["vlan_tag_count"], 2)
        self.assertEqual(decoded["vlan_tag_enable_flags"], 0x0003)
        self.assertEqual(decoded["link_mode"], 0x00010001)
        self.assertEqual(decoded["broadcast_filter_mode"], 0x00010203)
        self.assertEqual(decoded["valid_modes"], 0x04000001)
        self.assertEqual(decoded["vlan_mode"], 5)
        self.assertEqual(decoded["flow_control_mode"], 6)
        self.assertEqual(decoded["aen_control_mode"], 0x00000009)
        self.assertEqual(decoded["mac_addresses_hex"], ["0a0b0c0d0e0f", "1a1b1c1d1e1f"])
        self.assertEqual(decoded["vlan_tags"], [0x1234, 0x5678])
        self.assertTrue(decoded["wire_checksum"]["valid"])

    def test_cli_decodes_get_parameters_response_as_human_readable_output(self):
        result = self.run_cli(
            "decode",
            "--hex",
            "0001002a972200300000000000000000"
            "00000000020000a5020000030001000100010203"
            "0400000105060000000000090a0b0c0d0e0f"
            "1a1b1c1d1e1f12345678fffe779b",
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Control Response: Get Parameters", result.stdout)
        self.assertIn("Response Code: 0", result.stdout)
        self.assertIn("MAC Address Count: 2", result.stdout)
        self.assertIn("MAC Address Enable Flags: 0xa5", result.stdout)
        self.assertIn("MAC Addresses: 0a0b0c0d0e0f, 1a1b1c1d1e1f", result.stdout)
        self.assertIn("VLAN Tags: 0x1234, 0x5678", result.stdout)
        self.assertIn("Wire Checksum: 0xfffe779b (valid)", result.stdout)

    def test_cli_decodes_get_mc_mac_address_response_as_json(self):
        result = self.run_cli(
            "decode",
            "--hex",
            "0001002ad82200140000000000000000"
            "00000000020000000a0b0c0d0e0f1a1b1c1d1e1ffffead21",
            "--json",
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        decoded = json.loads(result.stdout)
        self.assertEqual(decoded["kind"], "control_response")
        self.assertEqual(decoded["name"], "Get MC MAC Address")
        self.assertEqual(decoded["response_result"], {"code": 0, "reason": 0})
        self.assertEqual(decoded["address_count"], 2)
        self.assertEqual(decoded["mac_addresses_hex"], ["0a0b0c0d0e0f", "1a1b1c1d1e1f"])
        self.assertTrue(decoded["wire_checksum"]["valid"])

    def test_cli_decodes_get_mc_mac_address_response_as_human_readable_output(self):
        result = self.run_cli(
            "decode",
            "--hex",
            "0001002ad82200140000000000000000"
            "00000000020000000a0b0c0d0e0f1a1b1c1d1e1ffffead21",
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Control Response: Get MC MAC Address", result.stdout)
        self.assertIn("Address Count: 2", result.stdout)
        self.assertIn("MAC Addresses: 0a0b0c0d0e0f, 1a1b1c1d1e1f", result.stdout)
        self.assertIn("Wire Checksum: 0xfffead21 (valid)", result.stdout)

    def test_cli_decodes_unknown_command_as_raw_payload_json(self):
        result = self.run_cli(
            "decode",
            "--hex",
            "0001002a302200040000000000000000deadbeeffffe3213",
            "--json",
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        decoded = json.loads(result.stdout)
        self.assertEqual(decoded["kind"], "raw_payload")
        self.assertEqual(decoded["name"], "Unknown Control Command")
        self.assertEqual(decoded["packet_type"], 0x30)
        self.assertEqual(decoded["raw_body_hex"], "deadbeef")

    def test_cli_decodes_unknown_response_as_raw_payload_json(self):
        result = self.run_cli(
            "decode",
            "--hex",
            "0001002ab0220008000000000000000000010002deadbeeffffdb20c",
            "--json",
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        decoded = json.loads(result.stdout)
        self.assertEqual(decoded["kind"], "raw_payload")
        self.assertEqual(decoded["name"], "Unknown Control Response")
        self.assertEqual(decoded["packet_type"], 0xB0)
        self.assertEqual(decoded["response_result"], {"code": 1, "reason": 2})
        self.assertEqual(decoded["raw_body_hex"], "deadbeef")

    def test_cli_decodes_unknown_aen_as_raw_payload_json(self):
        result = self.run_cli(
            "decode",
            "--hex",
            "0001002aff220008000000000000000000000099aabbccddfffd887a",
            "--json",
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        decoded = json.loads(result.stdout)
        self.assertEqual(decoded["kind"], "raw_payload")
        self.assertEqual(decoded["name"], "Unknown AEN")
        self.assertEqual(decoded["packet_type"], 0xFF)
        self.assertEqual(decoded["aen_type"], 0x99)
        self.assertEqual(decoded["raw_body_hex"], "aabbccdd")

    def test_cli_decodes_link_status_change_aen_as_json(self):
        result = self.run_cli(
            "decode",
            "--hex",
            "0001002aff22000c0000000000000000000000008000000111223344fffe3c40",
            "--json",
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        decoded = json.loads(result.stdout)
        self.assertEqual(decoded["kind"], "asynchronous_event_notification")
        self.assertEqual(decoded["name"], "Link Status Change")
        self.assertEqual(decoded["aen_type"], 0)
        self.assertEqual(decoded["link_status"], {"raw": 0x80000001, "known_flags": ["link_up"], "unknown_mask": 0x80000000})
        self.assertEqual(decoded["oem_link_status"], 0x11223344)
        self.assertTrue(decoded["wire_checksum"]["valid"])

    def test_cli_decodes_configuration_required_aen_as_json(self):
        result = self.run_cli(
            "decode",
            "--hex",
            "0001002aff220004000000000000000000000001ffff00ae",
            "--json",
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        decoded = json.loads(result.stdout)
        self.assertEqual(decoded["kind"], "asynchronous_event_notification")
        self.assertEqual(decoded["name"], "Configuration Required")
        self.assertEqual(decoded["aen_type"], 1)
        self.assertTrue(decoded["wire_checksum"]["valid"])

    def test_cli_decodes_host_driver_status_change_aen_as_human_readable_output(self):
        result = self.run_cli(
            "decode",
            "--hex",
            "0001002aff22000800000000000000000000000280000001fffe80a8",
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Asynchronous Event Notification: Host Network Controller Driver Status Change", result.stdout)
        self.assertIn("AEN Type: 2", result.stdout)
        self.assertIn("Host Driver Status: 0x80000001", result.stdout)
        self.assertIn("Known Host Driver Status Flags: host_driver_ready", result.stdout)
        self.assertIn("Unknown Host Driver Status Mask: 0x80000000", result.stdout)
        self.assertIn("Wire Checksum: 0xfffe80a8 (valid)", result.stdout)

    def test_cli_decodes_oem_command_as_json(self):
        result = self.run_cli(
            "decode",
            "--hex",
            "0001002a50220008000000000000000000112233deadbeeffffdefcb",
            "--json",
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        decoded = json.loads(result.stdout)
        self.assertEqual(decoded["kind"], "oem_control_command")
        self.assertEqual(decoded["name"], "OEM Control Command")
        self.assertEqual(decoded["packet_type"], 0x50)
        self.assertEqual(decoded["iana_enterprise_number"], {"value": 0x112233, "hex": "0x112233"})
        self.assertEqual(decoded["raw_body_hex"], "deadbeef")
        self.assertTrue(decoded["wire_checksum"]["valid"])

    def test_cli_decodes_oem_response_as_json(self):
        result = self.run_cli(
            "decode",
            "--hex",
            "0001002ad022000c00000000000000000001000200112233cafebabefffd87a4",
            "--json",
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        decoded = json.loads(result.stdout)
        self.assertEqual(decoded["kind"], "oem_control_response")
        self.assertEqual(decoded["name"], "OEM Control Response")
        self.assertEqual(decoded["packet_type"], 0xD0)
        self.assertEqual(decoded["response_result"], {"code": 1, "reason": 2})
        self.assertEqual(decoded["iana_enterprise_number"], {"value": 0x112233, "hex": "0x112233"})
        self.assertEqual(decoded["raw_body_hex"], "cafebabe")
        self.assertTrue(decoded["wire_checksum"]["valid"])

    def test_cli_decodes_oem_command_as_human_readable_output(self):
        result = self.run_cli(
            "decode",
            "--hex",
            "0001002a50220008000000000000000000112233deadbeeffffdefcb",
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("OEM Control Command", result.stdout)
        self.assertIn("IANA Enterprise Number: 1122867 (0x112233)", result.stdout)
        self.assertIn("Raw OEM Body: deadbeef", result.stdout)
        self.assertIn("Wire Checksum: 0xfffdefcb (valid)", result.stdout)


if __name__ == "__main__":
    unittest.main()
