from xsectdxf.page_formats import PageFormat
import ezdxf


class Page:
    margin_left = 20
    margin_right = 5
    margin_top = 5
    margin_bottom = 5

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
        self.layer = "page_frame"
        self.gost_layer = "frame_main"
        self.gost_layer_thin = "frame_thin"
        self.multiplier = multiplier

    def draw_page_frame(self):
        x = self.x
        y = self.y
        multiplier = self.multiplier

        for i in range(1, multiplier + 1):
            page_vertices = [
                (x, y),
                (x, y - self.page_format.height),
                (self.page_format.width * i, y - self.page_format.height),
                (self.page_format.width * i, y),
            ]
            x = self.page_format.width * i

            self.msp.add_lwpolyline(page_vertices, close=True, dxfattribs={"layer": self.layer})

    def draw_gost_frame(self):
        frame_vertices = [
            (self.x + self.margin_left, self.y - self.margin_top),
            (self.x + self.margin_left, self.y - self.page_format.height + self.margin_bottom),
            (self.get_page_length() - self.margin_right, self.y - self.page_format.height + self.margin_bottom),
            (self.get_page_length() - self.margin_right, self.y - self.margin_top),
        ]

        self.msp.add_lwpolyline(frame_vertices, close=True, dxfattribs={"layer": self.gost_layer})

    def draw_gost_frame_page(self, page=None):
        width = 10
        height = 7

        center_vertical = (self.y - self.margin_top) - (height / 2)
        center_horizontal = (self.get_page_length() - self.margin_right) - (width / 2)

        frame_vertices = [
            (self.get_page_length() - self.margin_right, self.y - self.margin_top),
            (self.get_page_length() - self.margin_right, self.y - self.margin_top - height),
            (self.get_page_length() - self.margin_right - width, self.y - self.margin_top - height),
            (self.get_page_length() - self.margin_right - width, self.y - self.margin_top),
        ]

        self.msp.add_lwpolyline(frame_vertices, close=True, dxfattribs={"layer": self.gost_layer})

        if page:
            self.msp.add_text(page).set_placement(
                (center_horizontal, center_vertical), align=ezdxf.enums.TextEntityAlignment.MIDDLE_CENTER
            )

    def draw_gost_frame_main_block(self):
        # TODO: Вывести в отдельный класс отрисовку рамок
        x_right = self.get_page_length() - self.margin_right
        x_left = x_right - 185
        y_bottom = -self.page_format.height + self.margin_bottom
        y_top = y_bottom + 55

        frame_vertices = [
            (x_right, y_bottom),
            (x_right, y_top),
            (x_left, y_top),
            (x_left, y_bottom),
        ]

        self.msp.add_lwpolyline(frame_vertices, close=True, dxfattribs={"layer": self.gost_layer})

        # Графа 1
        x1 = x_right - 120
        x2 = x_right
        y1 = y_bottom + 45
        y2 = y_bottom + 55

        frame_vertices = [
            (x1, y1),
            (x1, y2),
            (x2, y2),
            (x2, y1),
        ]
        self.msp.add_lwpolyline(frame_vertices, close=True, dxfattribs={"layer": self.gost_layer})

        # Графа 2
        x1 = x_right - 120
        x2 = x_right
        y1 = y_bottom + 30
        y2 = y_bottom + 45

        frame_vertices = [
            (x1, y1),
            (x1, y2),
            (x2, y2),
            (x2, y1),
        ]
        self.msp.add_lwpolyline(frame_vertices, close=True, dxfattribs={"layer": self.gost_layer})

        # Графа 3
        x1 = x_right - 120
        x2 = x_right - 50
        y1 = y_bottom + 15
        y2 = y_bottom + 30

        frame_vertices = [
            (x1, y1),
            (x1, y2),
            (x2, y2),
            (x2, y1),
        ]
        self.msp.add_lwpolyline(frame_vertices, close=True, dxfattribs={"layer": self.gost_layer})

        # Графа 4
        x1 = x_right - 120
        x2 = x_right - 50
        y1 = y_bottom
        y2 = y_bottom + 15

        frame_vertices = [
            (x1, y1),
            (x1, y2),
            (x2, y2),
            (x2, y1),
        ]
        self.msp.add_lwpolyline(frame_vertices, close=True, dxfattribs={"layer": self.gost_layer})

        # Графа 6
        x1 = x_right - 50
        x2 = x_right - 35
        y1 = y_bottom + 15
        y2 = y_bottom + 30

        frame_vertices = [
            (x1, y1),
            (x1, y2),
            (x2, y2),
            (x2, y1),
        ]
        self.msp.add_lwpolyline(frame_vertices, close=True, dxfattribs={"layer": self.gost_layer})

        # Отрисовка горизонтальной линии  отеления текста
        self.msp.add_line((x1, y2 - 5), (x_right, y2 - 5), dxfattribs={"layer": self.gost_layer})

        # Графа 7
        x1 = x_right - 35
        x2 = x_right - 20
        y1 = y_bottom + 15
        y2 = y_bottom + 30

        frame_vertices = [
            (x1, y1),
            (x1, y2),
            (x2, y2),
            (x2, y1),
        ]
        self.msp.add_lwpolyline(frame_vertices, close=True, dxfattribs={"layer": self.gost_layer})

        # Графа 8
        x1 = x_right - 20
        x2 = x_right
        y1 = y_bottom + 15
        y2 = y_bottom + 30

        frame_vertices = [
            (x1, y1),
            (x1, y2),
            (x2, y2),
            (x2, y1),
        ]
        self.msp.add_lwpolyline(frame_vertices, close=True, dxfattribs={"layer": self.gost_layer})

        # Графа 9
        x1 = x_right - 50
        x2 = x_right
        y1 = y_bottom
        y2 = y_bottom + 15

        frame_vertices = [
            (x1, y1),
            (x1, y2),
            (x2, y2),
            (x2, y1),
        ]
        self.msp.add_lwpolyline(frame_vertices, close=True, dxfattribs={"layer": self.gost_layer})

        # Графа 10
        x1 = x_right - 185
        x2 = x_right - 165
        y1 = y_bottom
        y2 = y_bottom + 30

        frame_vertices = [
            (x1, y1),
            (x1, y2),
            (x2, y2),
            (x2, y1),
        ]
        self.msp.add_lwpolyline(frame_vertices, close=True, dxfattribs={"layer": self.gost_layer})

        # Графа 11
        x1 = x_right - 165
        x2 = x_right - 145
        y1 = y_bottom
        y2 = y_bottom + 30

        frame_vertices = [
            (x1, y1),
            (x1, y2),
            (x2, y2),
            (x2, y1),
        ]
        self.msp.add_lwpolyline(frame_vertices, close=True, dxfattribs={"layer": self.gost_layer})

        # Графа 12
        x1 = x_right - 145
        x2 = x_right - 130
        y1 = y_bottom
        y2 = y_bottom + 30

        frame_vertices = [
            (x1, y1),
            (x1, y2),
            (x2, y2),
            (x2, y1),
        ]
        self.msp.add_lwpolyline(frame_vertices, close=True, dxfattribs={"layer": self.gost_layer})

        # Графа 13
        x1 = x_right - 130
        x2 = x_right - 120
        y1 = y_bottom
        y2 = y_bottom + 30

        frame_vertices = [
            (x1, y1),
            (x1, y2),
            (x2, y2),
            (x2, y1),
        ]
        self.msp.add_lwpolyline(frame_vertices, close=True, dxfattribs={"layer": self.gost_layer})

        # горизонтальные линии граф 10-13
        x1 = x_right - 185
        x2 = x_right - 120
        y1 = y_bottom + 25
        step = 5
        for i in range(0, 5):
            self.msp.add_line((x1, y1 - i * step), (x2, y1 - i * step), dxfattribs={"layer": self.gost_layer_thin})

        # Графа 14
        x1 = x_right - 185
        x2 = x_right - 175
        y1 = y_bottom + 30
        y2 = y_bottom + 55

        frame_vertices = [
            (x1, y1),
            (x1, y2),
            (x2, y2),
            (x2, y1),
        ]
        self.msp.add_lwpolyline(frame_vertices, close=True, dxfattribs={"layer": self.gost_layer})

        # Графа 15
        x1 = x_right - 175
        x2 = x_right - 165
        y1 = y_bottom + 30
        y2 = y_bottom + 55

        frame_vertices = [
            (x1, y1),
            (x1, y2),
            (x2, y2),
            (x2, y1),
        ]
        self.msp.add_lwpolyline(frame_vertices, close=True, dxfattribs={"layer": self.gost_layer})

        # Графа 16
        x1 = x_right - 165
        x2 = x_right - 155
        y1 = y_bottom + 30
        y2 = y_bottom + 55

        frame_vertices = [
            (x1, y1),
            (x1, y2),
            (x2, y2),
            (x2, y1),
        ]
        self.msp.add_lwpolyline(frame_vertices, close=True, dxfattribs={"layer": self.gost_layer})

        # Графа 17
        x1 = x_right - 155
        x2 = x_right - 145
        y1 = y_bottom + 30
        y2 = y_bottom + 55

        frame_vertices = [
            (x1, y1),
            (x1, y2),
            (x2, y2),
            (x2, y1),
        ]
        self.msp.add_lwpolyline(frame_vertices, close=True, dxfattribs={"layer": self.gost_layer})

        # Графа 18
        x1 = x_right - 145
        x2 = x_right - 130
        y1 = y_bottom + 30
        y2 = y_bottom + 55

        frame_vertices = [
            (x1, y1),
            (x1, y2),
            (x2, y2),
            (x2, y1),
        ]
        self.msp.add_lwpolyline(frame_vertices, close=True, dxfattribs={"layer": self.gost_layer})

        # Графа 19
        x1 = x_right - 130
        x2 = x_right - 120
        y1 = y_bottom + 30
        y2 = y_bottom + 55

        frame_vertices = [
            (x1, y1),
            (x1, y2),
            (x2, y2),
            (x2, y1),
        ]
        self.msp.add_lwpolyline(frame_vertices, close=True, dxfattribs={"layer": self.gost_layer})

        # горизонтальные линии граф 10-13
        x1 = x_right - 185
        x2 = x_right - 120
        y1 = y_bottom + 35
        step = 5
        for i in range(0, 5):
            layer = self.gost_layer_thin
            if i == 0:
                layer = self.gost_layer

            self.msp.add_line((x1, y1 + i * step), (x2, y1 + i * step), dxfattribs={"layer": layer})

    def get_page_length(self):
        return self.page_format.width * self.multiplier

    def get_page_height(self):
        return self.page_format.height
