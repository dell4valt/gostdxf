from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Union

from ezdxf.enums import MTextEntityAlignment
from ezdxf.enums import MTextParagraphAlignment
from ezdxf.tools.text import MTextEditor, ParagraphProperties

from xsectdxf.page_generator import Page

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

            # Изменяем слой, если указан
            if cell.layer != "":
                layer = cell.layer

            # Отрисовыем контуры ячейки и добавляем текст
            if cell.border:
                page.msp.add_lwpolyline(coord, close=True, dxfattribs={"layer": layer, "lineweight": cell.linewidth})
            if cell.text and cell.text_config:
                self._add_mtext(page, cell)

    def _get_left_top_corner_xy(self, page, cell):
        if cell.page_anchor == Anchor.LEFT_BOTTOM:
            x = page.x + self.margin_left
            y = page.y - page.get_page_height() + self.margin_bottom
        elif cell.page_anchor == Anchor.LEFT_TOP:
            x = page.x + self.margin_left
            y = page.y - self.margin_top

        elif cell.page_anchor == Anchor.RIGHT_BOTTOM:
            x = page.x + page.get_page_length() - self.margin_right
            y = page.y - page.get_page_height() + self.margin_bottom

        elif cell.page_anchor == Anchor.RIGHT_TOP:
            x = page.x + page.get_page_length() - self.margin_right
            y = page.y - self.margin_top

        elif cell.page_anchor == Anchor.CENTER:
            x = page.x + ((self.margin_left + (page.get_page_length() - self.margin_right)) / 2)
            y = page.y - ((self.margin_bottom + (page.get_page_height() - self.margin_top)) / 2)

        return (x, y)

    def _add_mtext(self, page: Page, cell: Cell):
        """Добавить MTEXT в ячейку с предсказуемым позиционированием"""
        config = cell.text_config

        # 1. Получаем прямоугольник ячейки в мировых координатах
        cell_rect = self._get_cell_rect_in_page(page, cell)

        # 2. Применяем отступы для создания текстовой области
        text_rect = self._apply_margins_to_rect(cell_rect, config)

        # 3. Для вертикального текста нужна отдельная логика расчета точки вставки
        if config.vertical or config.rotation in (90, -90, 270):
            # Вертикальный текст - рассчитываем точку вставки по особой логике
            insert_point, text_width = self._calculate_vertical_text_position(text_rect, config.entity_align, config)
        else:
            # Горизонтальный текст
            insert_point = self._calculate_insert_point(text_rect, config.entity_align)
            text_width = text_rect["right"] - text_rect["left"]

        # 4. Вычисляем доступную высоту для текста
        available_height = text_rect["top"] - text_rect["bottom"]

        # 5. Создаем MTEXT и настраиваем параграф
        editor = MTextEditor(cell.text)
        props = ParagraphProperties(align=config.text_align)
        editor.paragraph(props)

        mtext = page.msp.add_mtext(
            editor,
            dxfattribs={
                "layer": config.layer,
                "char_height": config.height,
                "style": config.style,
                "color": config.color,
                **config.dxfattribs,
            },
        )

        # 6. Устанавливаем ширину текстового поля
        # Для вертикального текста ширина должна быть равна высоте доступной области
        # Для горизонтального - ширине доступной области
        if config.vertical or config.rotation in (90, -90, 270):
            mtext.dxf.width = text_width
        else:
            mtext.dxf.width = text_width

        # 7. Устанавливаем положение текста
        mtext.set_location(
            insert=(insert_point[0], insert_point[1], 0), rotation=config.rotation, attachment_point=config.entity_align
        )

    def _calculate_vertical_text_position(
        self, rect: dict, entity_align: MTextEntityAlignment, config: TextConfig
    ) -> tuple:
        """Вычислить точку вставки для вертикального текста"""
        left, right = rect["left"], rect["right"]
        bottom, top = rect["bottom"], rect["top"]

        # Для вертикального текста высота области становится "шириной" текста
        text_width = top - bottom

        # Определяем точку вставки в зависимости от выравнивания
        # Для вертикального текста ось Y становится "горизонтальной" после поворота
        if entity_align == MTextEntityAlignment.TOP_LEFT:
            # После поворота 90° это будет левый верхний угол
            return (left, top), text_width
        elif entity_align == MTextEntityAlignment.MIDDLE_LEFT:
            # После поворота 90° это будет левый край по центру
            return (left, (bottom + top) / 2), text_width
        elif entity_align == MTextEntityAlignment.BOTTOM_LEFT:
            # После поворота 90° это будет левый нижний угол
            return (left, bottom), text_width
        elif entity_align == MTextEntityAlignment.TOP_CENTER:
            # После поворота 90° это будет центр верхнего края
            return ((left + right) / 2, top), text_width
        elif entity_align == MTextEntityAlignment.MIDDLE_CENTER:
            # После поворота 90° это будет центр ячейки
            return ((left + right) / 2, (bottom + top) / 2), text_width
        elif entity_align == MTextEntityAlignment.BOTTOM_CENTER:
            # После поворота 90° это будет центр нижнего края
            return ((left + right) / 2, bottom), text_width
        elif entity_align == MTextEntityAlignment.TOP_RIGHT:
            # После поворота 90° это будет правый верхний угол
            return (right, top), text_width
        elif entity_align == MTextEntityAlignment.MIDDLE_RIGHT:
            # После поворота 90° это будет правый край по центру
            return (right, (bottom + top) / 2), text_width
        elif entity_align == MTextEntityAlignment.BOTTOM_RIGHT:
            # После поворота 90° это будет правый нижний угол
            return (right, bottom), text_width
        else:
            return ((left + right) / 2, (bottom + top) / 2), text_width

    def _get_cell_rect_in_page(self, page: Page, cell: Cell) -> dict:
        """Получить прямоугольник ячейки в мировых координатах"""
        # Базовые координаты страницы
        page_left = page.x
        page_right = page.x + page.get_page_length()
        page_bottom = page.y - page.get_page_height()
        page_top = page.y

        # Вычисляем базовую точку привязки для ячейки
        if cell.page_anchor == Anchor.LEFT_BOTTOM:
            base_x = page_left + self.margin_left
            base_y = page_bottom + self.margin_bottom
        elif cell.page_anchor == Anchor.LEFT_TOP:
            base_x = page_left + self.margin_left
            base_y = page_top - self.margin_top
        elif cell.page_anchor == Anchor.RIGHT_BOTTOM:
            base_x = page_right - self.margin_right
            base_y = page_bottom + self.margin_bottom
        elif cell.page_anchor == Anchor.RIGHT_TOP:
            base_x = page_right - self.margin_right
            base_y = page_top - self.margin_top
        elif cell.page_anchor == Anchor.CENTER:
            base_x = page_left + (page.get_page_length() / 2)
            base_y = page_top - (page.get_page_height() / 2)

        # Получаем локальные координаты ячейки
        local_p1, local_p2 = cell.get_coords()

        # Преобразуем в мировые координаты
        world_p1 = (local_p1[0] + base_x, local_p1[1] + base_y)
        world_p2 = (local_p2[0] + base_x, local_p2[1] + base_y)

        # Определяем левый/правый и нижний/верхний углы
        left = min(world_p1[0], world_p2[0])
        right = max(world_p1[0], world_p2[0])
        bottom = min(world_p1[1], world_p2[1])
        top = max(world_p1[1], world_p2[1])

        return {
            "left": left,
            "right": right,
            "bottom": bottom,
            "top": top,
            "width": right - left,
            "height": top - bottom,
        }

    def _apply_margins_to_rect(self, rect: dict, config: TextConfig) -> dict:
        """Применить отступы к прямоугольнику"""
        return {
            "left": rect["left"] + config.horizontal_margin,
            "right": rect["right"] - config.horizontal_margin,
            "bottom": rect["bottom"] + config.vertical_margin,
            "top": rect["top"] - config.vertical_margin,
        }

    def _calculate_insert_point(self, rect: dict, entity_align: MTextEntityAlignment) -> tuple:
        """Вычислить точку вставки на основе выравнивания"""
        left, right = rect["left"], rect["right"]
        bottom, top = rect["bottom"], rect["top"]

        if entity_align == MTextEntityAlignment.TOP_LEFT:
            return (left, top)
        elif entity_align == MTextEntityAlignment.MIDDLE_LEFT:
            return (left, (bottom + top) / 2)
        elif entity_align == MTextEntityAlignment.BOTTOM_LEFT:
            return (left, bottom)
        elif entity_align == MTextEntityAlignment.TOP_CENTER:
            return ((left + right) / 2, top)
        elif entity_align == MTextEntityAlignment.MIDDLE_CENTER:
            return ((left + right) / 2, (bottom + top) / 2)
        elif entity_align == MTextEntityAlignment.BOTTOM_CENTER:
            return ((left + right) / 2, bottom)
        elif entity_align == MTextEntityAlignment.TOP_RIGHT:
            return (right, top)
        elif entity_align == MTextEntityAlignment.MIDDLE_RIGHT:
            return (right, (bottom + top) / 2)
        elif entity_align == MTextEntityAlignment.BOTTOM_RIGHT:
            return (right, bottom)
        else:
            return ((left + right) / 2, (bottom + top) / 2)  # fallback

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

    def _build_frame(self):
        pass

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
    border = True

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
        text_config: Optional[TextConfig] = None,
        **kwargs,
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
        self.text_config = text_config or TextConfig()

        for key, value in kwargs.items():
            setattr(self, key, value)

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


@dataclass
class TextConfig:
    """Конфигурация текста для ячейки"""

    layer: str = "ТЕКСТ"
    height: float = 2.5
    style: str = "OpenSans"
    color: int = 0  # black
    entity_align: MTextEntityAlignment = MTextEntityAlignment.MIDDLE_CENTER
    text_align: MTextParagraphAlignment = MTextParagraphAlignment.CENTER
    horizontal_margin: float = 0.5
    vertical_margin: float = 1
    rotation: float = 0.0
    line_spacing: float = 1.5
    char_spacing: float = 1.0
    wrap_text: bool = True
    bold: bool = False
    italic: bool = False
    vertical: bool = False
    underline: bool = False
    # Дополнительные атрибуты для DXF
    dxfattribs: Dict[str, Any] = field(default_factory=dict)

    def __post__init__(self):
        if self.rotation == 90 or self.rotation == -90:
            self.vertical = True


annot = TextConfig(layer="ТЕКСТ-РАМКА", height=2, style="OpenSans", entity_align=MTextEntityAlignment.MIDDLE_CENTER)
annot_vc = TextConfig(
    layer="ТЕКСТ-РАМКА",
    entity_align=MTextEntityAlignment.MIDDLE_CENTER,  # Исправлено на CENTER
    text_align=MTextParagraphAlignment.CENTER,
    rotation=90,
    vertical=True,
    horizontal_margin=0.5,  # Увеличим отступы
    vertical_margin=1,
)
annot_vl = TextConfig(
    layer="ТЕКСТ-РАМКА",
    entity_align=MTextEntityAlignment.MIDDLE_CENTER,  # Для выравнивания по "левому" краю
    text_align=MTextParagraphAlignment.LEFT,
    rotation=90,
    vertical=True,
    horizontal_margin=0.5,
    vertical_margin=1,
)
annot_page_format = TextConfig(
    layer="ТЕКСТ-ФОРМАТ-ЛИСТА",
    height=2,
    style="OpenSans",
    text_align=MTextParagraphAlignment.LEFT,
    horizontal_margin=0,
    vertical_margin=0,
)

test_text_config = TextConfig(
    layer="ТЕКСТ-ТЕСТ",
    height=2.5,
    style="OpenSans",
    text_align=MTextParagraphAlignment.CENTER,
    entity_align=MTextEntityAlignment.BOTTOM_RIGHT,
    horizontal_margin=0,
    vertical_margin=0,
)


class GOSTType3Frame(Frame):
    """Специализированный класс для ГОСТ типа 3"""

    # Стандартные отступы для рамок ГОСТ
    MARGIN_TOP = 5
    MARGIN_BOTTOM = 5
    MARGIN_LEFT = 20
    MARGIN_RIGHT = 5

    def __init__(self, page: Page = None):
        super().__init__(
            page=page,
            margin_top=self.MARGIN_TOP,
            margin_bottom=self.MARGIN_BOTTOM,
            margin_left=self.MARGIN_LEFT,
            margin_right=self.MARGIN_RIGHT,
        )

    def _build_frame(self):
        """Построение структуры рамки ГОСТ типа 3"""

        # Основные графы (1-9)
        main_cells = [
            # Графа 1
            Cell(
                0,
                45,
                120,
                10,
                text="",
                cell_anchor=Anchor.RIGHT_BOTTOM,
                page_anchor=Anchor.RIGHT_BOTTOM,
                text_config=annot,
            ),
            # Графа 2
            Cell(
                0,
                30,
                120,
                15,
                text="",
                cell_anchor=Anchor.RIGHT_BOTTOM,
                page_anchor=Anchor.RIGHT_BOTTOM,
                text_config=annot,
            ),
            # Графа 3
            Cell(
                -50,
                15,
                70,
                15,
                text="",
                cell_anchor=Anchor.RIGHT_BOTTOM,
                page_anchor=Anchor.RIGHT_BOTTOM,
                text_config=annot,
            ),
            # Графа 4
            Cell(
                -50,
                0,
                70,
                15,
                text="",
                cell_anchor=Anchor.RIGHT_BOTTOM,
                page_anchor=Anchor.RIGHT_BOTTOM,
                text_config=annot,
            ),
            # Графа 6
            Cell(
                -35,
                15,
                15,
                10,
                text="",
                cell_anchor=Anchor.RIGHT_BOTTOM,
                page_anchor=Anchor.RIGHT_BOTTOM,
                text_config=annot,
            ),
            Cell(
                -35,
                25,
                15,
                5,
                text="Стадия",
                cell_anchor=Anchor.RIGHT_BOTTOM,
                page_anchor=Anchor.RIGHT_BOTTOM,
                text_config=annot,
            ),
            # Графа 7
            Cell(
                -20,
                15,
                15,
                10,
                text="",
                cell_anchor=Anchor.RIGHT_BOTTOM,
                page_anchor=Anchor.RIGHT_BOTTOM,
                text_config=annot,
            ),
            Cell(
                -20,
                25,
                15,
                5,
                text="Лист",
                cell_anchor=Anchor.RIGHT_BOTTOM,
                page_anchor=Anchor.RIGHT_BOTTOM,
                text_config=annot,
            ),
            # Графа 8
            Cell(
                0,
                15,
                20,
                10,
                text="",
                cell_anchor=Anchor.RIGHT_BOTTOM,
                page_anchor=Anchor.RIGHT_BOTTOM,
                text_config=annot,
            ),
            Cell(
                0,
                25,
                20,
                5,
                text="Листов",
                cell_anchor=Anchor.RIGHT_BOTTOM,
                page_anchor=Anchor.RIGHT_BOTTOM,
                text_config=annot,
            ),
            # Графа 9
            Cell(
                0,
                0,
                50,
                15,
                text="",
                cell_anchor=Anchor.RIGHT_BOTTOM,
                page_anchor=Anchor.RIGHT_BOTTOM,
                text_config=annot,
            ),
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
                    text_config=annot_page_format,
                    border=False,
                )
            )

        # Табличные графы (10-13)
        self._add_table_cells(-165, 0, 5, 6, 20, 5, "", Anchor.RIGHT_BOTTOM, Anchor.RIGHT_BOTTOM)
        self._add_table_cells(-145, 0, 5, 6, 20, 5, "", Anchor.RIGHT_BOTTOM, Anchor.RIGHT_BOTTOM)
        self._add_table_cells(-130, 0, 5, 6, 15, 5, "", Anchor.RIGHT_BOTTOM, Anchor.RIGHT_BOTTOM)
        self._add_table_cells(-120, 0, 5, 6, 10, 5, "", Anchor.RIGHT_BOTTOM, Anchor.RIGHT_BOTTOM)

        # Графы изменений (14-19)
        change_cells = [
            # Графа 14
            Cell(
                -175,
                30,
                10,
                5,
                text="Изм.",
                cell_anchor=Anchor.RIGHT_BOTTOM,
                page_anchor=Anchor.RIGHT_BOTTOM,
                text_config=annot,
            ),
            # Графа 15
            Cell(
                -165,
                30,
                10,
                5,
                text="Кол.уч.",
                cell_anchor=Anchor.RIGHT_BOTTOM,
                page_anchor=Anchor.RIGHT_BOTTOM,
                text_config=annot,
            ),
            # Графа 16
            Cell(
                -155,
                30,
                10,
                5,
                text="Лист",
                cell_anchor=Anchor.RIGHT_BOTTOM,
                page_anchor=Anchor.RIGHT_BOTTOM,
                text_config=annot,
            ),
            # Графа 17
            Cell(
                -145,
                30,
                10,
                5,
                text="№ док.",
                cell_anchor=Anchor.RIGHT_BOTTOM,
                page_anchor=Anchor.RIGHT_BOTTOM,
                text_config=annot,
            ),
            # Графа 18
            Cell(
                -130,
                30,
                15,
                5,
                text="Подп.",
                cell_anchor=Anchor.RIGHT_BOTTOM,
                page_anchor=Anchor.RIGHT_BOTTOM,
                text_config=annot,
            ),
            # Графа 19
            Cell(
                -120,
                30,
                10,
                5,
                text="Дата.",
                cell_anchor=Anchor.RIGHT_BOTTOM,
                page_anchor=Anchor.RIGHT_BOTTOM,
                text_config=annot,
            ),
        ]

        self.add_cells(change_cells)

        # Табличные графы (14-19)
        self._add_table_cells(
            -175,
            35,
            5,
            4,
            10,
            5,
            "",
            Anchor.RIGHT_BOTTOM,
            Anchor.RIGHT_BOTTOM,
        )
        self._add_table_cells(-165, 35, 5, 4, 10, 5, "", Anchor.RIGHT_BOTTOM, Anchor.RIGHT_BOTTOM)
        self._add_table_cells(-155, 35, 5, 4, 10, 5, "", Anchor.RIGHT_BOTTOM, Anchor.RIGHT_BOTTOM)
        self._add_table_cells(-145, 35, 5, 4, 10, 5, "", Anchor.RIGHT_BOTTOM, Anchor.RIGHT_BOTTOM)
        self._add_table_cells(-130, 35, 5, 4, 15, 5, "", Anchor.RIGHT_BOTTOM, Anchor.RIGHT_BOTTOM)
        self._add_table_cells(-120, 35, 5, 4, 10, 5, "", Anchor.RIGHT_BOTTOM, Anchor.RIGHT_BOTTOM)

        # Графы(20-22)
        side_cells = [
            # Графа 20
            Cell(
                -7 - 5,
                0,
                5,
                25,
                text="Инв. № подл.",
                cell_anchor=Anchor.LEFT_BOTTOM,
                page_anchor=Anchor.LEFT_BOTTOM,
                text_config=annot_vc,
            ),
            Cell(
                -7,
                0,
                7,
                25,
                text="",
                cell_anchor=Anchor.LEFT_BOTTOM,
                page_anchor=Anchor.LEFT_BOTTOM,
                text_config=annot_vc,
            ),
            # Графа 21
            Cell(
                -7 - 5,
                25,
                5,
                35,
                text="Подп. и дата",
                cell_anchor=Anchor.LEFT_BOTTOM,
                page_anchor=Anchor.LEFT_BOTTOM,
                text_config=annot_vc,
            ),
            Cell(
                -7,
                25,
                7,
                35,
                text="",
                cell_anchor=Anchor.LEFT_BOTTOM,
                page_anchor=Anchor.LEFT_BOTTOM,
                text_config=annot_vc,
            ),
            # Графа 22
            Cell(
                -7 - 5,
                60,
                5,
                25,
                text="Взам. инв. №",
                cell_anchor=Anchor.LEFT_BOTTOM,
                page_anchor=Anchor.LEFT_BOTTOM,
                text_config=annot_vc,
            ),
            Cell(
                -7,
                60,
                7,
                25,
                text="",
                cell_anchor=Anchor.LEFT_BOTTOM,
                page_anchor=Anchor.LEFT_BOTTOM,
                text_config=annot_vc,
            ),
            # Согласовано
            Cell(
                -15,
                85,
                5,
                65,
                text="Согласовано",
                cell_anchor=Anchor.LEFT_BOTTOM,
                page_anchor=Anchor.LEFT_BOTTOM,
                text_config=annot_vl,
            ),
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
