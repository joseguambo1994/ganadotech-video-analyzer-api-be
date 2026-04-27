import pytest

from src.infrastructure.video.palette import (
    SHEEP_INDICATOR_PALETTE,
    get_bounding_box_color,
    get_bounding_box_color_bgr,
    get_supported_counter_types,
)


def test_sheep_indicator_palette_matches_frontend_colors():
    assert SHEEP_INDICATOR_PALETTE == {
        "male": "#59A7FF",
        "female": "#FF63D8",
        "newborn": "#FF3B30",
        "inHeat": "#34D84E",
        "sick": "#00CFC0",
        "forSale": "#FF9C33",
    }


@pytest.mark.parametrize(
    ("counter_type", "expected_hex", "expected_bgr"),
    [
        ("male", "#59A7FF", (255, 167, 89)),
        ("female", "#FF63D8", (216, 99, 255)),
        ("newborn", "#FF3B30", (48, 59, 255)),
        ("inHeat", "#34D84E", (78, 216, 52)),
        ("sick", "#00CFC0", (192, 207, 0)),
        ("forSale", "#FF9C33", (51, 156, 255)),
    ],
)
def test_bounding_box_color_helpers_return_expected_values(
    counter_type,
    expected_hex,
    expected_bgr,
):
    assert get_bounding_box_color(counter_type) == expected_hex
    assert get_bounding_box_color_bgr(counter_type) == expected_bgr


def test_supported_counter_types_list_matches_palette_keys():
    assert get_supported_counter_types() == (
        "male",
        "female",
        "newborn",
        "inHeat",
        "sick",
        "forSale",
    )
