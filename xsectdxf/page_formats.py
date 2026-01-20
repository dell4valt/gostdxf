class PageFormat:
    """Paper sheets formats in mm"""
    def __init__(self, name: str, width: int, height:int , orientation: str ="portrait"):
        self.name = name
        self.width = width
        self.height = height
        self.orientation = orientation

    @classmethod
    def album(cls, base_page_format: PageFormat):
        """Create album page format from base page format"""
        return cls(
            f"{base_page_format.name}",
            base_page_format.height,
            base_page_format.width,
            "album"
        )
    
    def __str__(self):
        return f"{self.name} ({self.orientation}): {self.width}x{self.height} mm"

A4 = PageFormat("A4", 210, 297)
A4_album = PageFormat.album(A4)

A3 = PageFormat("A3", 297, 420)
A3_album = PageFormat.album(A3)

A2 = PageFormat("A2", 420, 594)
A2_album = PageFormat.album(A2)

A1 = PageFormat("A1", 594, 841)
A1_album = PageFormat.album(A1)

A0 = PageFormat("A0", 841, 1189)
A0_album = PageFormat.album(A0)