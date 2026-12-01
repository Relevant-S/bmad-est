#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# dependencies = ["pyyaml"]
# ///
"""The module record agrees with the skills on disk, and with what BMad v7 will accept.

A skill can be complete, tested and green and still not install: under v6 that happened when
`est-architect` was missing from the plugin manifest. Under v7 the places a skill has to be named
are the record's `skills` list, the skill's own `bmod.toml`, the help routes and the declared
outputs. These tests hold them to each other, and hold `bmod.toml` to the schema that
`_bmad/scripts/bmod_utils.py` enforces — question defaults are strings, a key is a question or a
default but never both, no key starts with the module code.

When a BMad v7 `bmad` skill is reachable (`BMAD_SCRIPTS_DIR`, or installed above this checkout
or in the home directory), the record is also parsed by BMad's own `bmod_utils.py`, so the
schema checks here cannot drift from the real one unnoticed.
"""

import importlib.util
import os
import re
import sys
import tomllib
import unittest
from pathlib import Path

import yaml

RECORD = Path(__file__).resolve().parents[2]
SKILLS = RECORD.parent
MANIFEST = tomllib.loads((RECORD / "bmod.toml").read_text(encoding="utf-8"))
BMOD = MANIFEST["bmod"]
CODE = BMOD["code"]
QUESTIONS = BMOD.get("config_questions", [])
DEFAULTS = BMOD.get("config_defaults", {})
ROUTING = tomllib.loads((RECORD / "help" / "routing.toml").read_text(encoding="utf-8"))
SEMVER = re.compile(r"(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)(?:-[0-9A-Za-z.-]+)?(?:\+[0-9A-Za-z.-]+)?")


def member_dirs():
    return sorted(p for p in SKILLS.iterdir()
                  if p.is_dir() and p != RECORD and (p / "SKILL.md").exists())


def frontmatter(path):
    text = path.read_text(encoding="utf-8")
    match = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    return yaml.safe_load(match.group(1)) if match else None


def skill_of(reference):
    """`est-estimate (--mode quick)` names est-estimate; `bmad setup est` names bmad."""
    return reference.split()[0]


def find_bmad_scripts():
    env = os.environ.get("BMAD_SCRIPTS_DIR")
    candidates = [Path(env)] if env else []
    for base in Path(__file__).resolve().parents:
        candidates += [base / ".claude" / "skills" / "bmad" / "scripts",
                       base / ".agents" / "skills" / "bmad" / "scripts"]
    candidates += [Path.home() / ".claude" / "skills" / "bmad" / "scripts",
                   Path.home() / ".agents" / "skills" / "bmad" / "scripts"]
    return next((c for c in candidates if (c / "bmod_utils.py").is_file()), None)


class TheRecordIsTheRecord(unittest.TestCase):
    def test_the_folder_is_named_for_the_code(self):
        self.assertEqual(RECORD.name, f"bmod-{CODE}")

    def test_the_stub_says_never_invoke(self):
        meta = frontmatter(RECORD / "SKILL.md")
        self.assertEqual(meta["name"], RECORD.name)
        self.assertEqual(meta["description"], "Required bmod metadata. Never invoke this skill.")

    def test_version_is_semver(self):
        self.assertRegex(BMOD["version"], SEMVER)

    def test_update_source_has_an_allowed_prefix(self):
        self.assertTrue(BMOD["update_source"].startswith(("github:", "https://", "file:", "plugin:")))

    def test_it_requires_the_v7_bmad_skill(self):
        required = {r["skill"]: r for r in BMOD["required_skills"]}
        self.assertIn("bmad", required)
        self.assertTrue(required["bmad"]["version"].startswith("7."))


class EverySkillIsAMember(unittest.TestCase):
    def test_every_listed_skill_exists_with_a_skill_md(self):
        for name in BMOD["skills"]:
            self.assertTrue((SKILLS / name / "SKILL.md").is_file(), f"{name} is listed but absent")

    def test_every_skill_on_disk_is_listed(self):
        """The v7 form of the bug this file first existed for: a skill the record does not list
        is not part of the module, so `bmad setup` neither updates it nor reports it missing."""
        self.assertEqual(sorted(p.name for p in member_dirs()), sorted(BMOD["skills"]))

    def test_no_skill_is_listed_twice(self):
        self.assertEqual(len(BMOD["skills"]), len(set(BMOD["skills"])))

    def test_every_member_names_this_record(self):
        for path in member_dirs():
            manifest = path / "bmod.toml"
            self.assertTrue(manifest.is_file(), f"{path.name} has no bmod.toml, so v7 does not "
                            "count it as a member and the help digest omits it")
            skill = tomllib.loads(manifest.read_text(encoding="utf-8"))["skill"]
            self.assertEqual(skill["bmod"], RECORD.name, path.name)
            self.assertEqual(skill["source"], BMOD["update_source"], path.name)

    def test_the_frontmatter_name_matches_the_directory(self):
        for path in member_dirs():
            self.assertEqual(path.name, frontmatter(path / "SKILL.md")["name"])

    def test_every_skill_says_when_to_use_it(self):
        for path in member_dirs():
            description = frontmatter(path / "SKILL.md")["description"]
            self.assertIn("use when", description.lower(), path.name)

    def test_declared_scripts_exist(self):
        for script in BMOD.get("scripts", []):
            self.assertTrue(script.startswith("scripts/"), script)
            self.assertTrue((RECORD / script).is_file(), f"{script} is declared but absent")


class ConfigQuestionsFollowTheV7Schema(unittest.TestCase):
    def test_questions_carry_only_the_allowed_keys(self):
        for question in QUESTIONS:
            self.assertTrue({"key", "prompt", "default"} <= set(question), question)
            self.assertLessEqual(set(question), {"key", "prompt", "default", "scope"},
                                 f"{question['key']}: v7 questions have no type/options/example")

    def test_question_defaults_are_strings(self):
        for question in QUESTIONS:
            self.assertIsInstance(question["default"], str, question["key"])

    def test_scope_is_team_or_user(self):
        for question in QUESTIONS:
            self.assertIn(question.get("scope", "team"), ("team", "user"), question["key"])

    def test_no_key_is_both_a_question_and_a_default(self):
        self.assertFalse({q["key"] for q in QUESTIONS} & set(DEFAULTS))

    def test_no_key_starts_with_the_module_code(self):
        for key in [q["key"] for q in QUESTIONS] + list(DEFAULTS):
            self.assertFalse(key == CODE or key.startswith(f"{CODE}."), key)

    def test_no_key_is_asked_twice(self):
        keys = [q["key"] for q in QUESTIONS]
        self.assertEqual(len(keys), len(set(keys)))

    def test_typed_defaults_keep_their_type(self):
        """The reason these six are defaults rather than questions: an answer is always a string,
        and `"false"` is truthy."""
        self.assertIs(DEFAULTS["est_show_manual_baseline"], False)
        self.assertIs(DEFAULTS["est_report_calendar_duration"], True)
        self.assertIsInstance(DEFAULTS["est_min_calibration_samples"], int)
        self.assertIsInstance(DEFAULTS["est_sprint_length_days"], int)

    def test_the_thirteen_v6_settings_all_survive_under_their_old_names(self):
        """Every skill reads modules.est.<key>; renaming one would leave it reading nothing."""
        expected = {
            "est_output_folder", "est_default_fidelity", "est_default_team_profile",
            "est_output_formats", "est_show_manual_baseline", "est_report_calendar_duration",
            "est_roles", "est_house_platform", "est_diagram_renderer", "est_chromium_path",
            "est_min_calibration_samples", "est_sprint_length_days", "est_knowledge_pack_source",
        }
        self.assertEqual({q["key"] for q in QUESTIONS} | set(DEFAULTS), expected)

    def test_the_machine_specific_setting_is_personal(self):
        chromium = next(q for q in QUESTIONS if q["key"] == "est_chromium_path")
        self.assertEqual(chromium.get("scope"), "user")

    def test_the_output_folder_keeps_the_literal_project_root_token(self):
        folder = next(q for q in QUESTIONS if q["key"] == "est_output_folder")
        self.assertTrue(folder["default"].startswith("{project-root}/"))


class HelpRoutesResolve(unittest.TestCase):
    def setUp(self):
        self.known = set(BMOD["skills"]) | {"bmad"}

    def test_the_module_table_has_a_role(self):
        self.assertTrue(ROUTING["module"]["role"].strip())

    def test_every_route_is_complete(self):
        for route in ROUTING["routes"]:
            self.assertIn(route["kind"], ("entry", "state", "intent"), route)
            for field in ("when", "recommend", "why"):
                self.assertTrue(str(route.get(field, "")).strip(), f"{route} lacks {field}")

    def test_every_recommendation_names_a_real_skill(self):
        for route in ROUTING["routes"]:
            for reference in [route["recommend"], *route.get("alt", [])]:
                self.assertIn(skill_of(reference), self.known, reference)

    def test_every_skill_is_reachable_from_a_route(self):
        """A skill no route recommends is one the BMad Agent never suggests."""
        recommended = {skill_of(r["recommend"]) for r in ROUTING["routes"]}
        for name in BMOD["skills"]:
            self.assertIn(name, recommended)

    def test_every_route_topic_exists(self):
        for route in ROUTING["routes"]:
            if route.get("topic"):
                owner, stem = route["topic"].split("/")
                self.assertEqual(owner, CODE, route["topic"])
                self.assertTrue((RECORD / "help" / f"{stem}.md").is_file(), route["topic"])

    def test_topics_have_the_official_frontmatter_and_their_links_resolve(self):
        topics = sorted((RECORD / "help").glob("*.md"))
        self.assertTrue(topics)
        for path in topics:
            meta = frontmatter(path)
            self.assertIsNotNone(meta, path.name)
            for field in ("title", "when", "tags", "related"):
                self.assertIn(field, meta, f"{path.name} lacks {field}")
            for related in meta["related"]:
                owner, stem = related.split("/")
                self.assertEqual(owner, CODE, related)
                self.assertTrue((RECORD / "help" / f"{stem}.md").is_file(), f"{path.name} -> {related}")


class RosterMigrationAndOutputs(unittest.TestCase):
    def test_roster_members_are_installed_skills(self):
        roster = tomllib.loads((RECORD / "roster.toml").read_text(encoding="utf-8"))
        for member in roster["members"]:
            for field in ("code", "skill", "name", "icon", "title", "intro", "persona"):
                self.assertTrue(member.get(field), f"{member.get('code')} lacks {field}")
            self.assertIn(member["skill"], BMOD["skills"])

    def test_migrations_have_every_field_knowledge_py_requires(self):
        for path in sorted(RECORD.glob("migration-*.toml")):
            table = tomllib.loads(path.read_text(encoding="utf-8"))["migration"]
            for field in ("module", "from", "to", "title", "summary", "detect", "guide"):
                self.assertTrue(str(table.get(field, "")).strip(), f"{path.name} lacks {field}")
            self.assertTrue(table["checklist"] and all(isinstance(i, str) for i in table["checklist"]))
            self.assertEqual(table["module"], CODE)
            self.assertEqual(table["to"], BMOD["version"])

    def test_every_skill_declares_its_outputs(self):
        declared = yaml.safe_load((RECORD / "scripts" / "module-outputs.yaml").read_text(encoding="utf-8"))
        self.assertEqual(sorted(declared), sorted(BMOD["skills"]))


BMAD_SCRIPTS = find_bmad_scripts()


@unittest.skipIf(BMAD_SCRIPTS is None, "no BMad v7 bmad skill found; set BMAD_SCRIPTS_DIR")
class BmadItselfAcceptsTheRecord(unittest.TestCase):
    def test_bmod_utils_parses_the_record_and_every_member(self):
        sys.path.insert(0, str(BMAD_SCRIPTS))
        try:
            spec = importlib.util.spec_from_file_location("bmod_utils", BMAD_SCRIPTS / "bmod_utils.py")
            utils = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(utils)
        finally:
            sys.path.remove(str(BMAD_SCRIPTS))
        parsed = utils.read_bmod_file(RECORD / "bmod.toml").bmod
        self.assertEqual(parsed.code, CODE)
        self.assertEqual(len(parsed.questions), len(QUESTIONS))
        self.assertEqual(len(parsed.config_defaults), len(DEFAULTS))
        for path in member_dirs():
            self.assertEqual(utils.read_bmod_file(path / "bmod.toml").skill.bmod, RECORD.name)


if __name__ == "__main__":
    unittest.main()
