from dataclasses import dataclass, field
from typing import Any, Dict

from ezdxf.enums import MTextEntityAlignment, MTextParagraphAlignment


@dataclass
class TextConfig:
    """Конфигурация текста для ячейки"""

    layer: str = "ТЕКСТ"
    height: float = 2.5
    style: str = "Annotation"
    font: str = "ISOCPEUR"  # название шрифта по умолчанию (необходимо установить в систему)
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


@dataclass
class FrameText:
    shifr: str = ""  # Графа 1 Обозначение документа
    project_name: str = ""  # Графа 2 Наименование документа
    document_type: str = ""  # Графа 3 Наименование вида работ
    document_name: str = ""  # Графа 4 Наименование документа

    stage: str = ""  # Графа 6 Обозначение вида документации
    page: int = None  # Графа 7 порядковый номер листа
    pages_total: int = None  # Графа 8 общее количество листов
    organization: str = ""  # Графа 9 Наименование организации

    page_continuous: int = None  # Сквозная нумерация листа

    year: str = ""  # Год
    city: str = ""  # Город

    authors_table: dict = field(default_factory=dict)  # Словарь для записи в таблицу авторов


annot = TextConfig(layer="ТЕКСТ-РАМКА", height=2, style="Annotation", entity_align=MTextEntityAlignment.MIDDLE_CENTER)
annot_vc = TextConfig(
    layer="ТЕКСТ-РАМКА",
    style="Annotation",
    entity_align=MTextEntityAlignment.MIDDLE_CENTER,
    text_align=MTextParagraphAlignment.CENTER,
    rotation=90,
    vertical=True,
    horizontal_margin=0.5,
    vertical_margin=1,
)
annot_vl = TextConfig(
    layer="ТЕКСТ-РАМКА",
    style="Annotation",
    entity_align=MTextEntityAlignment.MIDDLE_CENTER,
    text_align=MTextParagraphAlignment.LEFT,
    rotation=90,
    vertical=True,
    horizontal_margin=0.5,
    vertical_margin=1,
)
annot_page_format = TextConfig(
    layer="ТЕКСТ-ФОРМАТ-ЛИСТА",
    height=2,
    style="Annotation page format",
    text_align=MTextParagraphAlignment.LEFT,
    horizontal_margin=0,
    vertical_margin=0,
)

annot_shifr = TextConfig(
    layer="ТЕКСТ-РАМКА", height=3, style="Annotation big", entity_align=MTextEntityAlignment.MIDDLE_CENTER
)

annot_authors_job = TextConfig(
    layer="ТЕКСТ-РАМКА", height=2, style="Annotation small", entity_align=MTextEntityAlignment.MIDDLE_CENTER
)

annot_authors_name = TextConfig(
    layer="ТЕКСТ-РАМКА",
    height=2,
    style="Annotation small",
    text_align=MTextParagraphAlignment.CENTER,
    entity_align=MTextEntityAlignment.MIDDLE_CENTER,
)

annot_authors_date = TextConfig(
    layer="ТЕКСТ-РАМКА", height=2, style="Annotation date", entity_align=MTextEntityAlignment.MIDDLE_CENTER
)
