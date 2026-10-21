"""
Библиотека для создания рамок по ГОСТ в формате DXF разных форматов.
"""

from xsectdxf.frame_gen import Frame, Cell, Anchor
from xsectdxf.frames import GOSTType3Frame, GOSTType5Frame, GOSTType6Frame
from xsectdxf.page_gen import Page
from xsectdxf.page_formats import PageFormat, A0, A1, A2, A3, A4, A5, A6, A7, A8, A9, A10
from xsectdxf.text import (
    TextConfig,
    FrameText,
    annot,
    annot_vc,
    annot_vl,
    annot_page_format,
    annot_shifr,
    annot_authors_job,
    annot_authors_name,
    annot_authors_date,
)
from xsectdxf.layers import LAYERS, init_layers

__version__ = "0.1.0"

__all__ = [
    # Frame
    "Frame",
    "Cell",
    "Anchor",
    # GOST frames
    "GOSTType3Frame",
    "GOSTType5Frame",
    "GOSTType6Frame",
    # Page
    "Page",
    # Page formats
    "PageFormat",
    "A0",
    "A1",
    "A2",
    "A3",
    "A4",
    "A5",
    "A6",
    "A7",
    "A8",
    "A9",
    "A10",
    # Text
    "TextConfig",
    "FrameText",
    "annot",
    "annot_vc",
    "annot_vl",
    "annot_page_format",
    "annot_shifr",
    "annot_authors_job",
    "annot_authors_name",
    "annot_authors_date",
    # Layers
    "LAYERS",
    "init_layers",
]
