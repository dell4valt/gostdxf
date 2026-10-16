import inspect

import ezdxf

import xsectdxf.text as text_module
from xsectdxf.page_formats import PageFormat
from xsectdxf.text import TextConfig

# Создаем список из всех конфигураций текстовых стилей
text_configs = [obj for _, obj in inspect.getmembers(text_module) if isinstance(obj, text_module.TextConfig)]


class Page:
    def __init__(
        self,
        page_format: PageFormat,
        doc: ezdxf.document.Document,
        msp: ezdxf.objects.modelspace.ModelSpace,
        x=0,
        y=0,
        multiplier=1,
    ):
        self.page_format = page_format
        self.doc = doc
        self.msp = msp
        self.x = x
        self.y = y
        self.multiplier = multiplier

        for config in text_configs:
            self._check_text_style(config)

    def draw_page_frame(self, layer="О-РАЗГРАФКА-ЛИСТОВ"):
        multiplier = self.multiplier

        x = self.x
        y = self.y

        for i in range(1, multiplier + 1):
            page_vertices = [
                (x, y),
                (x, y - self.page_format.height),
                (self.x + self.page_format.width * i, y - self.page_format.height),
                (self.x + self.page_format.width * i, y),
            ]

            x = self.x + self.page_format.width * i

            self.msp.add_lwpolyline(page_vertices, close=True, dxfattribs={"layer": layer})

    def draw_page_cut_line(self, layer="О-ЛИНИЯ-РЕЗА"):
        x1 = self.x
        y1 = self.y
        multiplier = self.multiplier

        x2 = self.x + self.page_format.width * multiplier
        y2 = self.y - self.page_format.height

        self.msp.add_lwpolyline([(x1, y1), (x1, y2), (x2, y2), (x2, y1)], close=True, dxfattribs={"layer": layer})

    def get_top_left_point(self):
        return (self.x, self.y)

    def get_bottom_left_point(self):
        return (self.x, self.y - self.get_page_height())

    def get_bottom_right_point(self):
        return (self.x + self.get_page_length(), self.y - self.get_page_height())

    def get_top_right_point(self):
        return (self.x + self.get_page_length(), self.y)

    def get_center_point(self):
        return (
            self.x + self.get_page_length() / 2,
            self.y - self.get_page_height() / 2,
        )

    def get_all_corners(self):
        """Возвращает координаты всех углов области страницы."""
        return [
            self.get_top_left_point(),
            self.get_bottom_left_point(),
            self.get_bottom_right_point(),
            self.get_top_right_point(),
        ]

    def get_page_length(self):
        return self.page_format.width * self.multiplier

    def get_page_height(self):
        return self.page_format.height

    def _check_text_style(self, config: TextConfig) -> str:
        # Проверка наличия стиля в файле
        # и добавление нового при отсутствии
        doc = self.doc

        if config.style in doc.styles:
            style = doc.styles.get(config.style)

            style.dxf.font = config.font

        else:
            doc.styles.new(
                config.style,
                dxfattribs={"height": config.height, "font": config.font},
            )

        return config.style
