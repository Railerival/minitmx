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
class _Data:
    encoding: str
    text: str | None


@dataclass
class _Layer:
    id_: int
    name: str
    width: int
    height: int
    data: _Data


@dataclass
class _Property:
    name: str
    type: int
    value: str


@dataclass
class _Object:
    id_: int
    x: int
    y: int
    width: int
    height: int
    property: list[_Property]


@dataclass
class _ObjectGroup:
    id_: int
    name: str


@dataclass
class _Tileset:
    firstgid: int
    source: str


@dataclass
class _Map:
    version: str
    tiledversion: str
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
