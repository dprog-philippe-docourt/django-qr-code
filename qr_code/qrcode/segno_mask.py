"""
Speeds up the choice of the data mask by Segno, which takes most of the time needed to create a QR code.

Segno applies and rates each of the eight masks module by module. The function of this module rates whole lines and whole matrices at once,
and chooses the same mask (ISO/IEC 18004, 7.8.3), hence creates the same QR code.

It replaces a private function of Segno, and only for the releases of Segno it was compared to: any other release keeps its own function.
Remove this module, its import in `maker.py` and its tests once Segno is as fast.
"""
import functools
import re
from typing import Any

import segno
from segno import encoder

COMPARED_SEGNO_VERSIONS = ("1.6.0", "1.6.1", "1.6.4", "1.6.5", "1.6.6")

# A module is a byte: 0 if it is light, 1 if it is dark. An edge separates the lines, and counts as a light area.
_EDGE = b"\x02" * 4
_SAME_COLOR_RUN = re.compile(rb"\x00{5,}|\x01{5,}")
_FINDER_LIKE_PATTERN = re.compile(
    rb"\x01\x00\x01\x01\x01\x00\x01(?:(?<=[\x00\x02]{4}\x01\x00\x01\x01\x01\x00\x01)|(?=[\x00\x02]{4}))"
)

segno_find_and_apply_best_mask: Any = getattr(encoder, "find_and_apply_best_mask", None)


@functools.lru_cache(maxsize=8)
def _get_masks(size: int) -> list[int]:
    """Returns the eight masks for a QR code of the given size: applying a mask to an empty matrix gives the modules that it inverts."""
    masks = []
    for mask_number in range(8):
        empty_matrix = tuple(bytearray(size) for _ in range(size))
        _, mask = segno_find_and_apply_best_mask(empty_matrix, size, size, mask_number)
        masks.append(int.from_bytes(b"".join(mask), "big"))
    return masks


def _get_penalty(modules: int, size: int) -> int:
    """Returns the sum of the four penalties of ISO/IEC 18004, 7.8.3.1, for the modules of a matrix, given as an integer of a byte per module."""
    area = size * size
    flat = modules.to_bytes(area, "big")
    rows = [flat[start:start + size] for start in range(0, area, size)]
    columns = [flat[start::size] for start in range(size)]
    lines = _EDGE.join([b"", *rows, *columns, b""])
    runs_penalty = sum(len(run) - 2 for run in _SAME_COLOR_RUN.findall(lines))

    row_bits = 8 * size
    has_left_neighbor = int.from_bytes((b"\x00" + b"\x01" * (size - 1)) * size, "big")
    same_as_left = ~(modules ^ (modules >> 8)) & has_left_neighbor
    same_as_above = ~(modules ^ (modules >> row_bits))
    blocks = same_as_left & (same_as_left >> row_bits) & same_as_above
    blocks_penalty = 3 * blocks.to_bytes(area, "big").count(1)

    patterns_penalty = 40 * len(_FINDER_LIKE_PATTERN.findall(lines))
    dark_proportion_penalty = 10 * int(abs(flat.count(1) / area * 100 - 50) / 5)
    return runs_penalty + blocks_penalty + patterns_penalty + dark_proportion_penalty


def find_and_apply_best_mask(matrix, width: int, height: int, proposed_mask: None | int = None):
    """Does the same as the function of Segno, which still handles the Micro QR codes and the masks chosen by the caller."""
    is_micro = width < 21
    if is_micro or proposed_mask is not None:
        return segno_find_and_apply_best_mask(matrix, width, height, proposed_mask)
    modules = int.from_bytes(b"".join(matrix), "big")
    masked = [modules ^ mask for mask in _get_masks(width)]
    penalties = [_get_penalty(candidate, width) for candidate in masked]
    best_mask = penalties.index(min(penalties))
    flat = masked[best_mask].to_bytes(width * width, "big")
    return best_mask, tuple(bytearray(flat[start:start + width]) for start in range(0, width * width, width))


def install() -> None:
    if segno.__version__ in COMPARED_SEGNO_VERSIONS:
        encoder.find_and_apply_best_mask = find_and_apply_best_mask
