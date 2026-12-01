import ast
import importlib.util
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPT_PATH = REPO_ROOT / "skills" / "_sc_pleading_base" / "build_reference_docx.py"


def _load_module():
    spec = importlib.util.spec_from_file_location("build_reference_docx", SCRIPT_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_build_reference_docx_sc_layout_and_footer_page_numbers(tmp_path, monkeypatch):
    mod = _load_module()
    out_docx = tmp_path / "reference.docx"
    monkeypatch.setattr(mod, "OUT_PATH", out_docx)

    mod.main()

    assert out_docx.exists()
    doc = Document(str(out_docx))
    section = doc.sections[0]

    assert round(section.page_height.cm, 1) == 29.7
    assert round(section.page_width.cm, 1) == 21.0
    assert round(section.left_margin.cm, 1) == 4.0
    assert round(section.right_margin.cm, 1) == 2.5
    assert round(section.top_margin.cm, 1) == 2.5
    assert round(section.bottom_margin.cm, 1) == 2.5

    footer_xml = section.footer._element.xml
    header_xml = section.header._element.xml
    assert "PAGE" in footer_xml
    assert "PAGE" not in header_xml
    assert section.footer.paragraphs[0].alignment == WD_ALIGN_PARAGRAPH.CENTER

    h2 = doc.styles["Heading 2"]
    assert h2.font.bold is True
    assert h2.font.underline is True
    assert h2.paragraph_format.alignment == WD_ALIGN_PARAGRAPH.CENTER

    h3 = doc.styles["Heading 3"]
    assert h3.font.bold is True
    assert h3.font.underline is not True
    assert h3.paragraph_format.alignment == WD_ALIGN_PARAGRAPH.LEFT

    full_text = "\n".join(p.text for p in doc.paragraphs)
    assert "IN THE SUPREME COURT OF INDIA" in full_text
    assert "S T A T E M E N T   O F   F A C T S" in full_text
    assert "BOMBAY" not in full_text.upper()
    assert "SECOND APPEAL" not in full_text.upper()


def test_build_reference_docx_no_unused_imports_or_variables():
    source = SCRIPT_PATH.read_text(encoding="utf-8")
    tree = ast.parse(source)

    imported_names = []
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom):
            imported_names.extend(alias.name for alias in node.names)

    assert "WD_ALIGN_VERTICAL" not in imported_names

    main_fn = next(
        n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "main"
    )
    assigned_p = [
        n
        for n in ast.walk(main_fn)
        if isinstance(n, ast.Assign)
        and any(isinstance(t, ast.Name) and t.id == "p" for t in n.targets)
    ]
    assert not assigned_p
