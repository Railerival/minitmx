class MinitmxBaseError(Exception):
    """Base exception of minitmx library"""


class TagNotFoundError(MinitmxBaseError):
    """Tag not found in the file"""

    def __init__(self, message, tag):
        self.message = message
        self.tag = tag

    def __str__(self) -> str:
        f"""returns the str version of the {self}"""
        return self.message


class ImageTagNotFoundError(TagNotFoundError):
    """Image tag not found in the file"""


class TilesetTagNotFoundError(TagNotFoundError):
    """Tileset tag not found in the file"""


class FileNotFoundError(MinitmxBaseError):
    """File not found in the directory"""

    def __init__(self, message, file):
        self.message = message
        self.file = file

    def __str__(self) -> str:
        """returns the str version of the FileNotFoundError"""
        return self.message


class TsxFileNotFoundError(FileNotFoundError):
    """tsx file not found in the same directory as tmx file"""


class ImageFileNotFoundError(FileNotFoundError):
    """image file not found in the directory as tsx file"""
