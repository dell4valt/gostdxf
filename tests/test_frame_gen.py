import sys
from pathlib import Path
import pytest
from unittest.mock import MagicMock


from ezdxf.enums import MTextEntityAlignment

# Добавляем родительскую директорию в путь поиска модулей
p = Path(__file__).parents[1].absolute()
sys.path.append(str(p.absolute()))

from gostdxf.frame_gen import Frame, Cell, Anchor
from gostdxf.text import TextConfig


# Dummy objects (mock ezdxf Page + Modelspace)
class DummyMSP:
    def __init__(self):
        self.add_lwpolyline = MagicMock()
        self.add_mtext = MagicMock()


class DummyPage:
    def __init__(self, x=0, y=100, length=210, height=297):
        self.x = x
        self.y = y
        self._length = length
        self._height = height
        self.msp = DummyMSP()

    def get_page_length(self):
        return self._length

    def get_page_height(self):
        return self._height


@pytest.fixture
def page():
    return DummyPage()


# Cell geometry tests
@pytest.mark.parametrize(
    "anchor,expected",
    [
        (Anchor.LEFT_BOTTOM, ((0, 0), (10, 5))),
        (Anchor.LEFT_TOP, ((0, 0), (10, -5))),
        (Anchor.RIGHT_BOTTOM, ((0, 0), (-10, 5))),
        (Anchor.RIGHT_TOP, ((0, 0), (-10, -5))),
        (Anchor.CENTER, ((-5, -2.5), (5, 2.5))),
    ],
)
def test_cell_get_coords(anchor, expected):
    cell = Cell(0, 0, 10, 5, cell_anchor=anchor)
    assert cell.get_coords() == expected


def test_cell_str():
    cell = Cell(1, 2, 3, 4, text="ABC")
    s = str(cell)
    assert "x=1" in s
    assert "y=2" in s
    assert "width=3" in s
    assert "height=4" in s
    assert "ABC" in s


# Frame rectangle math


def test_get_cell_rect_left_bottom(page):
    frame = Frame(page=page)

    cell = Cell(
        x=0,
        y=0,
        width=10,
        height=5,
        cell_anchor=Anchor.LEFT_BOTTOM,
        page_anchor=Anchor.LEFT_BOTTOM,
    )

    rect = frame._get_cell_rect_in_page(page, cell)

    assert rect["left"] == page.x + frame.margin_left
    assert rect["bottom"] == page.y - page.get_page_height() + frame.margin_bottom
    assert rect["width"] == 10
    assert rect["height"] == 5


def test_get_cell_rect_right_top(page):
    frame = Frame(page=page)

    cell = Cell(
        x=0,
        y=0,
        width=10,
        height=5,
        cell_anchor=Anchor.RIGHT_TOP,
        page_anchor=Anchor.RIGHT_TOP,
    )

    rect = frame._get_cell_rect_in_page(page, cell)

    assert rect["right"] == page.x + page.get_page_length() - frame.margin_right
    assert rect["top"] == page.y - frame.margin_top


def test_apply_margins_to_rect():
    frame = Frame()

    rect = {
        "left": 0,
        "right": 100,
        "bottom": 0,
        "top": 50,
    }

    cfg = TextConfig(horizontal_margin=5, vertical_margin=10)
    r = frame._apply_margins_to_rect(rect, cfg)

    assert r["left"] == 5
    assert r["right"] == 95
    assert r["bottom"] == 10
    assert r["top"] == 40


# Insert point calculation (horizontal text)
@pytest.mark.parametrize(
    "align,expected",
    [
        (MTextEntityAlignment.TOP_LEFT, (0, 10)),
        (MTextEntityAlignment.MIDDLE_LEFT, (0, 5)),
        (MTextEntityAlignment.BOTTOM_LEFT, (0, 0)),
        (MTextEntityAlignment.TOP_CENTER, (5, 10)),
        (MTextEntityAlignment.MIDDLE_CENTER, (5, 5)),
        (MTextEntityAlignment.BOTTOM_CENTER, (5, 0)),
        (MTextEntityAlignment.TOP_RIGHT, (10, 10)),
        (MTextEntityAlignment.MIDDLE_RIGHT, (10, 5)),
        (MTextEntityAlignment.BOTTOM_RIGHT, (10, 0)),
    ],
)
def test_calculate_insert_point(align, expected):
    frame = Frame()
    rect = {"left": 0, "right": 10, "bottom": 0, "top": 10}
    assert frame._calculate_insert_point(rect, align) == expected


# Vertical text positioning


@pytest.mark.parametrize(
    "align,expected_point",
    [
        (MTextEntityAlignment.TOP_LEFT, (0, 20)),
        (MTextEntityAlignment.MIDDLE_CENTER, (5, 10)),
        (MTextEntityAlignment.BOTTOM_RIGHT, (10, 0)),
    ],
)
def test_vertical_text_position(align, expected_point):
    frame = Frame()

    rect = {
        "left": 0,
        "right": 10,
        "bottom": 0,
        "top": 20,
    }

    cfg = TextConfig(rotation=90, vertical=True)

    pt, width = frame._calculate_vertical_text_position(rect, align, cfg)

    assert pt == expected_point
    assert width == 20


# Table cell generation


def test_add_table_cells_vertical(page):
    frame = Frame(page=page)

    frame._add_table_cells(
        x_start=0,
        y_start=0,
        count=3,
        width=10,
        height=5,
        direction="vertical",
    )

    assert len(frame.cells) == 4  # 3 + 1 bold
    assert frame.cells[-1].height == 15
    assert frame.cells[-1].width == 10


def test_add_table_cells_horizontal(page):
    frame = Frame(page=page)

    frame._add_table_cells(
        x_start=0,
        y_start=0,
        count=4,
        width=5,
        height=10,
        direction="horizontal",
    )

    assert len(frame.cells) == 5
    assert frame.cells[-1].width == 20
    assert frame.cells[-1].height == 10


def test_add_table_cells_invalid_direction(page):
    frame = Frame(page=page)

    with pytest.raises(ValueError):
        frame._add_table_cells(
            x_start=0,
            y_start=0,
            direction="diagonal",
        )


# Frame → Page integration
def test_insert_into_page_draws_polyline(page):
    frame = Frame(page=page)

    cell = Cell(
        x=0,
        y=0,
        width=10,
        height=5,
        page_anchor=Anchor.LEFT_BOTTOM,
    )

    frame.add_cell(cell)
    frame.insert_into_page(page)

    assert page.msp.add_lwpolyline.called


def test_insert_into_page_adds_mtext(page):
    frame = Frame(page=page)

    cell = Cell(
        x=0,
        y=0,
        width=50,
        height=10,
        text="TEST TEXT",
        page_anchor=Anchor.LEFT_TOP,
        text_config=TextConfig(),
    )

    frame.add_cell(cell)
    frame.insert_into_page(page)

    assert page.msp.add_mtext.called


def test_insert_into_page_no_border(page):
    frame = Frame(page=page)

    cell = Cell(
        x=0,
        y=0,
        width=10,
        height=5,
        page_anchor=Anchor.LEFT_BOTTOM,
    )
    cell.border = False

    frame.add_cell(cell)
    frame.insert_into_page(page)

    assert not page.msp.add_lwpolyline.called


# Frame center calculation


def test_get_frame_center(page):
    frame = Frame(page=page)
    x, y = frame.get_frame_center(page)

    assert isinstance(x, (int, float))
    assert isinstance(y, (int, float))


def test_type6_document_code_and_sheet_number():
    from gostdxf.frames import GOSTType6Frame
    from gostdxf.text import FrameText

    frame = GOSTType6Frame(text=FrameText(shifr="ГИ-12", page=7))
    cells = {(cell.x, cell.y, cell.width, cell.height): cell.text for cell in frame.cells}
    assert cells[-10, 0, 110, 15] == "ГИ-12"
    assert cells[0, 0, 10, 8] == 7
