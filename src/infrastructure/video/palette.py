from typing import Final, Literal, get_args


CounterType = Literal["male", "female", "newborn", "inHeat", "sick", "forSale"]

SHEEP_INDICATOR_PALETTE: Final[dict[CounterType, str]] = {
    "male": "#59A7FF",
    "female": "#FF63D8",
    "newborn": "#FF3B30",
    "inHeat": "#34D84E",
    "sick": "#00CFC0",
    "forSale": "#FF9C33",
}


def get_bounding_box_color(counter_type: CounterType) -> str:
    return SHEEP_INDICATOR_PALETTE[counter_type]


def get_bounding_box_color_bgr(counter_type: CounterType) -> tuple[int, int, int]:
    hex_color = get_bounding_box_color(counter_type).lstrip("#")
    red = int(hex_color[0:2], 16)
    green = int(hex_color[2:4], 16)
    blue = int(hex_color[4:6], 16)
    return blue, green, red


def get_supported_counter_types() -> tuple[str, ...]:
    return get_args(CounterType)
