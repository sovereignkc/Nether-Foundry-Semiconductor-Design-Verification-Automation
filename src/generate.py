import klayout.db as kdb


def generate_layout(
    length=600,
    width=100,
    spacing=80,
    x=0,
    y=0,
):
    layout = kdb.Layout()
    layout.dbu = 0.001

    cell = layout.create_cell("TOP")
    metal = layout.layer(1, 0)

    wire1 = kdb.Box(x, y, x + length, y + width)

    y2 = y + width + spacing

    wire2 = kdb.Box(x, y2, x + length, y2 + width)

    cell.shapes(metal).insert(wire1)
    cell.shapes(metal).insert(wire2)

    layout.write("layouts/metal.gds")


def generate_complex_layout():
    layout = kdb.Layout()
    layout.dbu = 0.001

    cell = layout.create_cell("TOP")
    metal = layout.layer(1, 0)

    # 1. Dense parallel wiring
    for i in range(20):
        y = i * 180
        cell.shapes(metal).insert(kdb.Box(0, y, 1000, y + 120))

    # 2. L-shaped metal routing
    points = [
        (2000, 0),
        (2600, 0),
        (2600, 120),
        (2120, 120),
        (2120, 600),
        (2000, 600),
    ]

    polygon = kdb.Polygon([kdb.Point(x, y) for x, y in points])

    cell.shapes(metal).insert(polygon)

    # 3. Metal connection with a narrow bottleneck
    points = [
        (2000, 1000),
        (2300, 1000),
        (2300, 1120),
        (2600, 1120),
        (2600, 1000),
        (2900, 1000),
        (2900, 1300),
        (2600, 1300),
        (2600, 1180),
        (2300, 1180),
        (2300, 1300),
        (2000, 1300),
    ]

    polygon = kdb.Polygon([kdb.Point(x, y) for x, y in points])

    cell.shapes(metal).insert(polygon)

    layout.write("layouts/complex.gds")


def visualize_violations(path, min_width=100, min_spacing=100):
    from pathlib import Path

    import gdstk
    import matplotlib.pyplot as plt
    from matplotlib.patches import Polygon, Rectangle

    layout = kdb.Layout()
    layout.read(str(path))

    cell = layout.top_cell()
    layer = layout.layer(1, 0)
    region = kdb.Region(cell.begin_shapes_rec(layer))

    width_errors = region.width_check(min_width)
    spacing_errors = region.space_check(min_spacing)

    fig, ax = plt.subplots(figsize=(12, 10))

    fig.patch.set_facecolor("#101820")
    ax.set_facecolor("#101820")

    # Draw original semiconductor geometry
    library = gdstk.read_gds(str(path))

    for cell in library.top_level():
        for polygon in cell.get_polygons():
            ax.add_patch(
                Polygon(
                    polygon.points,
                    facecolor="#38bdf8",
                    edgecolor="white",
                    linewidth=0.5,
                    alpha=0.8,
                )
            )

    # Highlight actual DRC violations
    for errors, color, label in [
        (width_errors, "#ff3333", "Width violation"),
        (spacing_errors, "#ff8800", "Spacing violation"),
    ]:
        for i, error in enumerate(errors.each()):
            box = error.bbox()

            ax.add_patch(
                Rectangle(
                    (
                        box.left * layout.dbu,
                        box.bottom * layout.dbu,
                    ),
                    box.width() * layout.dbu,
                    box.height() * layout.dbu,
                    facecolor=color,
                    edgecolor=color,
                    linewidth=1.5,
                    alpha=0.7,
                    label=label if i == 0 else None,
                )
            )

    ax.autoscale()
    ax.set_aspect("equal")
    ax.set_xlabel("X (µm)", color="white")
    ax.set_ylabel("Y (µm)", color="white")
    ax.tick_params(colors="white")
    ax.grid(alpha=0.1)

    ax.set_title(
        f"Noether Foundry | DRC Analysis\n"
        f"Width: {width_errors.size()} | "
        f"Spacing: {spacing_errors.size()}",
        color="white",
        fontsize=15,
    )

    if width_errors.size() or spacing_errors.size():
        ax.legend(loc="upper right")

    output = Path(path).with_suffix(".drc.png")

    fig.savefig(output, dpi=200, bbox_inches="tight")
    plt.close(fig)

    print(f"DRC visualization saved: {output}")


if __name__ == "__main__":
    generate_layout()
    generate_complex_layout()
    visualize_layout("layouts/metal.gds")
    visualize_layout("layouts/complex.gds")
    print("Layout generated successfully.")
