from dataclasses import dataclass, field
from typing import Any, Dict

from ezdxf.enums import MTextEntityAlignment, MTextParagraphAlignment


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
