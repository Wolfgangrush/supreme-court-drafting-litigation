import importlib.util
import sys
from pathlib import Path

from docx import Document
from docx.enum.table import WD_ALIGN_VERTICAL
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPT_PATH = REPO_ROOT / "skills" / "_sc_pleading_base" / "fix_docx_tables.py"


def _load_module():
    spec = importlib.util.spec_from_file_location("fix_docx_tables", SCRIPT_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_profiles_sum_to_100():
    mod = _load_module()
    for col_count, percentages in mod.PROFILES.items():
        assert len(percentages) == col_count
        assert sum(percentages) == 100


def test_fix_docx_tables_cli_sets_fixed_layout_and_widths(tmp_path, monkeypatch):
    mod = _load_module()
    in_docx = tmp_path / "input.docx"
    out_docx = tmp_path / "output.docx"

    doc = Document()
    t5 = doc.add_table(rows=2, cols=5)
    for i, label in enumerate(["Sr.No", "Annx", "Particulars", "Date", "Pgs"]):
        t5.rows[0].cells[i].text = label
        t5.rows[1].cells[i].text = f"val{i}"

    t2 = doc.add_table(rows=2, cols=2)
    t2.rows[0].cells[0].text = "Date"
    t2.rows[0].cells[1].text = "Event"
    t2.rows[1].cells[0].text = "01.01.2025"
    t2.rows[1].cells[1].text = "Order passed"
    doc.save(str(in_docx))

    monkeypatch.setattr(
        sys, "argv", ["fix_docx_tables.py", str(in_docx), str(out_docx)]
    )
    mod.main()

    fixed = Document(str(out_docx))
    assert len(fixed.tables) == 2

    for table, expected_pcts in [(fixed.tables[0], [8, 8, 60, 14, 10]), (fixed.tables[1], [18, 82])]:
        layouts = table._tbl.tblPr.findall(qn("w:tblLayout"))
        assert len(layouts) == 1
        assert layouts[0].get(qn("w:type")) == "fixed"

        grid_cols = table._tbl.find(qn("w:tblGrid")).findall(qn("w:gridCol"))
        expected_twips = [str(int((14.5 * p / 100) * 567)) for p in expected_pcts]
        assert [gc.get(qn("w:w")) for gc in grid_cols] == expected_twips

        for cell in table.rows[0].cells:
            assert cell.vertical_alignment == WD_ALIGN_VERTICAL.CENTER
            for para in cell.paragraphs:
                assert para.alignment == WD_ALIGN_PARAGRAPH.CENTER
                assert para.paragraph_format.first_line_indent == 0
                assert all(run.bold is True for run in para.runs)


def test_fix_table_handles_non_profile_column_count():
    mod = _load_module()
    doc = Document()
    table = doc.add_table(rows=1, cols=6)
    mod.fix_table(table)

    layouts = table._tbl.tblPr.findall(qn("w:tblLayout"))
    assert len(layouts) == 1
    assert layouts[0].get(qn("w:type")) == "fixed"

    grid_cols = table._tbl.find(qn("w:tblGrid")).findall(qn("w:gridCol"))
    expected = str(int((14.5 * (100 / 6) / 100) * 567))
    assert [gc.get(qn("w:w")) for gc in grid_cols] == [expected] * 6


def test_lock_header_row_handles_empty_table():
    mod = _load_module()
    empty_table = type("EmptyTable", (), {"rows": []})()
    mod.lock_header_row(empty_table)
