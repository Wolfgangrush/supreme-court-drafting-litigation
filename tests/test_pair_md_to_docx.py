import importlib.util
import os
import shutil
import stat
import subprocess
import sys
from pathlib import Path

from docx import Document
from docx.oxml.ns import qn

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPT_PATH = REPO_ROOT / "skills" / "_sc_pleading_base" / "pair_md_to_docx.sh"
BUILD_REF_PATH = REPO_ROOT / "skills" / "_sc_pleading_base" / "build_reference_docx.py"
BASH_BIN = shutil.which("bash") or "/bin/bash"


def _build_ref(out_path: Path):
    spec = importlib.util.spec_from_file_location("build_reference_docx", BUILD_REF_PATH)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mod.OUT_PATH = out_path
    mod.main()


def test_pair_md_to_docx_missing_args():
    res = subprocess.run([BASH_BIN, str(SCRIPT_PATH)], capture_output=True, text=True)
    assert res.returncode == 1
    assert "Usage:" in res.stderr


def test_pair_md_to_docx_missing_reference_and_input(tmp_path):
    md = tmp_path / "draft.md"
    md.write_text("# Test\n", encoding="utf-8")

    missing_ref = tmp_path / "missing-ref.docx"
    res = subprocess.run(
        [BASH_BIN, str(SCRIPT_PATH), str(md), str(missing_ref)],
        capture_output=True,
        text=True,
    )
    assert res.returncode == 2
    assert "reference.docx not found" in res.stderr

    real_ref = tmp_path / "reference.docx"
    _build_ref(real_ref)
    missing_md = tmp_path / "missing.md"
    res2 = subprocess.run(
        [BASH_BIN, str(SCRIPT_PATH), str(missing_md), str(real_ref)],
        capture_output=True,
        text=True,
    )
    assert res2.returncode == 2
    assert "input markdown not found" in res2.stderr


def test_pair_md_to_docx_preflight_requires_pandoc(tmp_path):
    md = tmp_path / "draft.md"
    md.write_text("# Test\n", encoding="utf-8")
    ref = tmp_path / "reference.docx"
    _build_ref(ref)

    tmp_bin = tmp_path / "bin"
    tmp_bin.mkdir()
    dirname_bin = shutil.which("dirname")
    if dirname_bin:
        (tmp_bin / "dirname").symlink_to(dirname_bin)
    py_wrapper = tmp_bin / "python3"
    py_wrapper.write_text(f'#!{BASH_BIN}\nexec "{sys.executable}" "$@"\n', encoding="utf-8")
    py_wrapper.chmod(py_wrapper.stat().st_mode | stat.S_IEXEC)

    res = subprocess.run(
        [BASH_BIN, str(SCRIPT_PATH), str(md), str(ref)],
        capture_output=True,
        text=True,
        env={"PATH": str(tmp_bin)},
    )
    assert res.returncode == 3
    assert "pandoc is required" in res.stderr


def test_pair_md_to_docx_runs_pandoc_and_fixes_tables(tmp_path):
    md = tmp_path / "draft.md"
    md.write_text("# IN THE SUPREME COURT OF INDIA\n", encoding="utf-8")
    ref = tmp_path / "reference.docx"
    _build_ref(ref)
    out = tmp_path / "draft.docx"

    tmp_bin = tmp_path / "bin"
    tmp_bin.mkdir()
    py_wrapper = tmp_bin / "python3"
    py_wrapper.write_text(f'#!{BASH_BIN}\nexec "{sys.executable}" "$@"\n', encoding="utf-8")
    py_wrapper.chmod(py_wrapper.stat().st_mode | stat.S_IEXEC)

    stub_pandoc = tmp_bin / "pandoc"
    stub_pandoc.write_text(
        f"""#!{sys.executable}
import sys
from docx import Document

args = sys.argv[1:]
out_idx = args.index("-o") + 1
out_path = args[out_idx]
doc = Document()
t = doc.add_table(rows=2, cols=5)
t.rows[0].cells[0].text = "Sr.No"
doc.save(out_path)
""",
        encoding="utf-8",
    )
    stub_pandoc.chmod(stub_pandoc.stat().st_mode | stat.S_IEXEC)

    env = dict(os.environ)
    env["PATH"] = f"{tmp_bin}:{env.get('PATH', '')}"

    res = subprocess.run(
        [BASH_BIN, str(SCRIPT_PATH), str(md), str(ref), str(out)],
        capture_output=True,
        text=True,
        env=env,
    )
    assert res.returncode == 0, res.stderr
    assert out.exists()

    rendered = Document(str(out))
    layouts = rendered.tables[0]._tbl.tblPr.findall(qn("w:tblLayout"))
    assert len(layouts) == 1
    assert layouts[0].get(qn("w:type")) == "fixed"
