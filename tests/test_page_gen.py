import sys
from pathlib import Path
from unittest.mock import MagicMock, call

# Добавляем родительскую директорию в путь поиска модулей
p = Path(__file__).parents[1].absolute()
sys.path.append(str(p.absolute()))

from xsectdxf.page_formats import PageFormat
from xsectdxf.page_gen import Page


def make_mocks():
    msp = MagicMock()
    doc = MagicMock()
    return doc, msp


def build_expected_vertices(x, y, width, height, i):
    left_x = x + width * (i - 1)
    right_x = x + width * i
    return [(left_x, y), (left_x, y - height), (right_x, y - height), (right_x, y)]


def test_draw_page_frame_single_multiplier_calls_once_and_vertices():
    doc, msp = make_mocks()
    pf = PageFormat("A4", 100, 50)
    page = Page(pf, doc=doc, msp=msp, x=10, y=20, multiplier=1)

    page.draw_page_frame()

    expected = build_expected_vertices(10, 20, 100, 50, 1)
    msp.add_lwpolyline.assert_called_once_with(expected, close=True, dxfattribs={"layer": "О-РАЗГРАФКА-ЛИСТОВ"})


def test_draw_page_frame_multiple_multiplier_calls_and_vertices():
    doc, msp = make_mocks()
    pf = PageFormat("A4", 100, 50)
    page = Page(pf, doc=doc, msp=msp, x=10, y=20, multiplier=3)

    page.draw_page_frame()

    assert msp.add_lwpolyline.call_count == 3

    expected_calls = [
        call(build_expected_vertices(10, 20, 100, 50, 1), close=True, dxfattribs={"layer": "О-РАЗГРАФКА-ЛИСТОВ"}),
        call(build_expected_vertices(10, 20, 100, 50, 2), close=True, dxfattribs={"layer": "О-РАЗГРАФКА-ЛИСТОВ"}),
        call(build_expected_vertices(10, 20, 100, 50, 3), close=True, dxfattribs={"layer": "О-РАЗГРАФКА-ЛИСТОВ"}),
    ]

    # Сравниваем список вызовов в правильном порядке
    assert msp.add_lwpolyline.mock_calls == expected_calls


def test_draw_page_cut_line_uses_multiplier_and_layer():
    doc, msp = make_mocks()
    pf = PageFormat("A4", 100, 50)
    page = Page(pf, doc=doc, msp=msp, x=10, y=20, multiplier=2)

    page.draw_page_cut_line(layer="CUT-LAYER")

    x1 = 10
    y1 = 20
    x2 = 10 + 100 * 2
    y2 = 20 - 50
    expected = [(x1, y1), (x1, y2), (x2, y2), (x2, y1)]
    msp.add_lwpolyline.assert_called_once_with(expected, close=True, dxfattribs={"layer": "CUT-LAYER"})


def test_get_page_length_and_height():
    doc, msp = make_mocks()
    pf = PageFormat("A4", 80, 60)
    page = Page(pf, doc=doc, msp=msp, x=0, y=0, multiplier=4)

    assert page.get_page_length() == 80 * 4
    assert page.get_page_height() == 60


def test_draw_page_frame_with_zero_multiplier_does_not_call_add_lwpolyline():
    doc, msp = make_mocks()
    pf = PageFormat("A4", 100, 50)
    page = Page(pf, doc=doc, msp=msp, x=0, y=0, multiplier=0)

    page.draw_page_frame()

    # Для multiplier=0 цикл не выполняется, вызовов не должно быть
    assert msp.add_lwpolyline.call_count == 0


def test_page_points_and_corners():
    doc, msp = make_mocks()
    pf = PageFormat("A4", 100, 50)

    # Тест с multiplier=1
    page1 = Page(pf, doc=doc, msp=msp, x=10, y=20, multiplier=1)
    assert page1.get_top_left_point() == (10, 20)
    assert page1.get_bottom_left_point() == (10, -30)
    assert page1.get_bottom_right_point() == (110, -30)
    assert page1.get_top_right_point() == (110, 20)
    assert page1.get_all_corners() == [(10, 20), (10, -30), (110, -30), (110, 20)]
    assert page1.get_center_point() == (60, -5)

    # Тест с multiplier=3
    page3 = Page(pf, doc=doc, msp=msp, x=0, y=0, multiplier=3)
    assert page3.get_top_left_point() == (0, 0)
    assert page3.get_bottom_left_point() == (0, -50)
    assert page3.get_bottom_right_point() == (300, -50)
    assert page3.get_top_right_point() == (300, 0)
    assert page3.get_all_corners() == [(0, 0), (0, -50), (300, -50), (300, 0)]
    assert page3.get_center_point() == (150, -25)
