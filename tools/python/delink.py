"""
Cut the SDK, newlib and libgcc objects out of the original game and pack them into archives.

`libraries.yaml` says where each section of each object is, which symbols it defines and which
places hold an address (relocations). With those, every object can be written back as an ordinary
relocatable object, that the linker can place anywhere.
"""

from __future__ import annotations

import yaml
import struct
import argparse
import tempfile
import subprocess

from typing import Any, Literal, NamedTuple, Protocol, cast
from pathlib import Path
from pydantic import BaseModel
from elftools.elf.elffile import ELFFile


CROSS = "mips-ps2-decompals-"


class SymbolSpec(BaseModel):
    name: str
    offset: int
    size: int
    kind: Literal["function", "object"]
    local: bool = False


class RelocationSpec(BaseModel):
    section: str
    offset: int
    type: Literal["R_MIPS_32", "R_MIPS_26", "R_MIPS_HI16", "R_MIPS_LO16", "R_MIPS_GPREL16"]
    symbol: str  # a global symbol, or one of the object's own sections (e.g., ".data")
    addend: int = 0


class SectionSpec(BaseModel):
    name: str
    address: int
    size: int
    alignment: int
    symbols: list[SymbolSpec] = []


class ObjectSpec(BaseModel):
    name: str
    sections: list[SectionSpec]
    relocations: list[RelocationSpec] = []


class LibrarySpec(BaseModel):
    name: str
    objects: list[ObjectSpec]


class Manifest(BaseModel):
    libraries: list[LibrarySpec]


# ELF header
ELF_HEADER_SIZE = 52
SECTION_HEADER_SIZE = 40

ELF_MAGIC = b"\x7fELF\x01\x01\x01"  # 32 bit, little endian
ET_REL = 1
EM_MIPS = 8
EF_MIPS_EE = 0x20924001  # noreorder, 5900, eabi64, mips3: same as the assembler's objects

# section types
SHT_PROGBITS = 1
SHT_SYMTAB = 2
SHT_STRTAB = 3
SHT_NOBITS = 8
SHT_REL = 9

# section flags
SHF_WRITE = 1
SHF_ALLOC = 2
SHF_EXECINSTR = 4
SHF_MIPS_GPREL = 0x10000000

# symbol types
STT_NOTYPE = 0
STT_OBJECT = 1
STT_FUNC = 2
STT_SECTION = 3

# symbol bindings
STB_LOCAL = 0
STB_GLOBAL = 1

SECTION_FLAGS: dict[str, int] = {
    ".text": SHF_ALLOC | SHF_EXECINSTR,
    ".data": SHF_ALLOC | SHF_WRITE,
    ".rodata": SHF_ALLOC,
    ".sdata": SHF_ALLOC | SHF_WRITE | SHF_MIPS_GPREL,
    ".sbss": SHF_ALLOC | SHF_WRITE | SHF_MIPS_GPREL,
    ".bss": SHF_ALLOC | SHF_WRITE,
}

RELOCATION_TYPES: dict[str, int] = {
    "R_MIPS_32": 2,
    "R_MIPS_26": 4,
    "R_MIPS_HI16": 5,
    "R_MIPS_LO16": 6,
    "R_MIPS_GPREL16": 7,
}

# relocations of each section
RelocationMap = dict[str, list[RelocationSpec]]


class StringTable:
    def __init__(self) -> None:
        self.data: bytearray = bytearray(b"\0")

    def add(self, text: str) -> int:
        offset = len(self.data)
        self.data += text.encode() + b"\0"

        return offset


class SymbolTable:
    """Symbols of an object: the file needs all the locals before the globals."""

    def __init__(self) -> None:
        self.strings: StringTable = StringTable()

        # the first symbol is always empty
        self.locals: list[bytes] = [bytes(16)]
        self.globals: list[bytes] = []

        self.section_indices: dict[str, int] = {}
        self.global_indices: dict[str, int] = {}

    def add_section(self, name: str, section: int) -> None:
        self.section_indices[name] = len(self.locals)

        # sections have no name in the symbol table
        self.locals.append(self.pack(0, 0, 0, STB_LOCAL, STT_SECTION, section))

    def add_local(self, name: str, value: int, size: int, kind: int, section: int) -> None:
        self.locals.append(self.pack(self.strings.add(name), value, size, STB_LOCAL, kind, section))

    def add_global(self, name: str, value: int, size: int, kind: int, section: int) -> None:
        self.global_indices[name] = len(self.globals)

        self.globals.append(self.pack(self.strings.add(name), value, size, STB_GLOBAL, kind, section))

    def is_target(self, name: str) -> bool:
        """Relocations can only refer to globals and sections, as local names may not be unique."""
        return name in self.section_indices or name in self.global_indices

    def index_of(self, name: str) -> int:
        """Return the final index of a global or a section (valid once all symbols are added)."""
        if name in self.global_indices:
            return len(self.locals) + self.global_indices[name]

        return self.section_indices[name]

    def to_bytes(self) -> bytes:
        return b"".join(self.locals + self.globals)

    @staticmethod
    def pack(name_offset: int, value: int, size: int, binding: int, kind: int, section: int) -> bytes:
        return struct.pack("<IIIBBH", name_offset, value, size, binding << 4 | kind, 0, section)


class Section(NamedTuple):
    name: str
    type: int
    flags: int
    data: bytes
    size: int
    alignment: int
    link: int = 0
    info: int = 0
    entry_size: int = 0


def get_relocation_field(relocation: RelocationSpec) -> tuple[int, int]:
    """Return the mask of the relocated field and the addend to store in it."""
    kind = relocation.type
    addend = relocation.addend

    if kind == "R_MIPS_32":
        return 0xFFFFFFFF, addend

    if kind == "R_MIPS_26":
        return 0x03FFFFFF, addend >> 2

    if kind == "R_MIPS_HI16":
        return 0xFFFF, (addend + 0x8000) >> 16

    # R_MIPS_LO16 and R_MIPS_GPREL16
    return 0xFFFF, addend


def sort_relocations(relocations: list[RelocationSpec]) -> list[RelocationSpec]:
    """
    Put each group of HI16 right before the LO16 with the same target.

    The linker needs the LO16 that follows a HI16 to know if the lower half carries into the
    upper one, but in the code they can be in any order.
    """
    his: dict[tuple[str, int], list[RelocationSpec]] = {}
    los: dict[tuple[str, int], list[RelocationSpec]] = {}
    others: list[RelocationSpec] = []

    for relocation in relocations:
        target = (relocation.symbol, relocation.addend)

        if relocation.type == "R_MIPS_HI16":
            his.setdefault(target, []).append(relocation)

        elif relocation.type == "R_MIPS_LO16":
            los.setdefault(target, []).append(relocation)

        else:
            others.append(relocation)

    if missing := his.keys() - los.keys():
        raise ValueError(f"HI16 without a matching LO16: {missing}")

    result: list[RelocationSpec] = []

    for target, group in los.items():
        result += his.get(target, []) + group

    return result + others


def read_original(elf: ELFFile, address: int, size: int) -> bytes:
    for segment in elf.iter_segments("PT_LOAD"):
        offset = address - segment["p_vaddr"]

        if 0 <= offset and offset + size <= segment["p_filesz"]:
            return segment.data()[offset : offset + size]

    raise ValueError(f"range 0x{address:x}+0x{size:x} is not in the original file")


def group_relocations(spec: ObjectSpec) -> RelocationMap:
    relocations: RelocationMap = {section.name: [] for section in spec.sections}

    for relocation in spec.relocations:
        relocations[relocation.section].append(relocation)

    return relocations


def make_section(spec: SectionSpec, relocations: list[RelocationSpec], elf: ELFFile) -> Section:
    """Read the section, storing the addends in place of the original addresses."""
    name = spec.name
    size = spec.size
    flags = SECTION_FLAGS[name]
    alignment = spec.alignment

    if name in (".bss", ".sbss"):
        return Section(name, SHT_NOBITS, flags, b"", size, alignment)

    data = bytearray(read_original(elf, spec.address, size))

    for relocation in relocations:
        offset = relocation.offset
        mask, value = get_relocation_field(relocation)

        word: int = struct.unpack_from("<I", data, offset)[0]
        struct.pack_into("<I", data, offset, (word & ~mask) | (value & mask))

    return Section(name, SHT_PROGBITS, flags, bytes(data), size, alignment)


def make_symbols(spec: ObjectSpec) -> SymbolTable:
    symbols = SymbolTable()

    for index, section in enumerate(spec.sections, start=1):
        symbols.add_section(section.name, index)

    for index, section in enumerate(spec.sections, start=1):
        for symbol in section.symbols:
            add_symbol = symbols.add_local if symbol.local else symbols.add_global
            kind = STT_FUNC if symbol.kind == "function" else STT_OBJECT

            add_symbol(symbol.name, symbol.offset, symbol.size, kind, index)

    # anything else is defined in another object
    for relocation in spec.relocations:
        if not symbols.is_target(relocation.symbol):
            symbols.add_global(relocation.symbol, 0, 0, STT_NOTYPE, 0)

    return symbols


def make_relocation_section(
    name: str,
    relocations: list[RelocationSpec],
    symbols: SymbolTable,
    symtab_index: int,
) -> Section:
    data = bytearray()

    for relocation in sort_relocations(relocations):
        symbol_index = symbols.index_of(relocation.symbol)
        relocation_type = RELOCATION_TYPES[relocation.type]

        data += struct.pack("<II", relocation.offset, symbol_index << 8 | relocation_type)

    return Section(
        name=f".rel{name}",
        type=SHT_REL,
        flags=0,
        data=bytes(data),
        size=len(data),
        alignment=4,
        link=symtab_index,
        info=symbols.section_indices[name],
        entry_size=8,
    )


def make_object(spec: ObjectSpec, elf: ELFFile) -> bytes:
    """Build the relocatable object."""
    relocations = group_relocations(spec)
    symbols = make_symbols(spec)

    sections = [make_section(section, relocations[section.name], elf) for section in spec.sections]

    # the symbol table comes after the relocation sections, that need to know its index
    relocated = [name for name, entries in relocations.items() if entries]
    symtab_index = len(sections) + len(relocated) + 1

    for name in relocated:
        sections.append(make_relocation_section(name, relocations[name], symbols, symtab_index))

    symtab = symbols.to_bytes()
    strtab = bytes(symbols.strings.data)

    sections.append(
        Section(
            name=".symtab",
            type=SHT_SYMTAB,
            flags=0,
            data=symtab,
            size=len(symtab),
            alignment=4,
            link=symtab_index + 1,
            info=len(symbols.locals),  # index of the first global
            entry_size=16,
        )
    )

    sections.append(Section(".strtab", SHT_STRTAB, 0, strtab, len(strtab), 1))

    return make_elf(sections)


def make_elf(sections: list[Section]) -> bytes:
    """Lay out the ELF header, the sections and the section headers."""
    names = StringTable()

    name_offsets = [names.add(section.name) for section in sections]
    name_offsets.append(names.add(".shstrtab"))

    sections = [*sections, Section(".shstrtab", SHT_STRTAB, 0, bytes(names.data), len(names.data), 1)]

    output = bytearray(ELF_HEADER_SIZE)
    headers = bytearray(SECTION_HEADER_SIZE)

    for section, name_offset in zip(sections, name_offsets):
        # pad up to the alignment of the section
        output += bytes(-len(output) % section.alignment)

        headers += struct.pack(
            "<10I",
            name_offset,
            section.type,
            section.flags,
            0,  # address
            len(output),  # offset
            section.size,
            section.link,
            section.info,
            section.alignment,
            section.entry_size,
        )

        output += section.data

    output += bytes(-len(output) % 4)

    struct.pack_into(
        "<16sHHIIIIIHHHHHH",
        output,
        0,
        ELF_MAGIC,
        ET_REL,
        EM_MIPS,
        1,  # version
        0,  # entry point
        0,  # program headers offset
        len(output),  # section headers offset
        EF_MIPS_EE,
        ELF_HEADER_SIZE,
        0,  # program header size
        0,  # number of program headers
        SECTION_HEADER_SIZE,
        len(sections) + 1,
        len(sections),  # index of .shstrtab
    )

    return bytes(output + headers)


def load_manifest(manifest_path: Path) -> Manifest:
    # the C loader is many times faster, but it's not always available
    loader: Any = getattr(yaml, "CSafeLoader", yaml.SafeLoader)

    with manifest_path.open(mode="r") as fh:
        return Manifest.model_validate(yaml.load(fh, Loader=loader))


def write_archive(library: LibrarySpec, elf: ELFFile, archive_path: Path) -> None:
    # `ar` would otherwise add the objects to the existing archive
    archive_path.unlink(missing_ok=True)

    with tempfile.TemporaryDirectory() as tmp_dir:
        object_names: list[str] = []

        for spec in library.objects:
            object_name = f"{spec.name}.o"
            object_names.append(object_name)

            object_path = Path(tmp_dir) / object_name
            object_path.write_bytes(make_object(spec, elf))

        subprocess.run([f"{CROSS}ar", "rcsD", str(archive_path), *object_names], cwd=tmp_dir, check=True)


def delink(manifest_path: Path, elf_path: Path, output_dir: Path) -> None:
    """Write '<output_dir>/<library>.a' for each library, with its objects in link order."""
    manifest = load_manifest(manifest_path)

    output_dir.mkdir(parents=True, exist_ok=True)

    with elf_path.open(mode="rb") as fh:
        elf = ELFFile(fh)

        for library in manifest.libraries:
            archive_path = output_dir / f"{library.name}.a"
            write_archive(library, elf, archive_path.resolve())


def main() -> None:
    class ArgsProtocol(Protocol):
        manifest: Path
        elf: Path
        output_dir: Path

    parser = argparse.ArgumentParser(description="Delink the libraries from the original game")
    parser.add_argument("manifest", type=Path, help="path to libraries.yaml")
    parser.add_argument("elf", type=Path, help="path to the original ELF")
    parser.add_argument("output_dir", type=Path, help="where to write the archives")

    args = cast(ArgsProtocol, parser.parse_args())

    delink(args.manifest, args.elf, args.output_dir)


if __name__ == "__main__":
    main()
