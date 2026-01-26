from numpy import full
from xsectdxf.page_generator import Page
from typing import Union, List
import ezdxf

BOLD_LINEWIDTH = 50
THIN_LINEWIDTH = 30


class Anchor:
    LEFT_BOTTOM = "LB"
    LEFT_TOP = "LT"
    RIGHT_BOTTOM = "RB"
    RIGHT_TOP = "RT"
    CENTER = "C"


class Frame:
    FRAME_LAYER_NAME = "О-РАМКА"
    TEXT_LAYER_NAME = "О-РАМКА-ТЕКСТ"

    MARGIN_FRAME = True
    TEXT = True

    def __init__(
        self,
        page: Page = None,
        margin_top: int = 5,
        margin_bottom: int = 5,
        margin_left: int = 20,
        margin_right: int = 5,
    ):
        self.page = page
        self.margin_top = margin_top
        self.margin_bottom = margin_bottom
        self.margin_left = margin_left
        self.margin_right = margin_right
        self.cells = []

        self._build_frame()
        if page:
            self.insert_into_page(page)

    def insert_into_page(self, page: Page):
        # Пересобираем рамку если при инициализации объекта не указана страница
        # (для корректного вывода формата страницы)
        if self.page is None:
            self.cells = []
            self.page = page
            self._build_frame()

        # Основная рамка
        if self.MARGIN_FRAME:
            frame_length = page.get_page_length() - self.margin_left - self.margin_right
            frame_height = page.get_page_height() - self.margin_top - self.margin_bottom

            self.add_cell(
                Cell(0, 0, frame_length, frame_height, "", cell_anchor=Anchor.LEFT_TOP, page_anchor=Anchor.LEFT_TOP)
            )

        # Ячейки рамки
        for cell in self.cells:
            x = page.x
            y = page.y

            if cell.page_anchor == Anchor.LEFT_BOTTOM:
                x = page.x + self.margin_left
                y = page.y - page.get_page_height() + self.margin_bottom
                xcenter = x + cell.width / 2
                ycenter = y + cell.height / 2
            elif cell.page_anchor == Anchor.LEFT_TOP:
                x = page.x + self.margin_left
                y = page.y - self.margin_top
                xcenter = x + cell.width / 2
                ycenter = y - cell.height / 2
            elif cell.page_anchor == Anchor.RIGHT_BOTTOM:
                x = page.x + page.get_page_length() - self.margin_right
                y = page.y - page.get_page_height() + self.margin_bottom
                xcenter = x - cell.width / 2 + cell.x
                ycenter = y + cell.height / 2 + cell.y
            elif cell.page_anchor == Anchor.RIGHT_TOP:
                x = page.x + page.get_page_length() - self.margin_right
                y = page.y - self.margin_top
                xcenter = x - cell.width / 2
                ycenter = y - cell.height / 2
            elif cell.page_anchor == Anchor.CENTER:
                x = page.x + ((self.margin_left + (page.get_page_length() - self.margin_right)) / 2)
                y = page.y - ((self.margin_bottom + (page.get_page_height() - self.margin_top)) / 2)
                xcenter = x
                ycenter = y

            coord = [
                (cell.coords[0][0] + x, cell.coords[0][1] + y),
                (cell.coords[0][0] + x, cell.coords[1][1] + y),
                (cell.coords[1][0] + x, cell.coords[1][1] + y),
                (cell.coords[1][0] + x, cell.coords[0][1] + y),
            ]

            layer = self.FRAME_LAYER_NAME
            if cell.layer != "":
                layer = cell.layer
            page.msp.add_lwpolyline(coord, close=True, dxfattribs={"layer": layer, "lineweight": cell.linewidth})

            if cell.text != "":
                page.msp.add_text(cell.text).set_placement(
                    (xcenter, ycenter),
                    align=ezdxf.enums.TextEntityAlignment.MIDDLE_CENTER,
                )

    def add_cell(self, cell):
        """Добавить одну ячейку"""
        self.cells.append(cell)

    def add_cells(self, cells):
        """Добавить список из нескольких ячеек"""
        self.cells.extend(cells)

    def get_frame_center(self, page: Page):
        x = page.x + ((self.margin_left + (page.get_page_length() - self.margin_right)) / 2)
        y = page.y - ((self.margin_bottom + (page.get_page_height() - self.margin_top)) / 2)
        return x, y

    def _add_table_cells(
        self,
        x_start: float,
        y_start: float,
        step: float = 5,
        count: int = 1,
        width: float = 20,
        height: float = 5,
        text_template: Union[str, List[str]] = "",
        cell_anchor: str = Anchor.RIGHT_BOTTOM,
        page_anchor: str = Anchor.RIGHT_BOTTOM,
        direction: str = "vertical",
    ):
        cells = []

        for i in range(count):
            if direction == "vertical":
                x = x_start
                y = y_start + i * step
            elif direction == "horizontal":
                x = x_start + i * step
                y = y_start
            else:
                raise ValueError(f"Direction must be 'vertical' or 'horizontal', recived: {direction}")

            cells.append(
                Cell(
                    x,
                    y,
                    width,
                    height,
                    text=text_template,
                    cell_anchor=cell_anchor,
                    page_anchor=page_anchor,
                    linewidth=THIN_LINEWIDTH,
                )
            )

        # Grouping cells with bold border
        full_width = width
        full_height = height

        if direction == "vertical":
            full_height = height * count

        elif direction == "horizontal":
            full_width = width * count

        cells.append(
            Cell(
                x_start,
                y_start,
                full_width,
                full_height,
                text="",
                cell_anchor=cell_anchor,
                page_anchor=page_anchor,
                linewidth=BOLD_LINEWIDTH,
            )
        )
        self.add_cells(cells)


class Cell:
    def __init__(
        self,
        x,
        y,
        width,
        height,
        text="",
        cell_anchor=Anchor.LEFT_BOTTOM,
        page_anchor=Anchor.LEFT_BOTTOM,
        linewidth=BOLD_LINEWIDTH,
        layer="",
    ):
        self.x = x
        self.y = y

        self.width = width
        self.height = height
        self.cell_anchor = cell_anchor
        self.page_anchor = page_anchor

        self.coords = self.get_coords()
        self.text = text
        self.linewidth = linewidth
        self.layer = layer

    def get_coords(self):
        if self.cell_anchor == Anchor.LEFT_BOTTOM:
            return (self.x, self.y), (self.x + self.width, self.y + self.height)
        elif self.cell_anchor == Anchor.LEFT_TOP:
            return (self.x, self.y), (self.x + self.width, self.y - self.height)
        elif self.cell_anchor == Anchor.RIGHT_BOTTOM:
            return (self.x, self.y), (self.x - self.width, self.y + self.height)
        elif self.cell_anchor == Anchor.RIGHT_TOP:
            return (self.x, self.y), (self.x - self.width, self.y - self.height)
        elif self.cell_anchor == Anchor.CENTER:
            return (self.x - self.width / 2, self.y - self.height / 2), (
                self.x + self.width / 2,
                self.y + self.height / 2,
            )

    def __str__(self):
        return f"Cell(x={self.x}, y={self.y}, width={self.width}, height={self.height}, text={self.text})"

    def set_text(self, text):
        self.text = text


class GOSTType3Frame(Frame):
    """Специализированный класс для ГОСТ типа 3"""

    # Стандартные отступы для ГОСТ типа 3
    GOST_MARGIN_TOP = 5
    GOST_MARGIN_BOTTOM = 5
    GOST_MARGIN_LEFT = 20
    GOST_MARGIN_RIGHT = 5

    def __init__(self, page: Page = None):
        super().__init__(
            page=page,
            margin_top=self.GOST_MARGIN_TOP,
            margin_bottom=self.GOST_MARGIN_BOTTOM,
            margin_left=self.GOST_MARGIN_LEFT,
            margin_right=self.GOST_MARGIN_RIGHT,
        )

        self._build_frame()
        if page:
            self.insert_into_page(page)

    def _build_frame(self):
        """Построение структуры рамки ГОСТ типа 3"""

        # Основные графы (1-9)
        main_cells = [
            # Графа 1
            Cell(0, 45, 120, 10, text="1", cell_anchor=Anchor.RIGHT_BOTTOM, page_anchor=Anchor.RIGHT_BOTTOM),
            # Графа 2
            Cell(0, 30, 120, 15, text="2", cell_anchor=Anchor.RIGHT_BOTTOM, page_anchor=Anchor.RIGHT_BOTTOM),
            # Графа 3
            Cell(-50, 15, 70, 15, text="3", cell_anchor=Anchor.RIGHT_BOTTOM, page_anchor=Anchor.RIGHT_BOTTOM),
            # Графа 4
            Cell(-50, 0, 70, 15, text="4", cell_anchor=Anchor.RIGHT_BOTTOM, page_anchor=Anchor.RIGHT_BOTTOM),
            # Графа 6
            Cell(-35, 15, 15, 10, text="6", cell_anchor=Anchor.RIGHT_BOTTOM, page_anchor=Anchor.RIGHT_BOTTOM),
            Cell(-35, 25, 15, 5, text="Стадия", cell_anchor=Anchor.RIGHT_BOTTOM, page_anchor=Anchor.RIGHT_BOTTOM),
            # Графа 7
            Cell(-20, 15, 15, 10, text="7", cell_anchor=Anchor.RIGHT_BOTTOM, page_anchor=Anchor.RIGHT_BOTTOM),
            Cell(-20, 25, 15, 5, text="Лист", cell_anchor=Anchor.RIGHT_BOTTOM, page_anchor=Anchor.RIGHT_BOTTOM),
            # Графа 8
            Cell(0, 15, 20, 10, text="8", cell_anchor=Anchor.RIGHT_BOTTOM, page_anchor=Anchor.RIGHT_BOTTOM),
            Cell(0, 25, 20, 5, text="Листов", cell_anchor=Anchor.RIGHT_BOTTOM, page_anchor=Anchor.RIGHT_BOTTOM),
            # Графа 9
            Cell(0, 0, 50, 15, text="9", cell_anchor=Anchor.RIGHT_BOTTOM, page_anchor=Anchor.RIGHT_BOTTOM),
        ]

        self.add_cells(main_cells)

        if self.page:
            # Графа формат листа
            multiplier_str = ""
            page_height = self.page.page_format.height
            page_width = self.page.page_format.width * self.page.multiplier
            if self.page.multiplier > 1:
                multiplier_str = f"×{self.page.multiplier}"

            self.add_cell(
                Cell(
                    0,
                    0,
                    45,
                    -5,
                    f"Формат {self.page.page_format.name}{multiplier_str} ({page_height}×{page_width} мм)",
                    cell_anchor=Anchor.RIGHT_BOTTOM,
                    page_anchor=Anchor.RIGHT_BOTTOM,
                    linewidth=0,
                    layer="Defpoints",
                )
            )

        # Табличные графы (10-13)
        self._add_table_cells(-165, 0, 5, 6, 20, 5, "10", Anchor.RIGHT_BOTTOM, Anchor.RIGHT_BOTTOM)
        self._add_table_cells(-145, 0, 5, 6, 20, 5, "11", Anchor.RIGHT_BOTTOM, Anchor.RIGHT_BOTTOM)
        self._add_table_cells(-130, 0, 5, 6, 15, 5, "12", Anchor.RIGHT_BOTTOM, Anchor.RIGHT_BOTTOM)
        self._add_table_cells(-120, 0, 5, 6, 10, 5, "13", Anchor.RIGHT_BOTTOM, Anchor.RIGHT_BOTTOM)

        # Графы изменений (14-19)
        change_cells = [
            # Графа 14
            Cell(-175, 30, 10, 5, text="Изм.", cell_anchor=Anchor.RIGHT_BOTTOM, page_anchor=Anchor.RIGHT_BOTTOM),
            # Графа 15
            Cell(-165, 30, 10, 5, text="Кол.уч.", cell_anchor=Anchor.RIGHT_BOTTOM, page_anchor=Anchor.RIGHT_BOTTOM),
            # Графа 16
            Cell(-155, 30, 10, 5, text="Лист", cell_anchor=Anchor.RIGHT_BOTTOM, page_anchor=Anchor.RIGHT_BOTTOM),
            # Графа 17
            Cell(-145, 30, 10, 5, text="№ док.", cell_anchor=Anchor.RIGHT_BOTTOM, page_anchor=Anchor.RIGHT_BOTTOM),
            # Графа 18
            Cell(-130, 30, 15, 5, text="Подп.", cell_anchor=Anchor.RIGHT_BOTTOM, page_anchor=Anchor.RIGHT_BOTTOM),
            # Графа 19
            Cell(-120, 30, 10, 5, text="Дата.", cell_anchor=Anchor.RIGHT_BOTTOM, page_anchor=Anchor.RIGHT_BOTTOM),
        ]

        self.add_cells(change_cells)

        # Табличные графы (14-19)
        self._add_table_cells(-175, 35, 5, 4, 10, 5, "14", Anchor.RIGHT_BOTTOM, Anchor.RIGHT_BOTTOM)
        self._add_table_cells(-165, 35, 5, 4, 10, 5, "15", Anchor.RIGHT_BOTTOM, Anchor.RIGHT_BOTTOM)
        self._add_table_cells(-155, 35, 5, 4, 10, 5, "16", Anchor.RIGHT_BOTTOM, Anchor.RIGHT_BOTTOM)
        self._add_table_cells(-145, 35, 5, 4, 10, 5, "17", Anchor.RIGHT_BOTTOM, Anchor.RIGHT_BOTTOM)
        self._add_table_cells(-130, 35, 5, 4, 15, 5, "18", Anchor.RIGHT_BOTTOM, Anchor.RIGHT_BOTTOM)
        self._add_table_cells(-120, 35, 5, 4, 10, 5, "19", Anchor.RIGHT_BOTTOM, Anchor.RIGHT_BOTTOM)

        # Графы(20-22)
        side_cells = [
            # Графа 20
            Cell(-7 - 5, 0, 5, 25, text="", cell_anchor=Anchor.LEFT_BOTTOM, page_anchor=Anchor.LEFT_BOTTOM),
            Cell(-7, 0, 7, 25, text="", cell_anchor=Anchor.LEFT_BOTTOM, page_anchor=Anchor.LEFT_BOTTOM),
            # Графа 21
            Cell(-7 - 5, 25, 5, 35, text="", cell_anchor=Anchor.LEFT_BOTTOM, page_anchor=Anchor.LEFT_BOTTOM),
            Cell(-7, 25, 7, 35, text="", cell_anchor=Anchor.LEFT_BOTTOM, page_anchor=Anchor.LEFT_BOTTOM),
            # Графа 22
            Cell(-7 - 5, 60, 5, 25, text="", cell_anchor=Anchor.LEFT_BOTTOM, page_anchor=Anchor.LEFT_BOTTOM),
            Cell(-7, 60, 7, 25, text="", cell_anchor=Anchor.LEFT_BOTTOM, page_anchor=Anchor.LEFT_BOTTOM),
            # Согласовано
            Cell(-15, 85, 5, 65, text="", cell_anchor=Anchor.LEFT_BOTTOM, page_anchor=Anchor.LEFT_BOTTOM),
        ]

        self.add_cells(side_cells)

        self._add_table_cells(
            -10,
            85,
            5,
            2,
            5,
            20,
            cell_anchor=Anchor.LEFT_BOTTOM,
            page_anchor=Anchor.LEFT_BOTTOM,
            direction="horizontal",
        )
        self._add_table_cells(
            -10,
            105,
            5,
            2,
            5,
            20,
            cell_anchor=Anchor.LEFT_BOTTOM,
            page_anchor=Anchor.LEFT_BOTTOM,
            direction="horizontal",
        )
        self._add_table_cells(
            -10,
            125,
            5,
            2,
            5,
            15,
            cell_anchor=Anchor.LEFT_BOTTOM,
            page_anchor=Anchor.LEFT_BOTTOM,
            direction="horizontal",
        )
        self._add_table_cells(
            -10,
            140,
            5,
            2,
            5,
            10,
            cell_anchor=Anchor.LEFT_BOTTOM,
            page_anchor=Anchor.LEFT_BOTTOM,
            direction="horizontal",
        )
