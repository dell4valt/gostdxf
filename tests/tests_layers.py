import sys
from pathlib import Path
from unittest.mock import MagicMock

# Добавляем родительскую директорию в путь поиска модулей
p = Path(__file__).parents[1].absolute()
sys.path.append(str(p.absolute()))

from xsectdxf.layers import LAYERS, init_layers


def test_init_layers_calls_doc_layers_add_for_each_layer():
    doc = MagicMock()
    # Убедимся, что doc.layers.add существует и является мок-объектом
    doc.layers.add = MagicMock()

    init_layers(doc)

    assert doc.layers.add.call_count == len(LAYERS)

    # Проверяем, что для каждого слоя в LAYERS был вызов с соответствующими kwargs
    called_kwargs = [c.kwargs for c in doc.layers.add.mock_calls]
    for layer_name, props in LAYERS.items():
        expected = {"name": layer_name, **props}
        assert expected in called_kwargs
