class PageFormat:
    """Paper sheets formats in mm"""

    def __init__(self, name: str, width: int, height: int, orientation: str = "portrait"):
        self.name = name
        self.width = width
        self.height = height
        self.orientation = orientation

    @classmethod
    def landscape(cls, base_page_format: PageFormat):
        """Create landscape page format from base page format"""
        return cls(f"{base_page_format.name}", base_page_format.height, base_page_format.width, "album")

    def __str__(self):
        return f"{self.name} ({self.orientation}): {self.width}x{self.height} mm"


A10 = PageFormat("A10", 26, 37)
A10_LANDSCAPE = PageFormat.landscape(A10)

A9 = PageFormat("A9", 37, 52)
A9_LANDSCAPE = PageFormat.landscape(A9)

A8 = PageFormat("A8", 52, 74)
A8_LANDSCAPE = PageFormat.landscape(A8)

A7 = PageFormat("A7", 74, 105)
A7_LANDSCAPE = PageFormat.landscape(A7)

A6 = PageFormat("A6", 105, 148)
A6_LANDSCAPE = PageFormat.landscape(A6)

A5 = PageFormat("A5", 148, 210)
A5_LANDSCAPE = PageFormat.landscape(A5)

A4 = PageFormat("A4", 210, 297)
A4_LANDSCAPE = PageFormat.landscape(A4)

A3 = PageFormat("A3", 297, 420)
A3_LANDSCAPE = PageFormat.landscape(A3)

A2 = PageFormat("A2", 420, 594)
A2_LANDSCAPE = PageFormat.landscape(A2)

A1 = PageFormat("A1", 594, 841)
A1_LANDSCAPE = PageFormat.landscape(A1)

A0 = PageFormat("A0", 841, 1189)
A0_LANDSCAPE = PageFormat.landscape(A0)
