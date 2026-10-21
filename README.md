# gost-frame-dxf

Библиотека для создания рамок по ГОСТ в формате DXF.

## Возможности

- Генерация рамок ГОСТ (Форма 3, 5, 6) для чертежей
- Поддержка форматов страниц А0–А10 (портрет/ландшафт)
- Настройка текстовых стилей, слоёв, линий
- Работа с ezdxf для создания DXF файлов
- Заполнение текстовых полей

## Установка

```bash
pip install gost-frame-dxf
# или
uv add gost-frame-dxf
```

## Быстрый старт

```python
import ezdxf
from gostdxf.frames import GOSTType3Frame
from gostdxf.layers import init_layers
from gostdxf.page_formats import A4
from gostdxf.page_gen import Page
from gostdxf.text import FrameText

# Создаём dxf документ
doc = ezdxf.new(setup=True, units=1)
msp = doc.modelspace()

# Инициализируем стандартные слои
init_layers(doc)

# Текст для рамки
ft = FrameText(
    shifr="12345-ИГМИ",
    stage="И",
    page=1,
    pages_total=1,
    project_name="Тестовый проект",
    document_type="Инженерно-гидрометеорологические\\\\P изыскания",
    document_name="Поперчные профили",
    organization='ООО "Тестовая организация"',
    city="Москва",
    year="2025",
)

# Создаём страницу А4
p = Page(page_format=A4, doc=doc, msp=msp, x=0, y=0, multiplier=1)
p.draw_page_frame()

# Создаём рамку ГОСТ Форма 3
frame = GOSTType3Frame(page=p, text=ft)

# Сохраняем
doc.saveas("drawing.dxf")
```

## Структура проекта

```
gostdxf/
├── frame_gen.py      # Базовые классы Frame, Cell, Anchor
├── frames.py         # Шаблоны рамок по ГОСТ (Type3, Type5, Type6)
├── page_gen.py       # Класс Page для работы с листами
├── page_formats.py   # Форматы бумаги A0-A10
├── text.py           # TextConfig, FrameText, предустановки стилей
├── layers.py         # Определение слоёв и init_layers()
└── __init__.py       # Публичный API
```

## Тесты

```bash
uv run pytest tests/ -v
```