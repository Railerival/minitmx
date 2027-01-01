import xml.etree.ElementTree as ET
import sys
import pygame
import logging
from pathlib import Path
from minitmx._models import (
    _Image,
    _Data,
    _Layer,
    _Property,
    _Object,
    _ObjectGroup,
    _Tileset,
    _Map,
    _SubSurfaceUnit,
)
from minitmx._errors import (
    MinitmxBaseError,
    TagNotFoundError,
    ImageTagNotFoundError,
    TilesetTagNotFoundError,
    FileNotFoundError,
    ImageFileNotFoundError,
    TsxFileNotFoundError,
)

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
    print(image_tag_list[0], type(image_tag_list[0]))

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
        raise ImageTagNotFoundError(
            f"'<image>' tag not found in {tsx_file.name}", "<image>"
        ) from None


def _get_tmx_data(tmx_root: ET.Element[str], TMX_PATH: Path) -> _Map:
    """fetches tmx data"""

    layers: list[_Layer] = []
    tilesets: list[_Tileset] = []
    objectgroups: list[_ObjectGroup] = []
    tileset_tag_list = [element for element in tmx_root if element.tag == "tileset"]
    layer_tag_list = [element for element in tmx_root if element.tag == "layer"]
    objectgroup_tag_list = [element for element in tmx_root if element.tag == "objectgroup"]

    if tmx_root.tag == "map":  # TODO : Throw error if more than one image tag
        _logger.debug(f"'<map>' tag exists in {TMX_PATH.name}")
        version = tmx_root.attrib["version"]
        tiledversion = tmx_root.attrib["tiledversion"]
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
        _logger.debug(
            f"'<tileset>' tag exists in {TMX_PATH.name}, tag_count = {len(tileset_tag_list)}"
        )
        firstgid = int(element.attrib["firstgid"])
        source = element.attrib["source"]
        tileset = _Tileset(firstgid, source)
        tilesets.append(tileset)

    for element in layer_tag_list:
        _logger.debug(f"'<layer>' tag exists in {TMX_PATH.name}, tag_count = {len(layer_tag_list)}")

        data_tag = [
            data for data in element if data.tag == "data"
        ]  # TODO : throw error if more than one data tag, and if tag not present

        width = int(element.attrib["width"])
        height = int(element.attrib["height"])
        id_ = int(element.attrib["id"])
        name = element.attrib["name"]

        data = data_tag[0].text
        data_encoding = data_tag[0].attrib["encoding"]
        data_tag = _Data(data_encoding, data)

        layer = _Layer(id_, name, width, height, data_tag)
        layers.append(layer)

    for element in objectgroup_tag_list:
        _logger.debug(
            f"'<objectgroup>' tag exists in {TMX_PATH.name}, tag_count = {len(objectgroup_tag_list)}"
        )
        id_ = int(element.attrib["id"])
        name = element.attrib["name"]
        objectgroup = _ObjectGroup(id_, name)
        objectgroups.append(objectgroup)

    map_ = _Map(
        version,
        tiledversion,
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


def _parse(TMX_PATH: Path) -> list | list[list[tuple[pygame.Surface, int, tuple[int, int]]]]:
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
            image: pygame.Surface = pygame.image.load(TMX_parent / image_data.file)
        except FileNotFoundError:
            raise ImageFileNotFoundError(
                f"No file named '{image_data.file}' is present in the same level as '{TSX_PATH}'",
                str(image_data.file),
            ) from None

        max_column_count_0 = image_data.columns
        max_row_count_0 = int(image_data.tilecount / image_data.columns)

        lookup_table: list[list[str | _SubSurfaceUnit]] = [
            ["" for cell in range(0, max_column_count_0)] for row in range(0, max_row_count_0)
        ]

        first_gid_1: int = tileset.firstgid
        last_gid_1: int = first_gid_1 + image_data.tilecount

        for gid_1 in range(first_gid_1, last_gid_1):
            column_count_0: int = (gid_1 - first_gid_1) % image_data.columns
            row_count_0: int = (gid_1 - first_gid_1) // image_data.columns

            x: int = (column_count_0) * image_data.tile_width
            y: int = (row_count_0) * image_data.tile_height

            subsurface_width = image_data.tile_width
            subsurface_height = image_data.tile_height

            image_subsurface = image.subsurface(x, y, subsurface_width, subsurface_height)
            coordinates = (x, y)

            image_subsurface_unit = _SubSurfaceUnit(image_subsurface, gid_1, coordinates)
            lookup_table[row_count_0][column_count_0] = image_subsurface_unit

            _logger.debug(lookup_table[row_count_0][column_count_0])

        lookup_tables = lookup_tables + lookup_table

    return lookup_tables
