import ezdxf

LAYERS = {
    "П-ДНО": {"color": 34, "linetype": "CONTINUOUS", "lineweight": 50},
    "П-УВ": {"color": 150, "linetype": "CONTINUOUS", "lineweight": 40},
    "П-ВЕРТ-ЛИН": {"color": 0, "linetype": "CONTINUOUS", "lineweight": 15},
    "П-ПОДВАЛ-РАМКА": {"color": 0, "linetype": "CONTINUOUS", "lineweight": 50},
    "О-РАЗГРАФКА-ЛИСТОВ": {"color": 253, "linetype": "DOT", "lineweight": 20, "plot": 0},
    "О-ЛИНИЯ-РЕЗА": {"color": 251, "linetype": "DOT", "lineweight": 20},
    "О-РАМКА": {"color": 0, "linetype": "CONTINUOUS", "lineweight": 50},
}


def init_layers(doc: ezdxf.document.Document):
    for layer_name, layer_properties in LAYERS.items():
        doc.layers.add(name=layer_name, **layer_properties)


def print_layers():
    print("\nCurrent layers: ")
    for layer, prop in LAYERS.items():
        ptext = [f"{key}: {prop[key]}" for key in prop]
        print(f" — {layer} //", ", ".join(ptext))
    print()
