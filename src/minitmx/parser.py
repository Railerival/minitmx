import xml.etree.ElementTree as ET
import sys
import pygame
import logging
from pathlib import Path
from minitmx.models import _Image, _Layer, _ObjectGroup, _Tileset, _Map, _SubSurfaceUnit
from minitmx.errors import (
    MinitmxBaseError,
    TagNotFoundError,
    ImageTagNotFoundError,
    TilesetTagNotFoundError,
    FileNotFoundError,
    ImageFileNotFoundError,
    TsxFileNotFoundError,
)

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

    tree: ET.ElementTree[ET.Element[str]] = ET.parse(tsx_file)
    tsx_root: ET.Element[str] = tree.getroot()
    image_tag_list = [element for element in tsx_root if element.tag == "image"]
    image_tag_count = len(image_tag_list)
    tile_width = int(tsx_root.attrib["tilewidth"])
    tile_height = int(tsx_root.attrib["tileheight"])
    tilecount = int(tsx_root.attrib["tilecount"])
    columns = int(tsx_root.attrib["columns"])

    if len(image_tag_list) > 0:  # TODO : Throw error if more than one image tag
        image_tag = image_tag_list[0]
        image_source = image_tag.attrib["source"]
        image_width = int(image_tag.attrib["width"])
        image_height = int(image_tag.attrib["height"])
        image = _Image(
            image_source,
            tile_width,
            tile_height,
            tilecount,
            columns,
            image_width,
            image_height,
        )
        _logger.debug(f"'<image>' tag exists in {tsx_file.name}, tag_count = {image_tag_count=}")
        return image
    else:
        _logger.critical(f"'<image>' tag doesn't exist in {tsx_file.name}")
        raise ImageTagNotFoundError(f"'<image>' tag not found in {tsx_file.name}", "<image>") from None


def _get_tmx_data(tmx_root: ET.Element[str], TMX_PATH: Path) -> _Map:
    """fetches tmx data"""

    layers: list[_Layer] = []
    tilesets: list[_Tileset] = []
    objectgroups: list[_ObjectGroup] = []
    tileset_tag_list = [element for element in tmx_root if element.tag == "tileset"]
    layer_tag_list = [element for element in tmx_root if element.tag == "layer"]
    objectgroup_tag_list = [element for element in tmx_root if element.tag == "objectgroup"]

    if tmx_root.tag == "map":# TODO : Throw error if more than one image tag
        _logger.debug(f"'<map>' tag exists in {TMX_PATH.name}")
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
        _logger.error(f"'<map>' tag does not exist in {TMX_PATH.name}")

    for element in tileset_tag_list:
        _logger.debug(f"'<tileset>' tag exists in {TMX_PATH.name}, tag_count = {len(tileset_tag_list)}")
        firstgid = int(element.attrib["firstgid"])
        source = element.attrib["source"]
        tileset = _Tileset(firstgid, source)
        tilesets.append(tileset)

    for element in layer_tag_list:
        _logger.debug(f"'<layer>' tag exists in {TMX_PATH.name}, tag_count = {len(layer_tag_list)}")
        width = int(element.attrib["width"])
        height = int(element.attrib["height"])
        id_ = int(element.attrib["id"])
        layer = _Layer(id_, width, height)
        layers.append(layer)

    for element in objectgroup_tag_list:
        _logger.debug(f"'<objectgroup>' tag exists in {TMX_PATH.name}, tag_count = {len(objectgroup_tag_list)}")
        id_ = int(element.attrib["id"])
        objectgroup = _ObjectGroup(id_)
        objectgroups.append(objectgroup)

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

    if len(tileset_tag_list) == 0:
        _logger.critical(f"'<tileset>' tag does not exist in {TMX_PATH.name}")
        raise TilesetTagNotFoundError(
            f"'<tileset>' tag not found in {TMX_PATH.name}", "<tileset>"
        ) from None
        
    if len(layer_tag_list) == 0:
        _logger.debug(f"'<layer>' tag does not exist in {TMX_PATH.name}")

    if len(objectgroup_tag_list) == 0:
        _logger.debug(f"'<objectgroup>' tag does not exist in {TMX_PATH.name}")

    return map_


def _parse(TMX_PATH: Path) -> None:  # list[list[list[tuple[pygame.Surface, int, tuple[int]]]]]
    pygame.init()

    lookup_tables: list | list[list[tuple[pygame.Surface, int, tuple[int, int]]]] = []
    TMX_parent = TMX_PATH.parent

    tree: ET.ElementTree[ET.Element[str]] = ET.parse(TMX_PATH)
    tmx_root: ET.Element[str] = tree.getroot()

    map_ = _get_tmx_data(tmx_root, TMX_PATH)

    for tileset in map_.tilesets:
        TSX_PATH = TMX_parent / tileset.source

        try:
            image_data = _get_image_data(TSX_PATH)
        except FileNotFoundError:
            raise TsxFileNotFoundError(
                f"No file named '{tileset.source}' is present in the same level as '{TMX_PATH}'",
                str(tileset.source),
            ) from None
        try:
            image: pygame.Surface = pygame.image.load(ASSETS_PATH / image_data.file)
        except FileNotFoundError:
            raise ImageFileNotFoundError(
                f"No file named '{image_data.file}' is present in the same level as '{TSX_PATH}'",
                str(image_data.file),
            ) from None

        # TODO : Ngl i didnt check the part below, might have some edge cases and issues
        max_column_count_0 = image_data.columns
        max_row_count_0 = int(image_data.tilecount / image_data.columns)

        lookup_table: list[list[str] | list[_SubSurfaceUnit]] = [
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
                gid_1 = gid_0 + 1
                coordinates = (x, y)
                image_subsurface_unit = _SubSurfaceUnit(image_subsurface, gid_1, coordinates)
                lookup_table[row_count_0][column_count_0] = image_subsurface_unit
                _logger.debug(lookup_table[row_count_0][column_count_0])
            except ValueError:
                _logger.critical(f"{row_count_0=}, {column_count_0=}")
        lookup_tables = lookup_tables + lookup_table

    # for row in lookup_tables:
    #     print(row)
    #     print("")


if __name__ == "__main__":
    ASSETS_DIR: str = "/home/rai/Desktop/tmx_parser/assets"  # Temporary code block this will be passed to _parse later by another function in another file
    ASSETS_PATH: Path = Path(ASSETS_DIR)
    TMX_PATH: Path = ASSETS_PATH / "test2.tmx"
    _parse(TMX_PATH)

# TODO : there is 1 ty type checker issue
# NOTE : ig its best to make a module to check the tmx file, tsx file, and png file first throw errors and logs then come for parsing, not sure need to think how that goes given logging has some bugs in here
