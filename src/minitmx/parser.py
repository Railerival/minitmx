import xml.etree.ElementTree as ET
import sys
import pygame
import logging
from pathlib import Path
from minitmx.models import _Image, _Layer, _Objectgroup, _Tileset, _Map, _Subsurface_unit

TMX_PATH: Path
TSX_PATH: Path
IMAGE_PATH: Path

_logger = logging.getLogger(__name__)
logging.basicConfig(
    level=logging.DEBUG,
    filename="minitmx.log",
    filemode="w",
    format="[%(asctime)s] %(levelname)s [%(name)s.%(module)s.%(funcName)s:%(lineno)d] %(message)s",
    datefmt="%d/%b/%Y %H:%M:%S",
)


def _get_image_data(tsx_file: Path) -> _Image:
    """fetches image file data"""

    # TODO : the typehint of tree and tsx_root might be wrong
    tree: ET.ElementTree[ET.Element[str]] = ET.parse(tsx_file)
    tsx_root: ET.Element[str] = tree.getroot()
    image_tag_counter: int = 0

    # BUG : Fails when image does not exist and doesnt log it, gives `UnboundLocalError``
    # TODO : Need to add a exception for image tag not found in errors.py
    for child in tsx_root:
        if child.tag == "image":
            image_tag_counter += 1
            file = child.attrib["source"]
            width = int(child.attrib["width"])
            height = int(child.attrib["height"])
        if (image_tag_counter > 0) and (child.tag == "image"):
            _logger.debug("image tag `<image>` exists")
        else:
            _logger.error("image tag `<image>` might not exist")

    tile_width = int(tsx_root.attrib["tilewidth"])
    tile_height = int(tsx_root.attrib["tileheight"])
    tilecount = int(tsx_root.attrib["tilecount"])
    columns = int(tsx_root.attrib["columns"])

    image = _Image(file, tile_width, tile_height, tilecount, columns, width, height)
    return image


def _get_tmx_data(tmx_root: ET.Element[str]) -> _Map:
    """fetches tmx data"""

    layers: list[_Layer] = []
    tilesets: list[_Tileset] = []
    objectgroups: list[_Objectgroup] = []
    layer_counter: int = 0
    object_group_counter: int = 0
    tileset_counter: int = 0

    if tmx_root.tag == "map":
        _logger.debug(f"`<map>` tag exists in tmx")
        orientation = tmx_root.attrib["orientation"]
        renderorder = tmx_root.attrib["renderorder"]
        width = int(tmx_root.attrib["width"])
        height = int(tmx_root.attrib["height"])
        tilewidth = int(tmx_root.attrib["tilewidth"])
        tileheight = int(tmx_root.attrib["tileheight"])
        infinite = int(tmx_root.attrib["infinite"])
        nextlayerid = int(tmx_root.attrib["nextlayerid"])
        nextobjectid = int(tmx_root.attrib["nextobjectid"])
    else:
        _logger.error(f"`<map>` tag does not exist in given tmx file")

    for element in tmx_root:
        # BUG : Fails when layer does not exist and doesnt log it, gives `UnboundLocalError``
        # TODO : not sure if a tmx file can even be used without a layer, like only with objectgroup and other stuff
        # TODO : definitely throw an error for no tilesets in errors.py
        # TODO : might need a better logic for the logging here
        if element.tag == "layer":
            layer_counter += 1
            width = int(element.attrib["width"])
            height = int(element.attrib["height"])
            id_ = int(element.attrib["id"])
            layer = _Layer(id_, width, height)
            layers.append(layer)

        if element.tag == "objectgroup":
            object_group_counter += 1
            id_ = int(element.attrib["id"])
            objectgroup = _Objectgroup(id_)
            objectgroups.append(objectgroup)

        if element.tag == "tileset":
            object_group_counter += 1
            firstgid = int(element.attrib["firstgid"])
            source = element.attrib["source"]
            tileset = _Tileset(firstgid, source)
            tilesets.append(tileset)

        if (layer_counter > 0) and (element.tag == "layer"):
            _logger.debug(f"{layer_counter} layer(s) or more exists")
        else:
            _logger.error("No layers might exist")

        if (object_group_counter > 0) and element.tag == "objectgroup":
            _logger.debug(f"{object_group_counter} objectgroup(s) or more exists")
        else:
            _logger.debug(f"No objectgroup might exist")

        if (tileset_counter > 0) and element.tag == "tileset":
            _logger.debug(f"{tileset_counter} tileset(s) or more exists")
        else:
            _logger.error(f"No tileset might exist")

    map_ = _Map(
        orientation,
        renderorder,
        width,
        height,
        tilewidth,
        tileheight,
        infinite,
        nextlayerid,
        nextobjectid,
        layers,
        tilesets,
        objectgroups,
    )
    return map_


def _parse(TMX_PATH: Path) -> None:  # list[list[list[tuple[pygame.Surface, int, tuple[int]]]]]
    pygame.init()

    lookup_tables: list | list[list[tuple[pygame.Surface, int, tuple[int, int]]]] = []
    TMX_parent = TMX_PATH.parent

    # TODO : the typehint of tree and tsx_root might be wrong
    tree: ET.ElementTree[ET.Element[str]] = ET.parse(TMX_PATH)
    tmx_root: ET.Element[str] = tree.getroot()

    map_ = _get_tmx_data(tmx_root)

    for tileset in map_.tilesets:
        TSX_PATH = (
            TMX_parent / tileset.source
        )
        # TODO : Throw A custom error if the tsx file is not in the same directory,FileNotFoundError
        image_data = _get_image_data(TSX_PATH)
        image: pygame.Surface = pygame.image.load(f"{ASSETS_PATH / image_data.file}")

        # TODO : Ngl i didnt check the part below, might have some edge cases and issues
        max_column_count_0 = image_data.columns
        max_row_count_0 = int(image_data.tilecount / image_data.columns)

        lookup_table: list[list[str] | list[_Subsurface_unit]] = [
            ["" for cell in range(0, max_column_count_0)] for row in range(0, max_row_count_0)
        ]
        first_gid_0: int = tileset.firstgid
        last_gid_0: int = first_gid_0 + image_data.tilecount - 1

        for gid_0 in range(first_gid_0, last_gid_0):  # gid_0 is 0 indexed, what was b again?
            column_count_0: int = (gid_0 - first_gid_0) % image_data.columns
            row_count_0: int = (gid_0 - first_gid_0) // image_data.columns
            try:
                x: int = (column_count_0) * image_data.tile_width
                y: int = (row_count_0) * image_data.tile_height
                subsurface_width = image_data.tile_width
                subsurface_height = image_data.tile_height
                image_subsurface = image.subsurface(x, y, subsurface_width, subsurface_height)
                gid_1 = (gid_0 + 1)
                coordinates = (x, y)
                image_subsurface_unit = _Subsurface_unit(image_subsurface, gid_1, coordinates)
                lookup_table[row_count_0][column_count_0] = image_subsurface_unit
                _logger.debug(lookup_table[row_count_0][column_count_0])
            except ValueError:
                _logger.critical(f"{row_count_0=}, {column_count_0=}")
        lookup_tables = lookup_tables + lookup_table


    for row in lookup_tables:
        print(row)
        print("")


if __name__ == "__main__":
    ASSETS_DIR: str = "/home/rai/Desktop/tmx_parser/assets"  # Temporary code block this will be passed to _parse later by another function in another file
    ASSETS_PATH: Path = Path(ASSETS_DIR)
    TMX_PATH: Path = ASSETS_PATH / "test2.tmx"
    _parse(TMX_PATH)

# TODO : there is 1 ty type checker issue
# NOTE : ig its best to make a module to check the tmx file, tsx file, and png file first throw errors and logs then come for parsing, not sure need to think how that goes given logging has some bugs in here