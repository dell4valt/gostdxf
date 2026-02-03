from typing import List, Optional, Union, Dict

from ezdxf.enums import MTextEntityAlignment
from ezdxf.tools.text import MTextEditor, ParagraphProperties

from xsectdxf.page_gen import Page
from xsectdxf.text import TextConfig, FrameText

BOLD_LINEWIDTH = 70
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
    t = FrameText()

    def __init__(
        self,
        page: Page = None,
        margin_top: int = 5,
        margin_bottom: int = 5,
        margin_left: int = 20,
        margin_right: int = 5,
        text: FrameText = FrameText(),
    ):
        self.page = page
        self.margin_top = margin_top
        self.margin_bottom = margin_bottom
        self.margin_left = margin_left
        self.margin_right = margin_right
        self.cells = []

        if text:
            self.t = text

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
        text_template: Union[str, List[str], Dict(int, str)] = "",
        cell_anchor: str = Anchor.RIGHT_BOTTOM,
        page_anchor: str = Anchor.RIGHT_BOTTOM,
        direction: str = "vertical",
        text_config: TextConfig = TextConfig(),
        text_dict_column: int = 0,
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

            t = ""
            if isinstance(text_template, str):
                t = text_template
            elif isinstance(text_template, list):
                t = text_template[i]
            elif isinstance(text_template, dict) and i + 1 in text_template.keys():
                t = text_template[i + 1][text_dict_column]
            else:
                t = ""

            cells.append(
                Cell(
                    x,
                    y,
                    width,
                    height,
                    text=t,
                    cell_anchor=cell_anchor,
                    page_anchor=page_anchor,
                    linewidth=THIN_LINEWIDTH,
                    text_config=text_config,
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
