"""
VU microcode compiled from source (`src/<name>.dsm`)
"""

from pathlib import Path

from splat.util import options
from splat.segtypes.segment import Segment


class PS2SegVu(Segment):
    def out_path(self) -> Path:
        return options.opts.src_path / f"{self.name}.dsm"

    def get_linker_section(self) -> str:
        return ".vutext"

    def get_linker_section_order(self) -> str:
        return ".text"
