import json
import subprocess
import sys
import tempfile
from pathlib import Path


VALID_GET_VERSION_ID = bytes.fromhex("0001002a152200000000000000000000ffffeab3")


class CliPayloadIoTests:
    def run_cli(self, *args, input_bytes=None):
        return subprocess.run(
            [sys.executable, "-m", "ncsi_codec", *args],
            check=False,
            input=input_bytes,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )

    def test_cli_decodes_file_input_as_raw_bytes_when_requested(self):
        with tempfile.TemporaryDirectory() as directory:
            payload_path = Path(directory) / "payload.bin"
            payload_path.write_bytes(VALID_GET_VERSION_ID)

            result = self.run_cli(
                "decode",
                "--file",
                str(payload_path),
                "--input-format",
                "raw",
                "--json",
            )

        assert result.returncode == 0, result.stderr.decode()
        decoded = json.loads(result.stdout.decode())
        assert decoded["kind"] == "control_command"
        assert decoded["name"] == "Get Version ID"
        assert decoded["raw_hex"] == VALID_GET_VERSION_ID.hex()
        assert decoded["wire_checksum"]["valid"]

    def test_cli_decodes_file_input_as_hex_text_when_requested(self):
        with tempfile.TemporaryDirectory() as directory:
            payload_path = Path(directory) / "payload.hex"
            payload_path.write_text("0x0001002a:15220000 00000000-00000000 ffffeab3")

            result = self.run_cli(
                "decode",
                "--file",
                str(payload_path),
                "--input-format",
                "hex",
                "--json",
            )

        assert result.returncode == 0, result.stderr.decode()
        decoded = json.loads(result.stdout.decode())
        assert decoded["kind"] == "control_command"
        assert decoded["name"] == "Get Version ID"
        assert decoded["raw_hex"] == VALID_GET_VERSION_ID.hex()

    def test_cli_decodes_stdin_input_as_raw_bytes_when_requested(self):
        result = self.run_cli(
            "decode",
            "--stdin",
            "--input-format",
            "raw",
            "--json",
            input_bytes=VALID_GET_VERSION_ID,
        )

        assert result.returncode == 0, result.stderr.decode()
        decoded = json.loads(result.stdout.decode())
        assert decoded["kind"] == "control_command"
        assert decoded["raw_hex"] == VALID_GET_VERSION_ID.hex()

    def test_cli_decodes_stdin_input_as_hex_text_when_requested(self):
        result = self.run_cli(
            "decode",
            "--stdin",
            "--input-format",
            "hex",
            "--json",
            input_bytes=b"0001002a 15220000 00000000 00000000 ffffeab3\n",
        )

        assert result.returncode == 0, result.stderr.decode()
        decoded = json.loads(result.stdout.decode())
        assert decoded["kind"] == "control_command"
        assert decoded["raw_hex"] == VALID_GET_VERSION_ID.hex()

    def test_cli_encode_supports_pretty_hex_output(self):
        result = self.run_cli(
            "encode",
            "get-version-id",
            "--package-id",
            "1",
            "--channel-id",
            "2",
            "--instance-id",
            "42",
            "--pretty",
        )

        assert result.returncode == 0, result.stderr.decode()
        assert result.stdout.decode().strip() == \
            "00 01 00 2a 15 22 00 00 00 00 00 00 00 00 00 00 ff ff ea b3"

    def test_cli_requires_input_format_for_file_input(self):
        with tempfile.TemporaryDirectory() as directory:
            payload_path = Path(directory) / "payload.bin"
            payload_path.write_bytes(VALID_GET_VERSION_ID)

            result = self.run_cli("decode", "--file", str(payload_path), "--json")

        assert result.returncode != 0
        assert result.stdout == b""
        assert b"--input-format is required with --file or --stdin" in result.stderr

    def test_cli_lenient_human_output_includes_trailing_bytes_and_diagnostics(self):
        result = self.run_cli(
            "decode",
            "--hex",
            VALID_GET_VERSION_ID.hex() + "aabb",
            "--lenient",
        )

        assert result.returncode == 0, result.stderr.decode()
        output = result.stdout.decode()
        assert "Raw Payload: " + (VALID_GET_VERSION_ID + b"\xaa\xbb").hex() in output
        assert "Trailing Bytes: aabb" in output
        assert "Diagnostics: trailing bytes" in output
