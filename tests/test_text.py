import sys
from pathlib import Path

# Добавляем родительскую директорию в путь поиска модулей
p = Path(__file__).parents[1].absolute()
sys.path.append(str(p.absolute()))


from xsectdxf.text import FrameText


def test_frame_text_defaults():
    t = FrameText()
    assert t.shifr == ""
    assert t.project_name == ""
    assert t.document_type == ""
    assert t.document_name == ""
    assert t.stage == ""
    assert t.page is None
    assert t.pages_total is None
    assert t.organization == ""
    assert t.page_continuous is None


def test_frame_text_assign_values():
    t = FrameText(
        shifr="SH-1",
        project_name="Proj",
        document_type="Type",
        document_name="Doc",
        stage="S",
        page=2,
        pages_total=5,
        organization="Org",
        page_continuous=100,
    )

    assert t.shifr == "SH-1"
    assert t.project_name == "Proj"
    assert t.document_type == "Type"
    assert t.document_name == "Doc"
    assert t.stage == "S"
    assert t.page == 2
    assert t.pages_total == 5
    assert t.organization == "Org"
    assert t.page_continuous == 100
