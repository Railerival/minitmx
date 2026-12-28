import xml.etree.ElementTree as ET 
import sys
import pygame
import logging
from dataclasses import dataclass
from pathlib import Path

ASSETS_DIR : str = "/home/rai/Desktop/tmx_parser/assets"
ASSETS_PATH : Path = Path(ASSETS_DIR)
TMX_PATH : Path = ASSETS_PATH / "test2.tmx"
tree = ET.parse(TMX_PATH) #WET
root = tree.getroot()
TSX_PATH : Path
IMAGE_PATH : Path

logger = logging.getLogger(__name__)
logging.basicConfig(
    level=logging.DEBUG,
    filename="lib.log",
    filemode="w",
    format="[%(asctime)s] %(levelname)s [%(name)s.%(module)s.%(funcName)s:%(lineno)d] %(message)s",
    datefmt="%d/%b/%Y %H:%M:%S",
)

@dataclass
class Image():
    file : str
    tile_width : int
    tile_height : int
    tilecount : int 
    columns : int
    width : int
    height : int

@dataclass
class Layer():
    id_ : int
    width : int
    height : int

@dataclass
class Objectgroup():
    id_ : int

@dataclass
class Tileset():
    firstgid : int
    source : str
    
@dataclass
class Map_():
    orientation : str 
    renderorder : str 
    width : int 
    height : int 
    tilewidth : int
    tileheight : int
    infinite : int
    nextlayerid : int
    nextobjectid : int
    layer : list[Layer]
    tileset : list[Tileset]
    objectgroup : list[Objectgroup | None]

def get_tsx_file(root : ET.Element) -> str:
    """fetches tsx file name"""

    for child in root:
        if child.tag == "tileset":
            tsx_file : str = child.attrib["source"]
            break
    return tsx_file

def get_image_data(tsx_file : Path) -> Image:
    """fetches image file data"""

    tree : ET.ElementTree[ET.Element[str]] = ET.parse(tsx_file)
    root : ET.Element[str] = tree.getroot()

    for child in root:
        if child.tag == "image":
            file = child.attrib["source"]
            width = int(child.attrib["width"]) 
            height = int(child.attrib["height"])

    tile_width = int(root.attrib["tilewidth"])
    tile_height = int(root.attrib["tileheight"])
    tilecount = int(root.attrib["tilecount"]) 
    columns = int(root.attrib["columns"])

    image = Image(file, tile_width, tile_height, tilecount, columns, width, height)
    return image

def get_tmx_data() -> Map_:
    """fetches tmx data"""

    layers = []
    tilesets = []
    objectgroups = []

    if root.tag == "map":
            orientation = root.attrib["orientation"]
            renderorder = root.attrib["renderorder"]
            width = int(root.attrib["width"])
            height = int(root.attrib["height"])
            tilewidth = int(root.attrib["tilewidth"])
            tileheight = int(root.attrib["tileheight"])
            infinite = int(root.attrib["infinite"])
            nextlayerid = int(root.attrib["nextlayerid"])
            nextobjectid = int(root.attrib["nextobjectid"])

    for element in root:

        if element.tag == "layer":
            width = int(element.attrib["width"])
            height = int(element.attrib["height"])
            id_ = int(element.attrib["id"])
            layer = Layer(id_, width, height)
            layers.append(layer)
            
        if element.tag == "objectgroup":
            id_ = int(element.attrib["id"])
            objectgroup = Objectgroup(id_)
            objectgroups.append(objectgroup)

        if element.tag == "tileset":
            firstgid = int(element.attrib["firstgid"])
            source = element.attrib["source"]
            tileset = Tileset(firstgid, source)
            tilesets.append(tileset) 

    map_ = Map_(orientation, renderorder, width, height, tilewidth, tileheight, infinite, nextlayerid, nextobjectid, layers, tilesets, objectgroups)
    return map_

def main():
    pygame.init()
    map_ = get_tmx_data()

    TSX_FILENAME = get_tsx_file(root)
    TSX_PATH = ASSETS_PATH / TSX_FILENAME
    image_data = get_image_data(TSX_PATH)
    image : pygame.Surface = pygame.image.load(f"{ASSETS_PATH / image_data.file}")
    
    lookup_table : list[list[str]] | list[list[tuple[pygame.Surface, int, tuple[int, int]]]] = [["" for cell in range(0, image_data.width)] for row in range(0, image_data.height)]
    for gid_0b in range(0, image_data.tilecount):#gid_0 is 0 indexed so making it index 1
        column_count_0b = gid_0b % image_data.columns
        row_count_0b = gid_0b // image_data.columns
        try:
            x : int = (column_count_0b) * image_data.tile_width
            y : int = (row_count_0b) * image_data.tile_height
            subsurface_width = image_data.tile_width
            subsurface_height = image_data.tile_height
            image_subsurface_unit = (image.subsurface((x, y, subsurface_width, subsurface_height)), (gid_0b + 1), (x, y))
            lookup_table[row_count_0b][column_count_0b] = image_subsurface_unit
            logger.debug(lookup_table[row_count_0b][column_count_0b])
        except ValueError:
            logger.critical(f"{row_count_0b=}, {column_count_0b=}")
    print(lookup_table)


if __name__ == "__main__":
    main()
