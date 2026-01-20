import ezdxf

LAYERS = {
    "section_bottom_line": {"color": 34, "linetype": "CONTINUOUS", "lineweight": 50},
    "section_water_line": {"color": 150, "linetype": "CONTINUOUS", "lineweight": 40},
    "section_vertical_line": {"color": 0, "linetype": "CONTINUOUS", "lineweight": 15},
    "bottom_frame_main": {"color": 0, "linetype": "CONTINUOUS", "lineweight": 50},
    "bottom_frame_inner": {"color": 0, "linetype": "CONTINUOUS", "lineweight": 20},
    "page_frame": {"color": 253, "linetype": "DOT", "lineweight": 20},
    "frame_main": {"color": 0, "linetype": "CONTINUOUS", "lineweight": 70},
    "frame_thin": {"color": 0, "linetype": "CONTINUOUS", "lineweight": 30},
}


def init_layers(doc: ezdxf.document.Document):
    for layer in LAYERS:
        doc.layers.add(
            name=layer,
            color=LAYERS[layer]["color"],
            linetype=LAYERS[layer]["linetype"],
            lineweight=LAYERS[layer]["lineweight"],
        )
