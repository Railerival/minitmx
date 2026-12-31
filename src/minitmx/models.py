import pygame
from dataclasses import dataclass


@dataclass
class _Image:
    file: str
    tile_width: int
    tile_height: int
    tilecount: int
    columns: int
    width: int
    height: int


@dataclass
class _Layer:
    id_: int
    width: int
    height: int


# TODO : it needs to have list of object class attributes, each of which has properties stored
@dataclass
class _ObjectGroup:
    id_: int


@dataclass
class _Tileset:
    firstgid: int
    source: str


@dataclass
class _Map:
    orientation: str
    renderorder: str
    width: int
    height: int
    tilewidth: int
    tileheight: int
    infinite: int
    nextlayerid: int
    nextobjectid: int
    layers: list[_Layer]
    tilesets: list[_Tileset]
    objectgroups: list[_ObjectGroup] | None


@dataclass
class _SubSurfaceUnit:
    subsurface: pygame.Surface
    gid_1: int
    coordinate: tuple[int, int]
