"""Generate the editable Fritzing sketches and the connector-level review image."""

from dataclasses import dataclass, field
from pathlib import Path
from xml.etree import ElementTree as XML
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo


OUTPUT = Path(__file__).resolve().parents[1] / "docs" / "assets" / "wiring"
SIGNALS = ("GND", "SCL", "SDA", "+5V")
COLORS = {
    "GND": "#475569", "SCL": "#a65b13", "SDA": "#007d72", "+5V": "#6950bd",
    "+": "#b72e35", "-": "#475569",
}
ROW_HEIGHT = 178
MONITOR_Y = 163
FIRST_ROW = MONITOR_Y + 176
SENSOR_JACKS = tuple(f"J{number}" for number in range(11, 17))
EZO_TERMINALS = {"GND": "GND", "SCL": "RX / SCL", "SDA": "TX / SDA", "+5V": "VCC"}
WATER_SENSORS = (
    ("ph", "pH", "0x63"),
    ("orp", "ORP", "0x62"),
    ("do", "Dissolved oxygen", "0x61"),
    ("ec", "Conductivity", "0x64"),
    ("rtd", "RTD temperature", "0x66"),
)


def element(parent, tag, content=None, **attributes):
    child = XML.SubElement(parent, tag, {key: str(value) for key, value in attributes.items()})
    child.text = content
    return child


def svg(width, height, *, inches=False):
    units = (f"{width / 90:.8f}in", f"{height / 90:.8f}in") if inches else (str(width), str(height))
    return XML.Element("svg", xmlns="http://www.w3.org/2000/svg", width=units[0], height=units[1],
                       viewBox=f"0 0 {width} {height}")


def text(figure, x, y, label, size=13, *, weight=400, color="#26364a", align="start"):
    return element(figure, "text", label, x=x, y=y, fill=color, **{
        "font-family": "DejaVu Sans, sans-serif", "font-size": size,
        "font-weight": weight, "text-anchor": align,
    })


def serialize(root):
    XML.indent(root, space="  ")
    return XML.tostring(root, encoding="utf-8", xml_declaration=True) + b"\n"


@dataclass(frozen=True)
class Pin:
    jack: str
    number: int
    signal: str
    x: int
    y: int

    @property
    def key(self):
        return f"{self.jack}.{self.number}"


def header(jack, x, y, signals=SIGNALS, *, vertical=False):
    """Lay out a numbered connector. These positions are diagram coordinates."""
    return tuple(
        Pin(jack, index + 1, signal, x + (0 if vertical else index * 12),
            y + (index * 12 if vertical else 0))
        for index, signal in enumerate(signals)
    )


def keys(jack, count=4):
    return tuple(f"{jack}.{pin}" for pin in range(1, count + 1))


@dataclass(frozen=True)
class Board:
    kind: str
    title: str
    subtitle: str
    width: int
    height: int
    fill: str
    pins: tuple
    labels: tuple
    buses: tuple = ()
    title_y: int = 26

    @property
    def module(self):
        return f"mihy-mfc-wiring-{self.kind}-1"

    def contacts(self):
        return {pin.key: (f"connector{index}", pin) for index, pin in enumerate(self.pins)}

    def graphics(self, group, *, footprints=True):
        element(group, "rect", x=1, y=1, width=self.width - 2, height=self.height - 2,
                rx=10, fill=self.fill, stroke="#64748b")
        if self.title:
            text(group, 16, self.title_y, self.title, 16, weight=700)
            text(group, 16, self.title_y + 17, self.subtitle, 11)
        for x, y, label in self.labels:
            text(group, x, y, label, 11, weight=600)
        for connector, pin in self.contacts().values():
            attributes = {"id": f"{connector}pin"} if footprints else {}
            element(group, "circle", cx=pin.x, cy=pin.y, r=4, fill="#ffffff",
                    stroke=COLORS[pin.signal], **{"stroke-width": 2}, **attributes)

    def files(self):
        part = XML.Element("module", fritzingVersion="1.0.1", moduleId=self.module)
        element(part, "version", "1")
        element(part, "author", "Mi-Hy")
        element(part, "title", self.title or "Mi-Hy channel label")
        element(part, "label", "Mi-Hy")
        element(part, "description", self.subtitle or "Wiring review diagram")
        props = element(part, "properties")
        element(props, "property", "Mi-Hy wiring review", name="family")
        element(props, "property", self.kind, name="variant")
        views = element(part, "views")
        images = {}
        for layer in ("icon", "breadboard", "schematic", "pcb"):
            # Bundle readers also match graphics by basename.
            image_name = f"{self.module}-{layer}.svg"
            layers = element(element(views, f"{layer}View"), "layers",
                             image=f"{layer}/{image_name}")
            drawing = svg(self.width, self.height, inches=True)
            layer_id = "copper1" if layer == "pcb" else layer
            element(layers, "layer", layerId=layer_id)
            drawing_layer = element(drawing, "g", id=layer_id)
            if layer != "pcb":
                self.graphics(drawing_layer)
            images[f"svg.{layer}.{image_name}"] = serialize(drawing)
        connectors = element(part, "connectors")
        contacts = self.contacts()
        for connector_id, pin in contacts.values():
            name = EZO_TERMINALS[pin.signal] if pin.jack == "EZO" else f"{pin.jack} pin {pin.number} ({pin.signal})"
            connector = element(connectors, "connector", id=connector_id, type="female",
                                name=name)
            element(connector, "description", name)
            connector_views = element(connector, "views")
            for layer in ("breadboard", "schematic"):
                element(element(connector_views, f"{layer}View"), "p",
                        svgId=f"{connector_id}pin", layer=layer)
        buses = element(part, "buses")
        for index, members in enumerate(self.buses):
            bus = element(buses, "bus", id=f"bus{index}")
            for name in members:
                element(bus, "nodeMember", connectorId=contacts[name][0])
        return {f"part.{self.module}.fzp": serialize(part), **images}


HAT = Board(
    "mfc01-hat-v2", "MFC01 · Raspberry Pi + HAT", "J11–J16 · switched EZO bus", 310, 102, "#dce8f8",
    header("J9", 208, 96) + header("J10", 84, 96) + tuple(
        pin for index, jack in enumerate(SENSOR_JACKS)
        for pin in header(jack, 16 + 47 * index, 6)
    ),
    ((208, 80, "J9 · IV bus"), (61, 80, "J10 · CV bus")) + tuple(
        (16 + 47 * index, 25, jack) for index, jack in enumerate(SENSOR_JACKS)
    ),
    tuple(tuple(f"{jack}.{pin}" for jack in ("J9", "J10") + SENSOR_JACKS) for pin in (1, 4))
    + tuple((f"J9.{pin}", f"J10.{pin}") for pin in (2, 3))
    + tuple(tuple(f"{jack}.{pin}" for jack in SENSOR_JACKS) for pin in (2, 3)),
    title_y=47,
)


def make_mux():
    jacks = tuple(f"J{channel + 2}" for channel in range(8))
    height = 7 * ROW_HEIGHT + 171
    return Board(
        "mux-v1", "I²C multiplexer", "CV control · ports 0–7", 235, height, "#e9e3fa",
        header("J1", 49, 8) + tuple(
            pin for index, jack in enumerate(jacks)
            for pin in header(jack, 229, 128 + index * ROW_HEIGHT, vertical=True)
        ),
        ((99, 14, "J1 · from HAT"),) + tuple(
            (120, 144 + index * ROW_HEIGHT, f"Port {index} · {jack}")
            for index, jack in enumerate(jacks)
        ),
        tuple(tuple(f"{jack}.{pin}" for jack in ("J1",) + jacks) for pin in (1, 4)),
    )


MUX = make_mux()
CELL = Board(
    "cell", "MFC", "Fuel cell", 128, 104, "#f7edd5",
    (Pin("Cell", 1, "+", 122, 57), Pin("Cell", 2, "-", 122, 81)),
    ((101, 61, "+"), (101, 85, "−")),
)
IV = Board(
    "iv", "IV board", "Measures voltage and current", 213, 110, "#d8efe8",
    (Pin("J1", 1, "+", 6, 57), Pin("J1", 2, "-", 6, 81),
     Pin("J2", 1, "-", 207, 81), Pin("J2", 2, "+", 207, 57))
    + header("J3", 130, 6) + header("J4", 130, 104),
    ((19, 61, "J1.1 +"), (19, 85, "J1.2 −"), (145, 61, "J2.2 +"), (145, 85, "J2.1 −"),
     (106, 19, "J3"), (105, 106, "J4")),
    tuple((f"J3.{pin}", f"J4.{pin}") for pin in range(1, 5)) + (("J1.2", "J2.1"),),
)
CV = Board(
    "cv", "CV board", "Regulates cell voltage", 200, 168, "#dfead8",
    (Pin("J5", 1, "+", 6, 57), Pin("J5", 2, "-", 6, 81))
    + header("J3", 6, 119, vertical=True)
    + header("J6", 194, 56, ("-", "-", "+", "+"), vertical=True),
    ((19, 61, "J5.1 +"), (19, 85, "J5.2 −"), (19, 127, "J3 · from mux"), (118, 70, "J6 · patch")),
    (("J5.1", "J6.3", "J6.4"), ("J5.2", "J6.1", "J6.2")),
)


def make_patch(topology):
    def negative(jack):
        return (f"{jack}.1", f"{jack}.2")

    def positive(jack):
        return (f"{jack}.3", f"{jack}.4")

    jacks = tuple(f"J{index + 1}" for index in range(8))
    if topology == "series":
        buses = (negative("J1") + negative("J9"), positive("J8") + positive("J9"))
        buses += tuple(positive(left) + negative(right) for left, right in zip(jacks, jacks[1:]))
        detail = "Eight-cell chain · JP15 selected"
    else:
        buses = tuple(tuple(pin for jack in jacks + ("J9",) for pin in polarity(jack))
                      for polarity in (negative, positive))
        detail = "Eight cells · JP8–JP15 selected"
    return Board(
        topology, f"{topology.title()} patch board", detail, 228, ROW_HEIGHT * 8 + 5, "#f7e3d6",
        tuple(pin for index, jack in enumerate(jacks)
              for pin in header(jack, 6, 56 + index * ROW_HEIGHT, ("-", "-", "+", "+"), vertical=True))
        + header("J9", 153, 114, ("-", "-", "+", "+")),
        tuple((20, 72 + index * ROW_HEIGHT, f"{jack} · Channel C{index + 1}")
              for index, jack in enumerate(jacks)) + ((147, 139, "J9 · Output"),),
        buses,
    )


@dataclass
class Item:
    board: Board
    name: str
    at: tuple


@dataclass
class Layout:
    items: list = field(default_factory=list)
    wires: list = field(default_factory=list)

    def place(self, board, name, x, y):
        self.items.append(Item(board, name, (x, y)))
        return len(self.items) - 1

    def connect(self, source, source_pin, target, target_pin, *, bends=()):
        _, start = self.items[source].board.contacts()[source_pin]
        _, end = self.items[target].board.contacts()[target_pin]
        assert start.signal == end.signal, (source_pin, target_pin)
        self.wires.append(((source, source_pin), (target, target_pin), bends, COLORS[start.signal]))

    def harness(self, source, jack, target, destination):
        for start, end in zip(keys(jack), keys(destination)):
            self.connect(source, start, target, end)

    def position(self, endpoint):
        index, key = endpoint
        x, y = self.items[index].at
        _, pin = self.items[index].board.contacts()[key]
        return x + pin.x, y + pin.y


def wire_layout(topology):
    layout = Layout()
    hat = layout.place(HAT, "MFC01 monitoring board", 24, MONITOR_Y)
    for index, (kind, name, address) in enumerate(WATER_SENSORS):
        sensor = Board(
            f"ezo-{kind}", name, f"Atlas EZO · {address}", 178, 80, "#f7e0ec",
            header("EZO", 26, 74), ((80, 68, "Probe carrier"),),
        )
        sensor_id = layout.place(sensor, f"EZO {name}", 24 + index * 190, 18)
        layout.harness(hat, SENSOR_JACKS[index], sensor_id, "EZO")
    mux = layout.place(MUX, "CV multiplexer", 52, FIRST_ROW - 9)
    layout.harness(hat, "J10", mux, "J1")
    patch = layout.place(make_patch(topology), "Patch board", 1146, FIRST_ROW) if topology else None
    previous_iv = None
    for channel in range(1, 9):
        y = FIRST_ROW + (channel - 1) * ROW_HEIGHT
        cell = layout.place(CELL, f"Cell C{channel}", 354, y)
        iv = layout.place(IV, f"IV C{channel}", 553, y)
        cv = layout.place(CV, f"CV C{channel}", 838, y)
        layout.connect(cell, "Cell.1", iv, "J1.1")
        layout.connect(cell, "Cell.2", iv, "J1.2")
        layout.connect(iv, "J2.2", cv, "J5.1")
        layout.connect(iv, "J2.1", cv, "J5.2")
        layout.harness(mux, f"J{channel + 1}", cv, "J3")
        if previous_iv is None:
            for index, (start, end) in enumerate(zip(keys("J9"), keys("J3"))):
                x, _ = layout.position((hat, start))
                end_x, _ = layout.position((iv, end))
                lane = FIRST_ROW - 27 - 10 * index
                layout.connect(hat, start, iv, end, bends=((x, lane), (end_x, lane)))
        else:
            layout.harness(previous_iv, "J4", iv, "J3")
        if patch is not None:
            layout.harness(cv, "J6", patch, f"J{channel}")
        previous_iv = iv
    return layout


def fritzing_sketch(layout):
    sketch = XML.Element("module", fritzingVersion="1.0.1")
    views = element(sketch, "views")
    layers = {"breadboard": ("breadboardWire", 64), "schematic": ("schematicTrace", 128)}
    for layer in layers:
        element(views, "view", name=f"{layer}View", backgroundColor="#ffffff",
                showGrid="0", alignToGrid="0", gridSize="0.1in")
    instances = element(sketch, "instances")
    parts = {}
    for index, item in enumerate(layout.items):
        part = element(instances, "instance", moduleIdRef=item.board.module, modelIndex=index,
                       path=f"{item.board.module}.fzp")
        element(part, "title", item.name)
        part_views = element(part, "views")
        x, y = item.at
        for layer in layers:
            view = element(part_views, f"{layer}View", layer=layer)
            element(view, "geometry", x=x, y=y, z=2.5 + index / 1000)
            if item.board.kind == "cell":
                label = element(view, "titleGeometry", visible="true", x=x + 12, y=y + 65,
                                z=4, xOffset=12, yOffset=65, textColor="#26364a", fontSize=11)
                element(label, "displayKey", key="")
            parts[index, layer] = element(view, "connectors")

    next_id = len(layout.items)
    for source, target, bends, color in layout.wires:
        points = (layout.position(source), *bends, layout.position(target))
        segments = list(zip(points, points[1:]))
        segment_views = {}
        for offset, ((x, y), (end_x, end_y)) in enumerate(segments):
            model_id = next_id + offset
            wire = element(instances, "instance", moduleIdRef="WireModuleID",
                           modelIndex=model_id, path=":/resources/parts/core/wire.fzp")
            element(wire, "title", f"Wire{model_id}")
            wire_views = element(wire, "views")
            for layer, (wire_layer, flags) in layers.items():
                view = element(wire_views, f"{layer}View", layer=wire_layer)
                element(view, "geometry", x=x, y=y, z=3.5 + model_id / 1000,
                        x1=0, y1=0, x2=end_x - x, y2=end_y - y, wireFlags=flags)
                element(view, "wireExtras", color=color, mils=24, opacity=1, banded=0)
                segment_views[offset, layer] = element(view, "connectors")
        for layer, (wire_layer, _) in layers.items():
            for offset in range(len(segments)):
                for side, endpoint in enumerate((source, target)):
                    connector_id = f"connector{side}"
                    connector = element(segment_views[offset, layer], "connector",
                                        connectorId=connector_id, layer=wire_layer)
                    element(connector, "geometry", x=0, y=0)
                    connects = element(connector, "connects")
                    neighbor = offset - 1 if side == 0 else offset + 1
                    if 0 <= neighbor < len(segments):
                        element(connects, "connect", connectorId=f"connector{1 - side}",
                                modelIndex=next_id + neighbor, layer=wire_layer)
                    else:
                        index, key = endpoint
                        pin_id, _ = layout.items[index].board.contacts()[key]
                        element(connects, "connect", connectorId=pin_id, modelIndex=index, layer=layer)
                        part_pin = element(parts[index, layer], "connector", connectorId=pin_id, layer=layer)
                        element(element(part_pin, "connects"), "connect", connectorId=connector_id,
                                modelIndex=next_id + offset, layer=wire_layer)
        next_id += len(segments)
    return serialize(sketch)


def save_bundle(layout, name):
    files = {f"{name}.fz": fritzing_sketch(layout)}
    for board in {item.board for item in layout.items}:
        files.update(board.files())
    with ZipFile(OUTPUT / f"{name}.fzz", "w") as archive:
        for filename, contents in sorted(files.items()):
            archive.writestr(ZipInfo(filename), contents, compress_type=ZIP_DEFLATED)


def save_channel(layout):
    drawing = svg(738, 202)
    element(drawing, "title", "One MFC channel and its connector labels")
    element(drawing, "desc", "The cell connects to IV J1. IV J2 connects to CV J5. "
            "The multiplexer controls CV J3. The optional patch cable connects to CV J6.")
    element(drawing, "rect", width=738, height=202, rx=12, fill="#f6f8fc")
    group = element(drawing, "g", transform=f"translate(-326 {19 - FIRST_ROW})")
    for source, target, bends, color in layout.wires:
        points = (layout.position(source), *bends, layout.position(target))
        if FIRST_ROW <= points[0][1] <= FIRST_ROW + 168 and points[-1][1] <= FIRST_ROW + 168:
            element(group, "polyline", points=" ".join(f"{x},{y}" for x, y in points),
                    stroke=color, fill="none", **{"stroke-width": 2})
    for item in layout.items:
        x, y = item.at
        if y == FIRST_ROW and item.board.kind in {"cell", "iv", "cv"}:
            item.board.graphics(element(group, "g", transform=f"translate({x} {y})"), footprints=False)
    text(drawing, 24, 132, "From the multiplexer (four wires)", 10)
    (OUTPUT / "channel.svg").write_bytes(serialize(drawing))


def save_sensor_overview():
    drawing = svg(738, 189)
    element(drawing, "title", "MFC01 water-quality sensor wiring")
    element(drawing, "desc", "The five ENV-SDS sensor circuits share the switched I²C "
            "bank on HAT v2 connectors J11 through J16.")
    element(drawing, "rect", width=738, height=189, rx=12, fill="#f6f8fc")
    element(drawing, "rect", x=18, y=16, width=702, height=53, rx=8, fill="#dce8f8")
    text(drawing, 32, 39, "MFC01 · HAT v2", 16, weight=700)
    text(drawing, 32, 57, "J11–J16 · switched I²C for the EZO carriers", 13)
    for index, (_, label, address) in enumerate(WATER_SENSORS):
        x = 18 + index * 141
        element(drawing, "path", d=f"M{x + 69} 69V100", stroke="#6950bd",
                **{"stroke-width": 2})
        element(drawing, "rect", x=x, y=100, width=138, height=54, rx=7, fill="#f7e0ec")
        text(drawing, x + 69, 122, label, 13, weight=700, align="middle")
        text(drawing, x + 69, 141, address, 12, align="middle")
    text(drawing, 18, 175, "Atlas Scientific ENV-SDS kit · default circuit addresses", 12)
    (OUTPUT / "sensors.svg").write_bytes(serialize(drawing))


if __name__ == "__main__":
    OUTPUT.mkdir(parents=True, exist_ok=True)
    for option in (None, "series", "parallel"):
        save_bundle(wire_layout(option), f"mfc-wiring-{option or 'independent'}")
    save_channel(wire_layout(None))
    save_sensor_overview()
