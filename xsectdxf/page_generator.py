from xsectdxf.page_formats import PageFormat
import ezdxf


class Page:
    def __init__(
        self,
        page_format: PageFormat,
        doc: ezdxf.document.Document,
        msp: ezdxf.objects.modelspace.ModelSpace,
        x=0,
        y=0,
        multiplier=1,
        num: int = None,
    ):
        self.page_format = page_format
        self.doc = doc
        self.msp = msp
        self.x = x
        self.y = y
        self.multiplier = multiplier
        self.num = num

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

    def get_page_length(self):
        return self.page_format.width * self.multiplier

    def get_page_height(self):
        return self.page_format.height
