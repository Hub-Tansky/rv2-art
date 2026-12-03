"""Read the DKO v2 subset emitted by the game's gltf-to-dko.py converter."""
from dataclasses import dataclass
from pathlib import Path
import struct

END = 0x0900


@dataclass
class Surface:
    material: int
    vertices: list
    normals: list
    uv: list


class Reader:
    def __init__(self, path):
        self.data = Path(path).read_bytes()
        self.pos = 0

    def take(self, fmt):
        fmt = '<' + fmt
        value = struct.unpack_from(fmt, self.data, self.pos)
        self.pos += struct.calcsize(fmt)
        return value

    def chunk(self):
        return self.take('H')[0]

    def string(self):
        end = self.data.index(b'\0', self.pos)
        value = self.data[self.pos:end].decode('latin-1')
        self.pos = end + 1
        return value

    def vectors(self, count, size):
        data = self.take(f'{count * size}f')
        return [data[i:i+size] for i in range(0, len(data), size)]


def read_materials(reader):
    materials = []
    for _ in range(reader.take('H')[0]):
        material = {'color': (1, 1, 1, 1)}
        while (tag := reader.chunk()) != END:
            if tag in (0x0210, 0x02C0):
                material['texture' if tag == 0x02C0 else 'name'] = reader.string()
            elif tag in (0x0230, 0x0240, 0x0250, 0x0260):
                color = reader.take('4f')
                if tag == 0x0240:
                    material['color'] = color
            elif tag in (0x0270, 0x0280, 0x0290):
                reader.take({0x0270:'H', 0x0280:'f', 0x0290:'B'}[tag])
            else:
                raise ValueError(f'Unsupported material chunk {tag:#x}')
        materials.append(material)
    return materials[::-1]


def read_surface(reader, frames):
    surface = {}
    while (tag := reader.chunk()) != END:
        if tag == 0x0341:
            surface['material'] = reader.take('H')[0]
        elif tag == 0x0342:
            count = reader.take('I')[0]
            if not count or count % 3:
                raise ValueError('DKO surface must contain complete triangles')
        elif tag in (0x0343, 0x0344):
            surface['vertices' if tag == 0x0343 else 'normals'] = [reader.vectors(count, 3) for _ in range(frames)]
        elif tag == 0x0345:
            surface['uv'] = reader.vectors(count, 2)
        else:
            raise ValueError(f'Unsupported surface chunk {tag:#x}')
    return Surface(**surface)


def transform_chunk(reader, tag, frames=1):
    if tag == 0x0110:
        reader.string()
    elif tag in (0x0120, 0x0130):
        reader.take(f'{frames * (3 if tag == 0x0120 else 9)}f')
    else:
        raise ValueError(f'Unsupported transform chunk {tag:#x}')


def read_dko(path):
    r = Reader(path)
    frames, materials, surfaces = 0, [], []
    while (tag := r.chunk()) != END:
        if tag == 0x0000:
            if r.take('H')[0] != 2:
                raise ValueError(f'{path} is not DKO v2')
        elif tag == 0x0001:
            _, _, frames = r.take('3H')
        elif tag == 0x0200:
            materials = read_materials(r)
        elif tag == 0x0300:
            while (sub := r.chunk()) != END:
                if sub == 0x0340:
                    surfaces.extend(read_surface(r, frames) for _ in range(r.take('H')[0]))
                else:
                    transform_chunk(r, sub)
        elif tag in (0x0100, 0x0400):
            while (sub := r.chunk()) != END:
                transform_chunk(r, sub, frames if tag == 0x0400 else 1)
        else:
            raise ValueError(f'Unsupported DKO chunk {tag:#x}')
    if r.pos != len(r.data) or not surfaces or not materials or not frames:
        raise ValueError(f'Incomplete DKO model {path}')
    return materials, surfaces, frames
