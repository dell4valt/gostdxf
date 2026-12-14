from gostdxf.frame_gen import Anchor, Cell, Frame
from gostdxf.page_gen import Page
from gostdxf.text import (
    FrameText,
    annot,
    annot_page_format,
    annot_vc,
    annot_vl,
    annot_shifr,
    annot_authors_name,
    annot_authors_job,
    annot_authors_date,
)


class GOSTType3Frame(Frame):
    """Класс для рамки ГОСТ Форма 3 - Для листов основных комплектов рабочих чертежей,
    графических документов проектной документации и графических документов по инженерным
    изысканиям"""

    # Стандартные отступы для рамок ГОСТ
    MARGIN_TOP = 5
    MARGIN_BOTTOM = 5
    MARGIN_LEFT = 20
    MARGIN_RIGHT = 5

    def __init__(self, page: Page = None, text: FrameText = None):
        super().__init__(
            page=page,
            margin_top=self.MARGIN_TOP,
            margin_bottom=self.MARGIN_BOTTOM,
            margin_left=self.MARGIN_LEFT,
            margin_right=self.MARGIN_RIGHT,
            text=text,
        )

    def _build_frame(self):
        """Построение структуры рамки ГОСТ типа 3"""

        # Вставляем блоки рамки
        page_margin_block(self)
        page_num_block(self)
        type3_main_block(self)
        side_cells_block(self)
        page_format_block(self)


class GOSTType5Frame(Frame):
    """Класс для рамки ГОСТ Форма 5 - Для эскизных чертежей общих видов нетиповых изделий,
    всех видов текстовых документов (первый или заглавный лист)"""

    # Стандартные отступы для рамок ГОСТ
    MARGIN_TOP = 5
    MARGIN_BOTTOM = 5
    MARGIN_LEFT = 20
    MARGIN_RIGHT = 5

    def __init__(self, page: Page = None, text: FrameText = None):
        super().__init__(
            page=page,
            margin_top=self.MARGIN_TOP,
            margin_bottom=self.MARGIN_BOTTOM,
            margin_left=self.MARGIN_LEFT,
            margin_right=self.MARGIN_RIGHT,
            text=text,
        )

    def _build_frame(self):
        # Вставляем блоки рамки
        page_margin_block(self)
        page_num_block(self)
        type5_main_block(self)
        side_cells_block(self)
        page_format_block(self)


class GOSTType6Frame(Frame):
    """Класс для рамки ГОСТ Форма 6 - Для чертежей строительных изделий,
    эскизных чертежей общих видов нетиповых изделий и всех видов текстовых
    документов (последующи листы)"""

    # Стандартные отступы для рамок ГОСТ
    MARGIN_TOP = 5
    MARGIN_BOTTOM = 5
    MARGIN_LEFT = 20
    MARGIN_RIGHT = 5

    def __init__(self, page: Page = None, text: FrameText = None):
        super().__init__(
            page=page,
            margin_top=self.MARGIN_TOP,
            margin_bottom=self.MARGIN_BOTTOM,
            margin_left=self.MARGIN_LEFT,
            margin_right=self.MARGIN_RIGHT,
            text=text,
        )

    def _build_frame(self):
        # Вставляем блоки рамки
        page_margin_block(self)
        page_num_block(self)
        type6_main_block(self)
        side_cells_block(self)
        page_format_block(self)


def page_num_block(frame: Frame):
    if frame.page and frame.t.page_continuous:
        frame.add_cell(
            Cell(
                0,
                0,
                width=10,
                height=7,
                text=str(frame.t.page_continuous),
                cell_anchor=Anchor.RIGHT_TOP,
                page_anchor=Anchor.RIGHT_TOP,
            )
        )


def page_margin_block(frame: Frame):
    # Основная рамка
    if frame.MARGIN_FRAME and frame.page:
        frame_length = frame.page.get_page_length() - frame.margin_left - frame.margin_right
        frame_height = frame.page.get_page_height() - frame.margin_top - frame.margin_bottom

        frame.add_cell(
            Cell(0, 0, frame_length, frame_height, "", cell_anchor=Anchor.LEFT_TOP, page_anchor=Anchor.LEFT_TOP)
        )


def type3_main_block(frame: Frame):
    # Основные графы (1-9)
    city_year_text = ""
    if frame.t.city and frame.t.year:
        city_year_text = f"\\P{frame.t.city}, {frame.t.year}"
    elif frame.t.year:
        city_year_text = f"\\P{frame.t.year}"
    elif frame.t.city:
        city_year_text = f"\\P{frame.t.city}"

    main_cells = [
        # Графа 1
        Cell(
            0,
            45,
            120,
            10,
            text=frame.t.shifr,
            cell_anchor=Anchor.RIGHT_BOTTOM,
            page_anchor=Anchor.RIGHT_BOTTOM,
            text_config=annot_shifr,
        ),
        # Графа 2
        Cell(
            0,
            30,
            120,
            15,
            text=frame.t.project_name,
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
            text=frame.t.document_type,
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
            text=frame.t.document_name,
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
            text=frame.t.stage,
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
            text=frame.t.page,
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
            text=frame.t.pages_total,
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
            text=frame.t.organization + city_year_text,
            cell_anchor=Anchor.RIGHT_BOTTOM,
            page_anchor=Anchor.RIGHT_BOTTOM,
            text_config=annot,
        ),
    ]

    frame.add_cells(main_cells)

    # Табличные графы разработчкиков (10-13)
    frame._add_table_cells(
        -165,
        0,
        5,
        6,
        20,
        5,
        frame.t.authors_table,
        Anchor.RIGHT_BOTTOM,
        Anchor.RIGHT_BOTTOM,
        text_dict_column=0,
        text_config=annot_authors_job,
    )
    frame._add_table_cells(
        -145,
        0,
        5,
        6,
        20,
        5,
        frame.t.authors_table,
        Anchor.RIGHT_BOTTOM,
        Anchor.RIGHT_BOTTOM,
        text_dict_column=1,
        text_config=annot_authors_name,
    )
    frame._add_table_cells(
        -130, 0, 5, 6, 15, 5, frame.t.authors_table, Anchor.RIGHT_BOTTOM, Anchor.RIGHT_BOTTOM, text_dict_column=2
    )
    frame._add_table_cells(
        -120,
        0,
        5,
        6,
        10,
        5,
        frame.t.authors_table,
        Anchor.RIGHT_BOTTOM,
        Anchor.RIGHT_BOTTOM,
        text_dict_column=3,
        text_config=annot_authors_date,
    )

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
            text="Дата",
            cell_anchor=Anchor.RIGHT_BOTTOM,
            page_anchor=Anchor.RIGHT_BOTTOM,
            text_config=annot,
        ),
    ]

    frame.add_cells(change_cells)

    # Табличные графы (14-19)
    frame._add_table_cells(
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
    frame._add_table_cells(-165, 35, 5, 4, 10, 5, "", Anchor.RIGHT_BOTTOM, Anchor.RIGHT_BOTTOM)
    frame._add_table_cells(-155, 35, 5, 4, 10, 5, "", Anchor.RIGHT_BOTTOM, Anchor.RIGHT_BOTTOM)
    frame._add_table_cells(-145, 35, 5, 4, 10, 5, "", Anchor.RIGHT_BOTTOM, Anchor.RIGHT_BOTTOM)
    frame._add_table_cells(-130, 35, 5, 4, 15, 5, "", Anchor.RIGHT_BOTTOM, Anchor.RIGHT_BOTTOM)
    frame._add_table_cells(-120, 35, 5, 4, 10, 5, "", Anchor.RIGHT_BOTTOM, Anchor.RIGHT_BOTTOM)


def type5_main_block(frame: Frame):
    # Основные графы (1-9)
    main_cells = [
        # Графа 1
        Cell(
            0,
            25,
            120,
            15,
            text="",
            cell_anchor=Anchor.RIGHT_BOTTOM,
            page_anchor=Anchor.RIGHT_BOTTOM,
            text_config=annot,
        ),
        # Графа 5
        Cell(
            -50,
            0,
            70,
            25,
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
            5,
            text="",
            cell_anchor=Anchor.RIGHT_BOTTOM,
            page_anchor=Anchor.RIGHT_BOTTOM,
            text_config=annot,
        ),
        Cell(
            -35,
            20,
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
            5,
            text="",
            cell_anchor=Anchor.RIGHT_BOTTOM,
            page_anchor=Anchor.RIGHT_BOTTOM,
            text_config=annot,
        ),
        Cell(
            -20,
            20,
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
            20,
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

    frame.add_cells(main_cells)

    # Табличные графы (10-13)
    frame._add_table_cells(-165, 0, 5, 5, 20, 5, "", Anchor.RIGHT_BOTTOM, Anchor.RIGHT_BOTTOM)
    frame._add_table_cells(-145, 0, 5, 5, 20, 5, "", Anchor.RIGHT_BOTTOM, Anchor.RIGHT_BOTTOM)
    frame._add_table_cells(-130, 0, 5, 5, 15, 5, "", Anchor.RIGHT_BOTTOM, Anchor.RIGHT_BOTTOM)
    frame._add_table_cells(-120, 0, 5, 5, 10, 5, "", Anchor.RIGHT_BOTTOM, Anchor.RIGHT_BOTTOM)

    # Графы изменений (14-19)
    change_cells = [
        # Графа 14
        Cell(
            -175,
            25,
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
            25,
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
            25,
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
            25,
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
            25,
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
            25,
            10,
            5,
            text="Дата",
            cell_anchor=Anchor.RIGHT_BOTTOM,
            page_anchor=Anchor.RIGHT_BOTTOM,
            text_config=annot,
        ),
    ]

    frame.add_cells(change_cells)

    # Табличные графы (14-19)
    frame._add_table_cells(
        -175,
        30,
        5,
        2,
        10,
        5,
        "",
        Anchor.RIGHT_BOTTOM,
        Anchor.RIGHT_BOTTOM,
    )
    frame._add_table_cells(-165, 30, 5, 2, 10, 5, "", Anchor.RIGHT_BOTTOM, Anchor.RIGHT_BOTTOM)
    frame._add_table_cells(-155, 30, 5, 2, 10, 5, "", Anchor.RIGHT_BOTTOM, Anchor.RIGHT_BOTTOM)
    frame._add_table_cells(-145, 30, 5, 2, 10, 5, "", Anchor.RIGHT_BOTTOM, Anchor.RIGHT_BOTTOM)
    frame._add_table_cells(-130, 30, 5, 2, 15, 5, "", Anchor.RIGHT_BOTTOM, Anchor.RIGHT_BOTTOM)
    frame._add_table_cells(-120, 30, 5, 2, 10, 5, "", Anchor.RIGHT_BOTTOM, Anchor.RIGHT_BOTTOM)


def type6_main_block(frame: Frame):
    # Основные графы (1-9)
    main_cells = [
        # Графа 1
        Cell(
            -10,
            0,
            110,
            15,
            text=frame.t.shifr,
            cell_anchor=Anchor.RIGHT_BOTTOM,
            page_anchor=Anchor.RIGHT_BOTTOM,
            text_config=annot_shifr,
        ),
        # Графа 7
        Cell(
            0,
            0,
            10,
            8,
            text=frame.t.page,,
            cell_anchor=Anchor.RIGHT_BOTTOM,
            page_anchor=Anchor.RIGHT_BOTTOM,
            text_config=annot,
        ),
        Cell(
            0,
            8,
            10,
            7,
            text="Лист",
            cell_anchor=Anchor.RIGHT_BOTTOM,
            page_anchor=Anchor.RIGHT_BOTTOM,
            text_config=annot,
        ),
    ]

    frame.add_cells(main_cells)

    # Графы изменений (14-19)
    change_cells = [
        # Графа 14
        Cell(
            -175,
            0,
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
            0,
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
            0,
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
            0,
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
            0,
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
            0,
            10,
            5,
            text="Дата",
            cell_anchor=Anchor.RIGHT_BOTTOM,
            page_anchor=Anchor.RIGHT_BOTTOM,
            text_config=annot,
        ),
    ]

    frame.add_cells(change_cells)

    # Табличные графы (14-19)
    frame._add_table_cells(
        -175,
        5,
        5,
        2,
        10,
        5,
        "",
        Anchor.RIGHT_BOTTOM,
        Anchor.RIGHT_BOTTOM,
    )
    frame._add_table_cells(-165, 5, 5, 2, 10, 5, "", Anchor.RIGHT_BOTTOM, Anchor.RIGHT_BOTTOM)
    frame._add_table_cells(-155, 5, 5, 2, 10, 5, "", Anchor.RIGHT_BOTTOM, Anchor.RIGHT_BOTTOM)
    frame._add_table_cells(-145, 5, 5, 2, 10, 5, "", Anchor.RIGHT_BOTTOM, Anchor.RIGHT_BOTTOM)
    frame._add_table_cells(-130, 5, 5, 2, 15, 5, "", Anchor.RIGHT_BOTTOM, Anchor.RIGHT_BOTTOM)
    frame._add_table_cells(-120, 5, 5, 2, 10, 5, "", Anchor.RIGHT_BOTTOM, Anchor.RIGHT_BOTTOM)


def side_cells_block(frame: Frame):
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

    frame.add_cells(side_cells)

    frame._add_table_cells(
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
    frame._add_table_cells(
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
    frame._add_table_cells(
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
    frame._add_table_cells(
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


def page_format_block(frame: Frame):
    if frame.page:
        # Графа формат листа
        multiplier_str = ""
        page_height = frame.page.page_format.height
        page_width = frame.page.page_format.width * frame.page.multiplier
        if frame.page.multiplier > 1:
            multiplier_str = f"×{frame.page.multiplier}"

        frame.add_cell(
            Cell(
                0,
                0,
                45,
                -5,
                f"Формат {frame.page.page_format.name}{multiplier_str} ({page_height}×{page_width} мм)",
                cell_anchor=Anchor.RIGHT_BOTTOM,
                page_anchor=Anchor.RIGHT_BOTTOM,
                linewidth=0,
                layer="Defpoints",
                text_config=annot_page_format,
                border=False,
            )
        )
