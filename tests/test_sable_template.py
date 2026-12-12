"""Exercise the actual validator against isolated, mutated repository copies."""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]


class SableTemplateTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.repo = Path(self.temp.name)
        for directory in ("scripts", "templates", "assets"):
            shutil.copytree(ROOT / directory, self.repo / directory)
        shutil.copy2(ROOT / "ca_profile.xml", self.repo / "ca_profile.xml")
        self.template = self.repo / "templates/sable.xml"
        self.root = ET.parse(self.template).getroot()

    def validate(self):
        ET.ElementTree(self.root).write(self.template, encoding="unicode")
        return subprocess.run(
            [sys.executable, str(self.repo / "scripts/validate.py")],
            capture_output=True, text=True, check=False,
        )

    def assert_rejected(self, diagnostic):
        result = self.validate()
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertIn(diagnostic, result.stderr)

    def test_rejects_nonrelease_or_nonupstream_images(self):
        for image in ("git.sable.moe/sableclient/sable-next:latest",
                      "git.sable.moe/sableclient/sable-next:nightly",
                      "git.sable.moe/sableclient/sable-next:26.12.3-rc1",
                      "example.com/sable:26.12.3"):
            with self.subTest(image=image):
                repository = self.root.find("Repository")
                assert repository is not None
                repository.text = image
                self.assert_rejected("sable.xml must use an explicit upstream stable release tag")

    def test_rejects_unsafe_or_nonfunctional_default_configuration(self):
        original = ET.tostring(self.root)
        for tag, value in (("Network", "host"),
                           ("ExtraParams", "--cap-drop=ALL"),
                           ("ExtraParams", "--security-opt=no-new-privileges:true"),
                           ("ExtraParams", "--cap-drop=ALL --security-opt=no-new-privileges:true -v /:/host"),
                           ("WebUI", "http://[IP]:[PORT:8076]/")):
            with self.subTest(tag=tag, value=value):
                self.root = ET.fromstring(original)
                element = self.root.find(tag)
                assert element is not None
                element.text = value
                self.assert_rejected("sable.xml")
        self.root = ET.fromstring(original)
        ET.SubElement(self.root, "Config", Type="Path", Target="/app", Default="/mnt/user/appdata/sable")
        self.assert_rejected("sable.xml must expose only its HTTP port without required mounts")

    def test_rejects_wrong_port_attributes(self):
        port = self.root.find("Config")
        assert port is not None
        original = dict(port.attrib)
        for key, value in (("Default", "8080"), ("Mode", "udp"), ("Type", "Path"), ("Required", "false")):
            with self.subTest(key=key):
                port.attrib.clear()
                port.attrib.update(original)
                port.set(key, value)
                self.assert_rejected("sable.xml HTTP port must default to host 8076, container 8080/TCP")

    def test_rejects_missing_sable_logo(self):
        (self.repo / "assets/sable.png").unlink()
        self.assert_rejected("required asset is missing: sable.png")

    def test_default_template_passes_repository_validator(self):
        result = self.validate()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Sable", result.stdout)


if __name__ == "__main__":
    unittest.main()
