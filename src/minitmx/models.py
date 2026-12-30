import pygame
from dataclasses import dataclass


@dataclass
class Image:
    file: str
    tile_width: int
    tile_height: int
    tilecount: int
    columns: int
    width: int
    height: int


@dataclass
class Layer:
    id_: int
    width: int
    height: int


@dataclass
class Objectgroup:
    id_: int


@dataclass
class Tileset:
    firstgid: int
    source: str


@dataclass
class Map_:
    orientation: str
    renderorder: str
    width: int
    height: int
    tilewidth: int
    tileheight: int
    infinite: int
    nextlayerid: int
    nextobjectid: int
    layers: list[Layer]
    tilesets: list[Tileset]
    objectgroups: list[Objectgroup] | None


@dataclass
class Subsurface_unit:
    subsurface: pygame.Surface
    gid_1: int
    coordinate: tuple[int, int]
