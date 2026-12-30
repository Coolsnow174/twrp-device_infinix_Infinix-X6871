#!/usr/bin/env python3
"""Patch the 6.18 flashlight.ko so it loads in recovery.

The only thing flashlight.ko takes from mtk_peak_power_budget is
kicker_ppb_request_power(), a power report whose result is unused. That
module pulls in the modem, GPU and battery drivers, which recovery does not
load. This turns the single call into a NOP, clears its relocation and makes
the undefined symbol weak, so the kernel accepts it as unresolved.

Usage:
  python3 tools/patch_flashlight_ko.py [--check] <path-to-flashlight.ko>

--check does not write: exit 0 = already patched, 2 = needs patch, 1 = error.
"""
from __future__ import annotations

import struct
import sys
from pathlib import Path

SYMBOL = b"kicker_ppb_request_power"
BL = 0x94000000
NOP = 0xD503201F
R_AARCH64_NONE = 0
R_AARCH64_CALL26 = 283
SHT_SYMTAB, SHT_RELA = 2, 4
STB_GLOBAL, STB_WEAK = 1, 2


class PatchError(Exception):
    pass


def patch(data: bytearray) -> bool:
    """Patch in place. Return False if the module was already patched."""
    if data[:6] != b"\x7fELF\x02\x01" or struct.unpack_from("<H", data, 18)[0] != 183:
        raise PatchError("not a little-endian AArch64 ELF")
    shoff = struct.unpack_from("<Q", data, 40)[0]
    shentsize, shnum = struct.unpack_from("<HH", data, 58)
    secs = [struct.unpack_from("<IIQQQQIIQQ", data, shoff + i * shentsize)
            for i in range(shnum)]

    symtab = [s for s in secs if s[1] == SHT_SYMTAB]
    if len(symtab) != 1:
        raise PatchError("expected one symbol table")
    _, _, _, _, off, size, link, _, _, _ = symtab[0]
    strings = secs[link][4]
    found = []
    for i in range(size // 24):
        name = strings + struct.unpack_from("<I", data, off + i * 24)[0]
        if data[name:name + len(SYMBOL) + 1] == SYMBOL + b"\0":
            found.append(i)
    if len(found) != 1:
        raise PatchError(f"expected one {SYMBOL.decode()} symbol, found {len(found)}")
    index = found[0]
    info = off + index * 24 + 4
    if struct.unpack_from("<H", data, info + 2)[0] != 0:
        raise PatchError("symbol is defined in this module")

    uses = []
    for sec in secs:
        if sec[1] != SHT_RELA:
            continue
        for pos in range(sec[4], sec[4] + sec[5], 24):
            where, rinfo, _ = struct.unpack_from("<QQq", data, pos)
            if rinfo >> 32 == index:
                uses.append((pos, rinfo & 0xFFFFFFFF, secs[sec[7]][4] + where))
    if len(uses) != 1:
        raise PatchError(f"expected one use of the symbol, found {len(uses)}")
    pos, rtype, insn = uses[0]
    word = struct.unpack_from("<I", data, insn)[0]
    bind = data[info] >> 4

    if (rtype, word, bind) == (R_AARCH64_NONE, NOP, STB_WEAK):
        return False
    if (rtype, word, bind) != (R_AARCH64_CALL26, BL, STB_GLOBAL):
        raise PatchError(f"unexpected call site: type={rtype} insn={word:#x} bind={bind}")
    struct.pack_into("<Q", data, pos + 8, index << 32 | R_AARCH64_NONE)
    struct.pack_into("<I", data, insn, NOP)
    data[info] = STB_WEAK << 4 | data[info] & 0xF
    return True


def main(argv: list[str]) -> int:
    paths = [a for a in argv[1:] if not a.startswith("-")]
    if len(paths) != 1:
        print(__doc__.strip())
        return 1
    path = Path(paths[0])
    try:
        data = bytearray(path.read_bytes())
        changed = patch(data)
    except (OSError, PatchError, struct.error) as exc:
        print(f"error: {path}: {exc}")
        return 1
    if not changed:
        print(f"{path}: already patched")
        return 0
    if "--check" in argv:
        print(f"{path}: needs patch")
        return 2
    path.write_bytes(data)
    print(f"patched {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
