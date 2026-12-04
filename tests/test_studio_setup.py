import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from tools.studio_setup import setup, doctor, selection, MANIFEST
from tools.studio_native_catalog import snapshot


class SetupTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        # Windows TEMP can be expressed using an 8.3 alias. The nested-vault
        # installer deliberately requires the canonical, non-aliased path.
        fixture_root = Path(tmp.name).resolve(strict=True)
        self.target = fixture_root / "game"
        self.vault = fixture_root / "private-vault"
        self.target.mkdir()
        self.vault.mkdir()
        self.project = "fixture"
        self.config = selection("codex", "custom", ["gameplay-programmer"])
        self.note = self.vault / "03-Projects" / self.project / "State.md"
        self.manifest = self.target / MANIFEST
        self.start = self.target / "STUDIO_START.md"
        self.budget = dict(schema_version=1, project_tokens=30000, task_tokens=12000,
                           role_tokens=20000, owner_attempt_tokens=4000, review_attempt_tokens=3000,
                           project_review_reserve=6000, task_review_reserve=3000, max_attempts_per_phase=3)

    def install(self, **kwargs):
        return setup(self.target, self.vault, self.project, config=self.config, **kwargs)

    def update(self, **kwargs):
        return setup(self.target, self.vault, self.project, update=True, **kwargs)

    def doctor(self, **kwargs):
        return doctor(self.target, self.vault, self.project, **kwargs)

    def test_preview_is_read_only_and_apply_creates_private_state(self):
        result = self.install()
        self.assertEqual(result["status"], "preview")
        self.assertFalse(list(self.target.iterdir()))
        self.assertFalse(list(self.vault.iterdir()))
        self.install(apply=True)
        self.assertTrue(self.note.is_file())
        self.assertTrue(self.manifest.is_file())
        self.assertTrue(self.start.is_file())
        self.assertFalse((self.target / "AGENTS.md").exists())
        self.assertFalse((self.target / ".codex/config.toml").exists())

    def test_repeat_preserves_state_and_manifest(self):
        self.install(apply=True)
        self.note.write_text("Private custom state", encoding="utf-8")
        before = self.manifest.read_bytes()
        self.install(apply=True)
        self.assertEqual(self.note.read_text(encoding="utf-8"), "Private custom state")
        self.assertEqual(self.manifest.read_bytes(), before)

    def test_conflict_preflight_no_vault_changes(self):
        self.start.write_text("User file", encoding="utf-8")
        self.assertEqual(self.install()["status"], "blocked")
        with self.assertRaises(ValueError):
            self.install(apply=True)
        self.assertFalse(self.note.exists())
        self.assertFalse(self.manifest.exists())
        self.assertEqual(self.start.read_text(encoding="utf-8"), "User file")

    def test_managed_update_and_modified_file_conflict(self):
        self.install(apply=True)
        from tools.studio_setup import desired, ROOT
        output = desired(self.config, ROOT)
        output["STUDIO_START.md"] = b"New generated version"
        with patch("tools.studio_setup.desired", return_value=output):
            self.assertIn("update", [r["status"] for r in self.update()["files"]])
            self.update(apply=True)
            self.assertEqual(self.start.read_bytes(), b"New generated version")
            self.start.write_text("User customization", encoding="utf-8")
            self.assertEqual(self.update()["status"], "blocked")
            with self.assertRaises(ValueError):
                self.update(apply=True)
            self.assertEqual(self.start.read_text(encoding="utf-8"), "User customization")

    def test_identical_unmanaged_never_adopted(self):
        from tools.studio_setup import desired, ROOT
        output = desired(self.config, ROOT)
        self.start.write_bytes(output["STUDIO_START.md"])
        self.install(apply=True)
        self.assertNotIn("STUDIO_START.md", json.loads(self.manifest.read_text())["owned"])
        output["STUDIO_START.md"] = b"New generated version"
        with patch("tools.studio_setup.desired", return_value=output):
            self.assertEqual(self.update()["status"], "blocked")

    def test_retired_retained_and_missing_restored(self):
        self.install(apply=True)
        from tools.studio_setup import desired, ROOT
        output = desired(self.config, ROOT)
        removed = next(p for p in output if p != "STUDIO_START.md")
        del output[removed]
        self.start.unlink()
        with patch("tools.studio_setup.desired", return_value=output):
            statuses = {r["path"]: r["status"] for r in self.update()["files"]}
            self.assertEqual(statuses[removed], "retired-retained")
            self.assertEqual(statuses["STUDIO_START.md"], "restore")
            self.update(apply=True)
        self.assertTrue((self.target / removed).exists())
        self.assertTrue(self.start.exists())

    def test_explicit_budget_no_overwrite(self):
        self.install(apply=True, budget_policy=self.budget)
        path = self.note.parent / ".studio-budget/policy.json"
        before = path.read_bytes()
        self.update(apply=True, budget_policy=self.budget)
        self.assertEqual(path.read_bytes(), before)
        with self.assertRaises(ValueError):
            self.update(apply=True, budget_policy=dict(self.budget, project_tokens=40000))
        self.assertEqual(path.read_bytes(), before)

    def test_invalid_budget_preflight(self):
        with self.assertRaises(ValueError):
            self.install(apply=True, budget_policy={})
        self.assertFalse(self.manifest.exists())
        self.assertFalse(self.note.exists())

    def test_separate_roots_and_project_slug(self):
        with self.assertRaises(ValueError):
            setup(self.target, self.target, self.project, config=self.config)
        with self.assertRaises(ValueError):
            setup(self.target, self.vault, "../outside", config=self.config)
        nested = self.target / "vault"
        nested.mkdir()
        with self.assertRaises(ValueError):
            setup(self.target, nested, self.project, config=self.config)

    def test_symlink_and_malformed_manifest(self):
        try:
            self.start.symlink_to(self.vault / "outside")
        except OSError:
            self.skipTest("Symlinks unavailable")
        with self.assertRaises(ValueError):
            self.install(apply=True)
        self.start.unlink()
        self.install(apply=True)
        data = json.loads(self.manifest.read_text())
        data["owned"]["../outside"] = "0"*64
        self.manifest.write_text(json.dumps(data), encoding="utf-8")
        with self.assertRaises(ValueError):
            self.update(apply=True)
        self.assertEqual(self.doctor()["status"], "blocked")

    def test_update_requires_manifest_and_selection_unchanged(self):
        with self.assertRaises(ValueError):
            self.update()
        self.install(apply=True)
        with self.assertRaises(ValueError):
            setup(self.target, self.vault, self.project, config=selection("claude"))
        with self.assertRaises(ValueError):
            setup(self.target, self.vault, "other", update=True)

    def test_doctor_read_only_and_no_live_support_claim(self):
        self.install(apply=True, budget_policy=self.budget)
        before = self.manifest.read_bytes()
        with patch("tools.studio_setup.detect", return_value={
            h: {"executable": "/fixture", "native_support_verified": False}
            for h in ("codex", "claude", "antigravity")}):
            catalog = snapshot("codex", "operator-picker", [{"model": "fixture", "effort": "low"}])
            policy = {"host": "codex", "pairs": [dict(model="fixture", effort="low", tier=4,
                effort_rank=1, cost_rank=1, available=True, authorized=True, included=True)]}
            result = self.doctor(catalog=catalog, policy=policy)
            self.assertFalse(result["native_execution_verified"])
            self.assertEqual(result["status"], "local-checks-passed")
            self.assertEqual(self.doctor(catalog=dict(catalog, observed_at=0), policy=policy)["status"], "blocked")
            self.assertEqual(self.doctor(catalog=catalog, policy=None)["status"], "blocked")
        self.assertEqual(self.manifest.read_bytes(), before)

    def test_outstanding_reservations_block_setup_changes(self):
        self.install(apply=True, budget_policy=self.budget)
        ledger = self.note.parent / ".studio-budget/ledger.json"
        ledger.write_text(json.dumps({"schema_version": 1, "attempts": [
            dict(dispatch_id="DSP-" + "0"*64, task_id="TASK-" + "1"*32, phase="owner",
                 role="gameplay-programmer", model="fixture", effort="low", reserved_tokens=4000,
                 status="reserved", total_tokens=None, created="fixture", settled=None)
        ]}), encoding="utf-8")
        before = self.manifest.read_bytes()
        result = self.update()
        self.assertEqual(result["status"], "blocked")
        self.assertEqual(result["outstanding_reservations"], 1)
        with self.assertRaises(ValueError):
            self.update(apply=True)
        self.assertEqual(self.manifest.read_bytes(), before)
        self.assertIn("reservations", [c["check"] for c in self.doctor()["checks"]])

    def test_oversize_owned_history_refuses_update(self):
        self.install(apply=True)
        data = json.loads(self.manifest.read_text())
        data["owned"].update({f".agents/skills/retired-{i}/SKILL.md": "0"*64
                              for i in range(300-len(data["owned"]))})
        self.manifest.write_text(json.dumps(data), encoding="utf-8")
        from tools.studio_setup import desired, ROOT
        output = desired(self.config, ROOT)
        output[".agents/skills/new-fixture/SKILL.md"] = b"new"
        with patch("tools.studio_setup.desired", return_value=output):
            with self.assertRaises(ValueError):
                self.update(apply=True)
        self.assertFalse((self.target / ".agents/skills/new-fixture/SKILL.md").exists())

    def test_exact_preview_confirmation(self):
        preview = self.install()
        self.assertEqual(preview["preview_sha256"], self.install()["preview_sha256"])
        with self.assertRaises(ValueError):
            self.install(apply=True, confirm_sha256="0"*64)
        self.assertFalse(self.manifest.exists())
        self.install(apply=True, confirm_sha256=preview["preview_sha256"])
        self.assertTrue(self.manifest.exists())

    def test_changed_state_or_budget_invalidates_confirmation(self):
        preview = self.install(budget_policy=self.budget)
        with self.assertRaises(ValueError):
            self.install(apply=True, budget_policy=dict(self.budget, project_tokens=40000),
                         confirm_sha256=preview["preview_sha256"])
        self.note.parent.mkdir(parents=True)
        self.note.write_text("Existing state", encoding="utf-8")
        with self.assertRaises(ValueError):
            self.install(apply=True, budget_policy=self.budget, confirm_sha256=preview["preview_sha256"])
        self.assertFalse(self.manifest.exists())
        self.assertEqual(self.note.read_text(encoding="utf-8"), "Existing state")

    def test_confirmation_bound_to_update_and_target(self):
        self.install(apply=True)
        preview = self.update()
        with self.assertRaises(ValueError):
            self.install(apply=True, confirm_sha256=preview["preview_sha256"])
        other = self.target.parent / "other-game"
        other.mkdir()
        with self.assertRaises(ValueError):
            setup(other, self.vault, self.project, config=self.config, apply=True,
                  confirm_sha256=preview["preview_sha256"])
        self.assertFalse(list(other.iterdir()))

    def test_existing_nested_vault_preview_apply_update_doctor(self):
        self.vault = self.target / "cofre de contexto" / "projeto-axé"
        self.vault.mkdir(parents=True)
        self.note = self.vault / "03-Projects" / self.project / "State.md"
        original = self.vault / "00 - Início.md"
        original.write_text("# Existing knowledge", encoding="utf-8")
        config = self.vault / ".obsidian"
        config.mkdir()
        settings = config / "app.json"
        settings.write_bytes(b'{"existing":true}')
        before = {p.relative_to(self.vault): p.read_bytes() for p in self.vault.rglob("*") if p.is_file()}
        preview = self.install(allow_nested_vault=True)
        self.assertEqual(preview["status"], "preview")
        self.assertEqual(preview["vault_layout"], "nested")
        self.assertFalse(self.manifest.exists())
        self.assertFalse(self.note.exists())
        self.install(allow_nested_vault=True, apply=True, confirm_sha256=preview["preview_sha256"])
        self.assertTrue(self.note.exists())
        self.assertTrue(self.manifest.exists())
        self.note.write_text("[[00 - Início]]", encoding="utf-8")
        update = self.update(allow_nested_vault=True)
        self.update(allow_nested_vault=True, apply=True, confirm_sha256=update["preview_sha256"])
        self.assertEqual(self.note.read_text(encoding="utf-8"), "[[00 - Início]]")
        for path, raw in before.items():
            self.assertEqual((self.vault / path).read_bytes(), raw)
        checks = {row["check"]: row for row in self.doctor(allow_nested_vault=True)["checks"]}
        self.assertEqual(checks["installation"]["status"], "ok")
        self.assertEqual(checks["vault-layout"]["status"], "unverified")
        self.assertEqual(checks["project-state"]["status"], "ok")
        with self.assertRaises(ValueError):
            self.doctor()

    def test_nested_vault_requires_opt_in_and_disjoint_framework(self):
        nested = self.target / "vault"
        nested.mkdir()
        for target, vault, root in (
            (self.target, self.target, self.target.parent / "framework"),
            (nested, self.target, self.target.parent / "framework"),
            (self.target, nested, nested),
            (self.target, nested, self.target),
        ):
            root.mkdir(exist_ok=True)
            with self.assertRaises(ValueError):
                setup(target, vault, self.project, root=root, config=self.config, allow_nested_vault=True)
        with self.assertRaises(ValueError):
            self.install(allow_nested_vault=True)
        with self.assertRaises(ValueError):
            setup(self.target, nested, self.project, config=self.config)
        self.assertFalse(self.manifest.exists())

    def test_nested_vault_rejects_reserved_paths(self):
        for name in (".git", ".CoDeX", ".agents", ".claude"):
            nested = self.target / name / "vault"
            nested.mkdir(parents=True)
            with self.assertRaises(ValueError):
                setup(self.target, nested, self.project, config=self.config, allow_nested_vault=True)
        self.assertFalse(self.manifest.exists())

    def test_nested_vault_refuses_symlink_alias(self):
        nested = self.target / "real"
        nested.mkdir()
        alias = self.target / "alias"
        try:
            alias.symlink_to(nested, target_is_directory=True)
        except OSError:
            self.skipTest("Symlinks unavailable")
        with self.assertRaises(ValueError):
            setup(self.target, alias, self.project, config=self.config, allow_nested_vault=True)
        self.assertFalse(self.manifest.exists())

    def test_nested_vault_conflict_and_digest_binding(self):
        nested = self.target / "vault"
        nested.mkdir()
        preview = setup(self.target, nested, self.project, config=self.config, allow_nested_vault=True)
        other = self.target / "other"
        other.mkdir()
        with self.assertRaises(ValueError):
            setup(self.target, other, self.project, config=self.config, allow_nested_vault=True,
                  apply=True, confirm_sha256=preview["preview_sha256"])
        self.start.write_text("User file", encoding="utf-8")
        result = setup(self.target, nested, self.project, config=self.config, allow_nested_vault=True)
        self.assertEqual(result["status"], "blocked")
        with self.assertRaises(ValueError):
            setup(self.target, nested, self.project, config=self.config, allow_nested_vault=True, apply=True)
        self.assertFalse(list(nested.iterdir()))
        self.assertFalse(self.manifest.exists())
