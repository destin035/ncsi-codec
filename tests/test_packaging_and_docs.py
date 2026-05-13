import pathlib
import unittest


class PackagingAndDocsTests(unittest.TestCase):
    def test_project_exposes_ncsi_codec_console_script(self):
        pyproject = pathlib.Path("pyproject.toml").read_text(encoding="utf-8")

        self.assertIn("[project.scripts]", pyproject)
        self.assertIn('ncsi-codec = "ncsi_codec.cli:main"', pyproject)

    def test_readme_documents_get_version_id_tracer_without_overclaiming(self):
        readme = pathlib.Path("README.md").read_text(encoding="utf-8")

        self.assertIn("Get Version ID", readme)
        self.assertIn("decode_payload", readme)
        self.assertIn("ncsi-codec encode get-version-id", readme)
        self.assertIn("Only the Get Version ID tracer is implemented so far", readme)


if __name__ == "__main__":
    unittest.main()
