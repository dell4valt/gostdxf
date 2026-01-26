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

    def draw_page_frame(self, layer="О-РАЗГРАФКА-ЛИСТОВ"):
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

            self.msp.add_lwpolyline(page_vertices, close=True, dxfattribs={"layer": layer})

    def get_page_length(self):
        return self.page_format.width * self.multiplier

    def get_page_height(self):
        return self.page_format.height
