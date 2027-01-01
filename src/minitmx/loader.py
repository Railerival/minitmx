# def load_pygame(tmx_file_path : Path): #basically give path to the library
# tmx_data.visible_layers: layer has an attrib that appears when atleast 1 layer is invisible
# tmx_data.get_layer_by_name("Door Layer")
# tmx_data.get_tile_image_by_gid(gidf)

from minitmx._parser import _parse
from pathlib import Path


def test():
    TMX_PATH = Path("/home/rai/Documents/my_space/Dev/tmx_parser/assets/test2.tmx")
    gg = _parse(TMX_PATH)
    # for element in gg:
    #     print(element, "\n")


test()
