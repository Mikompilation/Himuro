"""
Compile a VU program (.dsm) into an object that the MIPS linker accepts.

The MIPS linker doesn't support the relocations used by `ee-dvp-as`, so the program is first linked
alone with the original `ee-ld`. This is safe since VU programs contain no EE addresses. Its bytes and
its global labels are then written to the final object.
"""

from __future__ import annotations

import argparse
import tempfile
import subprocess

from typing import NamedTuple, Protocol, cast
from pathlib import Path


CROSS = "mips-ps2-decompals-"
CC_BIN = Path(__file__).parent.parent.resolve() / "cc" / "ee-gcc2.9-991111-01" / "bin"

LINKER_SCRIPT = "SECTIONS { .vutext 0 : { *(.vutext) } }\n"


class Label(NamedTuple):
    name: str
    value: int
    section: str


def run(command: list[str], cwd: Path | None = None) -> str:
    result = subprocess.run(command, cwd=cwd, check=True, stdout=subprocess.PIPE, text=True)

    return result.stdout


def link_program(source: Path, tmp_path: Path) -> Path:
    """Assemble the program and link it at address 0."""
    obj_path = tmp_path / "vu.o"
    elf_path = tmp_path / "vu.elf"
    script_path = tmp_path / "vu.ld"

    script_path.write_text(LINKER_SCRIPT)

    # run from the source directory, as included files are relative to it
    run([f"{CC_BIN}/ee-dvp-as", source.name, "-o", str(obj_path)], cwd=source.parent)
    run([f"{CC_BIN}/ee-ld", "-e", "0", "-T", str(script_path), str(obj_path), "-o", str(elf_path)])

    return elf_path


def read_global_labels(elf_path: Path) -> list[Label]:
    labels: list[Label] = []

    for line in run([f"{CROSS}objdump", "-t", str(elf_path)]).splitlines():
        # e.g., "00000590 g       .DVP.overlay..0x0 00000000 DRAWTYPE2"
        fields = line.split()

        if len(fields) >= 5 and fields[1] == "g":
            labels.append(Label(name=fields[-1], value=int(fields[0], 16), section=fields[-3]))

    return sorted(labels, key=lambda label: (label.value, label.name))


def make_asm(labels: list[Label], code_path: Path) -> str:
    """Include the program's bytes, with each label in its place."""
    lines = ['.section .vutext, "ax"', ".align 4"]
    position = 0

    for label in labels:
        lines.append(f".global {label.name}")

        if label.section != ".vutext":
            # entry point: its value is an address in VU memory
            lines.append(f"{label.name} = 0x{label.value:x}")
            continue

        if label.value > position:
            lines.append(f'.incbin "{code_path}", {position}, {label.value - position}')
            position = label.value

        lines.append(f"{label.name}:")

    lines.append(f'.incbin "{code_path}", {position}')

    return "\n".join(lines) + "\n"


def build_vu(source: Path, output: Path) -> None:
    with tempfile.TemporaryDirectory() as tmp_dir:
        tmp_path = Path(tmp_dir)
        code_path = tmp_path / "vu.bin"
        asm_path = tmp_path / "vu.s"

        elf_path = link_program(source, tmp_path)
        run([f"{CROSS}objcopy", "-O", "binary", "-j", ".vutext", str(elf_path), str(code_path)])

        labels = read_global_labels(elf_path)
        asm_path.write_text(make_asm(labels, code_path))

        run([f"{CROSS}as", "-no-pad-sections", "-EL", "-march=5900", "-mabi=eabi", str(asm_path), "-o", str(output)])


def main() -> None:
    class ArgsProtocol(Protocol):
        source: Path
        output: Path

    parser = argparse.ArgumentParser(description="Compile a VU program")
    parser.add_argument("source", type=Path, help="VU source file (.dsm)")
    parser.add_argument("output", type=Path, help="object file to create")

    args = cast(ArgsProtocol, parser.parse_args())

    build_vu(args.source.resolve(), args.output.resolve())


if __name__ == "__main__":
    main()
