"""Offline authoring checks. Run with python3 -B -m unittest discover -s tests."""
import json
from pathlib import Path
import runpy
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]
MUSIC = ROOT / "skills/versenotch-music-provider"
LANG = ROOT / "skills/versenotch-language"
PACK = MUSIC / "scripts/pack-provider-v3.py"
TOOL = runpy.run_path(str(PACK))
FIELDS = ["--id", "app.example.account", "--name", "Example", "--version", "1.0.0",
          "--author", "Example", "--license", "MIT"]


class AuthoringTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.output = self.root / "example.vnplugin"

    def cli(self, *args, success=True):
        result = subprocess.run([sys.executable, *args], cwd=self.root, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0 if success else 2, result.stderr)
        return result

    def test_configuration_and_js_are_reproducible(self):
        for runtime, extras in (("host", set()), ("gateway", set()), ("reviewed-js", {"adapter.cjs"})):
            source = MUSIC / "assets" / runtime
            one = self.root / (runtime + ".vnplugin")
            two = self.root / (runtime + ".candidate")
            self.cli(PACK, source, one, *FIELDS)
            self.cli(ROOT / "scripts/pack-provider-v3.py", source, two, *FIELDS)
            self.assertEqual(one.read_bytes(), two.read_bytes())
            with zipfile.ZipFile(one) as z:
                self.assertEqual(set(z.namelist()), {"manifest.json", "config.json"} | extras)
                manifest = json.loads(z.read("manifest.json"))
                self.assertEqual(manifest["pluginAPIVersion"], 3)
                self.assertEqual(manifest["minAppVersion"], "0.5.6" if runtime == "gateway" else "0.5.5")
                self.assertEqual(json.loads(z.read("config.json"))["runtime"], runtime)
                if runtime == "reviewed-js":
                    self.assertIn(b"plugin.app.example.account", z.read("adapter.cjs"))
            self.cli(PACK, source, one, *FIELDS, "--version", "1.1.0", success=False)
            self.assertEqual(one.read_bytes(), two.read_bytes())

    def test_public_runtime_minimum(self):
        for runtime in ("gateway", "wasm"):
            source = MUSIC / "assets" / runtime
            result = self.cli(PACK, source, self.output, *FIELDS, "--min-app", "0.5.5", success=False)
            self.assertIn("at least 0.5.6", result.stderr)
            self.assertFalse(self.output.exists())
        self.cli(PACK, MUSIC / "assets/gateway", self.output, *FIELDS, "--min-app", "0.5.10")
        with zipfile.ZipFile(self.output) as archive:
            self.assertEqual(json.loads(archive.read("manifest.json"))["minAppVersion"], "0.5.10")

    def test_old_commands_and_invalid_contracts_do_not_write(self):
        self.cli(ROOT / "scripts/pack-preview.py", "music-provider", self.output, *FIELDS, success=False)
        self.cli(PACK, MUSIC / "assets/host", self.output, *FIELDS, "--min-app", "0.5.4", success=False)
        for raw in ('{"provider":"qq"}', '{"contract":"actions/1"}', '{"contract":"actions/2"}',
                    '{"contract":"music-provider","runtime":"gateway"}',
                    '{"contract":"music-provider","runtime":"host","runtime":"wasm"}'):
            (self.root / "config.json").write_text(raw)
            self.cli(PACK, self.root, self.output, *FIELDS, success=False)
        self.assertFalse(self.output.exists())

    def test_capabilities_and_routes(self):
        check = TOOL["validate_config"]
        for runtime in ("host", "gateway", "wasm", "reviewed-js"):
            config = json.loads((MUSIC / "assets" / runtime / "config.json").read_text())
            check(config)
            for patch in ({"capabilities": ["search"]}, {"capabilities": ["search", "playback.resolve", "auth.begin"]},
                          {"capabilities": ["library.tracks", "playback.resolve"]},
                          {"hostProvider": "unknown"}, {"mediaHosts": ["127.0.0.1"]},
                          {"artworkHosts": ["a.local"]}, {"routes": {}}, {"prompt": "x" * 221}):
                with self.assertRaises(ValueError):
                    check({**config, **patch})
        poll = config["routes"]["poll"]
        for patch in ({"host": "*.example.org"}, {"method": "PUT"}, {"prefix": "/../login"},
                      {"credential": "bearer"}, {"operations": ["auth.advance", "search"]}):
            with self.assertRaises(ValueError):
                check({**config, "routes": {"poll": {**poll, **patch}}})

    def test_gateway_routes_and_reserved_ids(self):
        source = MUSIC / "assets/gateway"
        config = json.loads((source / "config.json").read_text())
        routes = config["routes"]
        for patch in ({"method": "POST"}, {"operations": ["lyrics"]}, {"credential": "bearer"},
                      {"operations": ["search", "lyrics"]}):
            with self.assertRaises(ValueError):
                TOOL["validate_config"]({**config, "routes": {**routes, "find": {**routes["find"], **patch}}})
        with self.assertRaises(ValueError):
            TOOL["validate_config"]({**config, "routes": {"find": routes["find"]}})
        self.cli(PACK, source, self.output, *FIELDS, "--id", "app.versenotch.qq", success=False)
        self.cli(PACK, MUSIC / "assets/host", self.output, *FIELDS, "--id", "app.versenotch.qq", success=False)
        self.assertFalse(self.output.exists())

    def test_wasm_credentials_depend_on_login(self):
        source = self.root / "wasm"
        shutil.copytree(MUSIC / "assets/wasm", source)
        config = json.loads((MUSIC / "assets/reviewed-js/config.json").read_text())
        config["runtime"] = "wasm"
        public = (source / "config.json").read_bytes()
        (source / "config.json").write_text(json.dumps(config))
        self.cli(PACK, source, self.output, *FIELDS, success=False)
        (source / "credential").mkdir()
        (source / "config.json").write_bytes(public)
        self.cli(PACK, source, self.output, *FIELDS, success=False)
        self.assertFalse(self.output.exists())

    def test_local_and_market_language_catalogs(self):
        script = LANG / "scripts/vnlanguage.py"
        source = self.root / "ja"
        shutil.copytree(LANG / "assets/ja", source)

        def language(*args, success=True):
            result = subprocess.run([sys.executable, script, *args], capture_output=True, text=True)
            self.assertEqual(result.returncode, 0 if success else 1, result.stderr)
            return result

        language("validate", source, "--market")
        strings = json.loads((source / "strings.json").read_text())
        strings["translations"].append(["plugins.auto-update", "自動更新"])
        (source / "strings.json").write_text(json.dumps(strings))
        language("validate", source, success=False)
        language("pack", source, self.output, "--market", success=False)
        self.assertFalse(self.output.exists())
        manifest = json.loads((source / "manifest.json").read_text())
        manifest["minAppVersion"] = "0.5.5"
        (source / "manifest.json").write_text(json.dumps(manifest))
        self.assertIn("Market catalog 0.5.5", language("pack", source, self.output, "--market").stdout)
        language("validate", self.output)
        language("validate", self.output, "--market")
        strings["translations"].append(["deck-view.message-34", "音量"])
        (source / "strings.json").write_text(json.dumps(strings))
        language("validate", source, success=False)
