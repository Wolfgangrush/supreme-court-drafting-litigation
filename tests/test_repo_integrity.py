import json
import re
import tomllib
from pathlib import Path

import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent


def _gemini_commands_dir() -> Path:
    for candidate in (".gemini/commands", ".gemini/commands"):
        path = REPO_ROOT / candidate
        if path.is_dir():
            return path
    raise AssertionError("Neither .gemini/commands nor .gemini/commands exists")


def _extract_frontmatter(md_path: Path) -> dict:
    text = md_path.read_text(encoding="utf-8")
    match = re.match(r"^---\n(.*?)\n---\n", text, re.DOTALL)
    assert match is not None, f"Missing YAML frontmatter in {md_path}"
    data = yaml.safe_load(match.group(1))
    assert isinstance(data, dict)
    return data


def test_plugin_json_schema_and_version_sync():
    plugin_json = REPO_ROOT / ".claude-plugin" / "plugin.json"
    data = json.loads(plugin_json.read_text(encoding="utf-8"))

    for key in ("name", "version", "description", "repository"):
        assert key in data and isinstance(data[key], str) and data[key].strip()

    changelog = (REPO_ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    match = re.search(r"^## \[(\d+\.\d+\.\d+(?:-[^\]]+)?)\]", changelog, re.MULTILINE)
    assert match is not None
    assert data["version"] == match.group(1)


def test_gemini_toml_commands_valid_and_sc_scoped():
    commands_dir = _gemini_commands_dir()
    toml_files = sorted(commands_dir.glob("*.toml"))
    assert len(toml_files) == 7

    for path in toml_files:
        parsed = tomllib.loads(path.read_text(encoding="utf-8"))
        assert isinstance(parsed.get("description"), str) and parsed["description"]
        assert isinstance(parsed.get("prompt"), str) and parsed["prompt"]
        prompt = parsed["prompt"]
        for ln in prompt.splitlines():  # may be named only to say it is NOT used
            if "bench-config.md" in ln:
                assert re.search(r"\b(no|not|never)\b", ln, re.I), ln
        for ln in prompt.splitlines():  # may be named only to say it is NOT used
            if "case-config.md" in ln:
                assert re.search(r"\b(no|not|never)\b", ln, re.I), ln
        assert "{{bench_config" not in prompt
        assert "{{case_config" not in prompt
        assert "ailawfirm-india" not in prompt
        if path.name != "pipeline.toml":
            assert "CLAUDE_PLUGIN_ROOT" in prompt


def test_agents_and_skills_frontmatter_and_no_skeleton_leftovers():
    agent_files = sorted((REPO_ROOT / "agents").glob("*/*.md"))
    assert len(agent_files) == 6
    for path in agent_files:
        fm = _extract_frontmatter(path)
        assert fm.get("name") == path.parent.name
        assert isinstance(fm.get("description"), str) and fm["description"]

    skill_files = sorted((REPO_ROOT / "skills").glob("*/SKILL.md"))
    assert len(skill_files) == 8
    for path in skill_files:
        fm = _extract_frontmatter(path)
        assert fm.get("name") == path.parent.name
        assert isinstance(fm.get("description"), str) and fm["description"]
        text = path.read_text(encoding="utf-8")
        assert "SKELETON v0.0.1" not in text
        assert "examples/slp-" not in text


def test_aor_certificate_verbatim_across_base_and_format():
    base = (REPO_ROOT / "skills" / "_sc_pleading_base" / "SKILL.md").read_text(
        encoding="utf-8"
    )
    fmt = (REPO_ROOT / "skills" / "_sc_pleading_base" / "FORMATTING.md").read_text(
        encoding="utf-8"
    )
    user_fmt = (
        REPO_ROOT / "skills" / "slp-civil-draft" / "format-from-user.md"
    ).read_text(encoding="utf-8")

    expected = (
        "Certified that the Special Leave Petition is confined only to the pleadings "
        "before the Court / Tribunal whose order is challenged and the other documents "
        "relied upon in those proceedings. No additional facts, documents or grounds "
        "have been taken therein or relied upon in the Special Leave Petition. It is "
        "further certified that the copies of the documents / annexures attached to the "
        "Special Leave Petition are necessary to answer the questions of law raised in "
        "the Petition or to make out grounds urged in the Special Leave Petition for "
        "consideration of this Hon'ble Court."
    )
    assert expected in base
    assert expected in fmt
    assert expected in user_fmt


def test_legal_accuracy_and_privacy_honesty():
    slp_crl = (REPO_ROOT / "skills" / "slp-criminal-draft" / "SKILL.md").read_text(
        encoding="utf-8"
    )
    refiner = (REPO_ROOT / "agents" / "refiner" / "refiner.md").read_text(
        encoding="utf-8"
    )
    assert "Section 528 of the Bharatiya Nagarik Suraksha Sanhita 2023" in slp_crl
    assert "Section 482 of the Code of Criminal Procedure 1973" in slp_crl
    assert "Section 528 of the Bharatiya Nagarik Suraksha Sanhita 2023" in refiner
    assert "Section 482 of the Code of Criminal Procedure 1973" in refiner

    tp_skill = (REPO_ROOT / "skills" / "transfer-petition-draft" / "SKILL.md").read_text(
        encoding="utf-8"
    )
    assert "Section 446 of the Bharatiya Nagarik Suraksha Sanhita" in tp_skill
    assert "Section 406 of the Bharatiya Nagarik Suraksha Sanhita" not in tp_skill

    base_skill = (REPO_ROOT / "skills" / "_sc_pleading_base" / "SKILL.md").read_text(
        encoding="utf-8"
    )
    assert "Order XLVII SC Rules 2013" in base_skill

    for doc_name in ("README.md", "PRIVACY.md", "README_GEMINI.md"):
        content = (REPO_ROOT / doc_name).read_text(encoding="utf-8")
        for forbidden in (
            "Cloud LLM vendors never see",
            "never leaves your machine",
            "LLM-blind",
            "zero data egress",
        ):
            assert forbidden.lower() not in content.lower()
