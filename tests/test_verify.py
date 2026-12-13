import klayout.db as kdb
import pytest

from src.verify import verify_layout


@pytest.mark.parametrize(
    "width, spacing, expected_width, expected_spacing",
    [
        (150, 150, 0, 0),
        (60, 150, 2, 0),
        (150, 60, 0, 1),
        (60, 60, 2, 1),
        (100, 100, 0, 0),
        (99, 100, 2, 0),
        (100, 99, 0, 1),
    ],
)
def test_design_rules(
    tmp_path,
    width,
    spacing,
    expected_width,
    expected_spacing,
):
    layout = kdb.Layout()
    layout.dbu = 0.001

    cell = layout.create_cell("TOP")
    metal = layout.layer(1, 0)

    cell.shapes(metal).insert(kdb.Box(0, 0, 600, width))

    y2 = width + spacing

    cell.shapes(metal).insert(kdb.Box(0, y2, 600, y2 + width))

    path = tmp_path / "test.gds"
    layout.write(str(path))

    result = verify_layout(path)

    assert result["width_violations"] == expected_width

    assert result["spacing_violations"] == expected_spacing

    assert result["passed"] == (expected_width == 0 and expected_spacing == 0)
