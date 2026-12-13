import klayout.db as kdb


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


def verify_layout(
    path,
    min_width=100,
    min_spacing=100,
):
    layout = kdb.Layout()
    layout.read(str(path))

    cell = layout.top_cell()
    layer = layout.layer(1, 0)

    region = kdb.Region(cell.begin_shapes_rec(layer))

    width_errors = region.width_check(min_width)
    spacing_errors = region.space_check(min_spacing)

    return {
        "file": str(path),
        "width_violations": width_errors.size(),
        "spacing_violations": spacing_errors.size(),
        "passed": (width_errors.is_empty() and spacing_errors.is_empty()),
    }


if __name__ == "__main__":
    result = verify_layout("layouts/metal.gds")

    for key, value in result.items():
        print(f"{key}: {value}")
