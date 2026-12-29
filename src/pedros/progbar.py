from __future__ import annotations

from typing import Iterable, Literal, TypeVar

from pedros.has_dep import has_dep
from pedros.logger import get_logger

__all__ = ["progbar"]

ItemType = TypeVar("ItemType")
Backend = Literal["auto", "rich", "tqdm", "none"]


def _select_backend(requested: str) -> str:
    if requested not in ("auto", "rich", "tqdm", "none"):
        get_logger().warning(f"Invalid backend '{requested}'. Falling back to 'auto'.")
        requested = "auto"

    if requested == "none":
        return "none"

    available = [name for name in ("rich", "tqdm") if has_dep(name)]
    if requested in available:
        return requested

    if requested != "auto":
        get_logger().warning(
            f"backend='{requested}' requested but '{requested}' is not installed. "
            "Falling back."
        )
    elif not available:
        get_logger().warning(
            "No progress bar library found. Install either 'rich' or 'tqdm'."
        )
    return available[0] if available else "none"


def progbar(
    iterable: Iterable[ItemType],
    desc: str | None = None,
    *,
    total: float | None = None,
    disable: bool = False,
    leave: bool = True,
    backend: Backend | str = "auto",
) -> Iterable[ItemType]:
    """
    Displays a progress bar for the provided iterable, using `rich` or `tqdm`.

    Every option works the same with both libraries, so the result does not depend on
    which one is installed. If neither is, the original iterable is returned.

    :param iterable: The iterable whose elements should be iterated over.
    :param desc: Text shown next to the bar. Defaults to the backend's own.
    :param total: Number of expected items. Defaults to `len(iterable)` if it has one.
    :param disable: Whether to return the original iterable, without a progress bar.
    :param leave: Whether the bar stays on screen once finished. Defaults to True.
    :param backend: The library to use:
        - "auto" (default): `rich` if installed, else `tqdm`, else no bar.
        - "rich" or "tqdm": that library, or the other one if it is not installed.
        - "none": no bar, returns the original iterable.
    :return: The input iterable, wrapped with a progress bar if there is one.
    """
    chosen = "none" if disable else _select_backend(backend.strip().lower())

    if chosen == "rich":
        from rich.progress import track

        return track(
            iterable,
            description="Working..." if desc is None else desc,
            total=total,
            transient=not leave,
        )

    if chosen == "tqdm":
        from tqdm import tqdm

        return tqdm(iterable, desc=desc, total=total, leave=leave)

    return iterable
