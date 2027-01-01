"""Static source checks only. Run with python3 -m unittest discover -s tests -v."""
import base64
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROFILES = {
    "txu-1gang.yaml": ("L",),
    "txu-2gang.yaml": ("L", "L"),
    "txu-3gang.yaml": ("L", "L", "L"),
    "txu-4gang.yaml": ("L", "L", "L", "L"),
    "txu-espnow-owner.yaml": ("L", "L"),
    "txu-espnow-remote.yaml": ("L", "R", "R"),
    "txu-espnow-owner-nplus1.yaml": ("L", "L"),
    "txu-espnow-extra-remote.yaml": ("R", "L", "L", "L"),
    "txu-espnow-extra-mirror.yaml": ("M", "L", "L", "L"),
}
INCLUDE = re.compile(r"!include[ \t\r\n]+(?:file:[ \t]+)?([\w./-]+\.yaml)")
SECRET = re.compile(r"!secret\s+(\w+)")
SUBST = re.compile(r"\$\{(\w+)\}")

def read(path):
    return path.read_text(encoding="utf-8")

def graph(path):
    path = path.resolve()
    seen = set()
    todo = [path]
    while todo:
        path = todo.pop()
        if path in seen:
            continue
        if ROOT not in path.parents or not path.is_file():
            raise AssertionError(f"Missing/invalid include: {path}")
        seen.add(path)
        for name in INCLUDE.findall(read(path)):
            todo.append((path.parent / name).resolve())
    return seen

def source(profile):
    return read(ROOT / profile)

def all_sources(profile):
    return "\n".join(read(p) for p in graph(ROOT / profile))

def tag(s, key):
    return set(re.findall(rf"(?m)^\s+{key}: \"?(\w+)\"?$", s))

def root_include(s, package):
    # All repeated device bindings are a named package with a file and vars.
    match = re.search(
        rf"(?m)^  {re.escape(package)}: !include\n((?: +[^\n]+\n)+)", s
    )
    if not match:
        raise AssertionError(f"Missing package {package}")
    return match[1]

def value(block, key):
    m = re.search(rf'\b{key}:\s*"([^"]+)"', block)
    if not m:
        raise AssertionError(f"Missing {key}")
    return m[1]

class RepositoryTests(unittest.TestCase):
    def test_profiles_and_package_reachability(self):
        self.assertEqual({p.name for p in ROOT.glob("txu-*.yaml")}, set(PROFILES))
        refs = set().union(*(graph(ROOT / p) for p in PROFILES))
        self.assertEqual({p for p in refs if "packages" in p.parts},
                         set((ROOT / "packages").rglob("*.yaml")))

    def test_secret_keys_and_dummy_values(self):
        used = set().union(*(set(SECRET.findall(all_sources(p))) for p in PROFILES))
        sample = read(ROOT / "secrets.example.yaml")
        self.assertEqual(used, set(re.findall(r"(?m)^(\w+):", sample)))
        key = re.search(r'^api_encryption_key: "([^"]+)"', sample, re.M)[1]
        self.assertEqual(len(base64.b64decode(key, validate=True)), 32)
        macs = re.findall(r'(?m)^espnow_\w+_mac: "([^"]+)"', sample)
        self.assertEqual(len(set(macs)), 3)
        self.assertTrue(all(m.startswith("02:00:00:00:00:") for m in macs))
        self.assertFalse((ROOT / "secrets.yaml").exists() and
                         (ROOT / "secrets.yaml").is_symlink())

    def test_field_bindings_and_layout_geometry(self):
        for profile, roles in PROFILES.items():
            with self.subTest(profile=profile):
                code = source(profile)
                n = len(roles)
                self.assertIn(f"layouts/eu_{n}gang.yaml", code)
                lay = read(ROOT / f"packages/tx_ultimate/layouts/eu_{n}gang.yaml")
                positions = []
                for slot, low, high in re.findall(
                    r'vars: \{slot: "(\d+)", pos_min: "(\d+)", pos_max: "(\d+)"\}', lay
                ):
                    self.assertIn(int(slot), range(1, n + 1))
                    positions.extend(range(int(low), int(high)+1))
                self.assertEqual(sorted(positions), list(range(1,11)))
                for a,b in re.findall(r'(?:primary|secondary)_from: "(\d+)"\n\s+(?:primary|secondary)_to: "(\d+)"',lay):
                    self.assertTrue(0 <= int(a) <= int(b) <= 27)
                for i, role in enumerate(roles, 1):
                    target = f"relay_{i}" if role == "L" else f"virt_{i}"
                    avail = "true" if role == "L" else f"id(remote_l{i}_online).state"
                    self.assertIn(f'field_l{i}_switch: "{target}"',code)
                    self.assertIn(f'field_l{i}_available: "{avail}"',code)
                    self.assertIn(f'target_id: "${{field_l{i}_switch}}"',root_include(code, f"txu_touch_l{i}"))
                    self.assertEqual(f"txu_relay_l{i}:" in code,role=="L")
                    self.assertEqual(f"txu_remote_slot_l{i}:" in code,role!="L")
                    self.assertEqual(f"txu_mirror_l{i}:" in code,role=="M")
                self.assertNotIn(f"txu_touch_l{n+1}:",code)
                if "espnow" not in profile:
                    self.assertNotIn("packet_transport:",all_sources(profile))

    def test_topology(self):
        pair = source("txu-espnow-owner.yaml")
        multi = source("txu-espnow-owner-nplus1.yaml")
        remote = source("txu-espnow-remote.yaml")
        extra = source("txu-espnow-extra-remote.yaml")
        mirror = source("txu-espnow-extra-mirror.yaml")
        for code in (pair,multi):
            for i in (1,2):
                block = root_include(code,f"txu_owner_commands_l{i}")
                self.assertEqual(value(block,"owner_slot"),str(i))
                self.assertEqual(value(block,"relay_id"),f"relay_{i}")
                self.assertEqual(value(block,"peer_tag"),"remote")
                self.assertEqual(value(block,"transport_name"),"pt_espnow")
                self.assertEqual(value(root_include(code,f"txu_owner_state_l{i}"),"owner_slot"),str(i))
        block = root_include(multi,"txu_owner_commands_extra_l1")
        self.assertEqual(value(block,"owner_slot"),"1")
        self.assertEqual(value(block,"transport_name"),"pt_espnow_extra")
        self.assertEqual(value(block,"peer_tag"),"extra")
        self.assertNotIn("txu_owner_commands_extra_l1:",pair)
        self.assertEqual(value(root_include(remote,"txu_remote_slot_l2"),"owner_slot"),"1")
        self.assertEqual(value(root_include(remote,"txu_remote_slot_l3"),"owner_slot"),"2")
        for code in (extra,mirror):
            self.assertEqual(value(root_include(code,"txu_remote_slot_l1"),"owner_slot"),"1")
        self.assertIn("id: mirror_relay_1",extra)
        self.assertIn("restore_mode: ALWAYS_OFF",extra)
        self.assertNotIn("txu_mirror_l1:",extra)
        self.assertIn("txu_mirror_l1:",mirror)
        tx = read(ROOT/"packages/tx_ultimate/espnow/owner_commands.yaml")
        rx = read(ROOT/"packages/tx_ultimate/espnow/remote_slot.yaml")
        ids=lambda name,code: set(re.findall(rf"(?m)^\s+{name}: (txu2_\S+)$",code))
        self.assertEqual(ids("broadcast_id",tx),ids("remote_id",rx))
        self.assertEqual(ids("broadcast_id",rx),ids("remote_id",tx))

    def test_private_data_and_firmware_excluded(self):
        for profile in PROFILES:
            code = all_sources(profile)
            self.assertNotIn("use_address:",code)
            self.assertNotRegex(code,r"(?i)\b(?:[0-9a-f]{2}:){5}[0-9a-f]{2}\b")
            self.assertNotRegex(code,r"\b(?:\d{1,3}\.){3}\d{1,3}\b")
            self.assertNotRegex(code,r"home\.arpa|sw-(?:hall|bath|ward|liv)")
            self.assertIn("key: !secret api_encryption_key",code)
            self.assertIn("restore_mode: ALWAYS_OFF",code)
        ignore=read(ROOT/".gitignore")
        for pattern in ["secrets.yaml","*.bin","*.elf",".esphome/"]:
            self.assertIn(pattern,ignore)
        self.assertFalse(list(ROOT.glob("packages/local/*")))

    def test_release_timings(self):
        defaults=read(ROOT/"packages/tx_ultimate/defaults.yaml")
        for setting in ["vibra_time: 150ms","button_on_time: 120ms",
                        "touch_lock_time: 150ms","espnow_update_interval: 250ms"]:
            self.assertIn(setting,defaults)
        common=read(ROOT/"packages/tx_ultimate/espnow/espnow_common.yaml")
        self.assertIn("espnow_command_pulse: 600ms",common)
        self.assertIn('espnow_state_timeout_ms: "3000"',common)

    def test_ci_covers_all_profiles(self):
        workflow=read(ROOT/".github/workflows/validate.yml")
        self.assertIn("ghcr.io/esphome/esphome:2026.12.3",workflow)
        self.assertEqual(set(re.findall(r"(?m)^\s+- (txu-[\w-]+\.yaml)$",workflow)),set(PROFILES))
        self.assertNotRegex(workflow,r"(?m)^\s*run:.*\b(?:upload|esphome run)\b")

if __name__ == "__main__":
    unittest.main()
