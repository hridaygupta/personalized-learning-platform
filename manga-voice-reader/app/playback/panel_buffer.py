"""Sliding-window panel buffer (LLD 07).

Holds only the current panel plus up to ``ahead`` panels after and
``behind`` before it; loads on entry, evicts on exit, so memory is bounded
regardless of document length. Forward-first; ``retreat``/``seek`` use the
same window arithmetic so backwards navigation needs no changes here.
"""

from __future__ import annotations

from typing import Callable, Dict, Generic, List, Optional, TypeVar

T = TypeVar("T")

PanelLoader = Callable[[int], T]

DEFAULT_AHEAD = 10
DEFAULT_BEHIND = 10


class PanelWindowBuffer(Generic[T]):
    def __init__(
        self,
        total_panels: int,
        loader: PanelLoader,
        ahead: int = DEFAULT_AHEAD,
        behind: int = DEFAULT_BEHIND,
    ) -> None:
        if total_panels <= 0:
            raise ValueError("total_panels must be positive")
        if ahead < 1:
            raise ValueError("ahead must be at least 1")
        if behind < 0:
            raise ValueError("behind must be >= 0")
        self._total = total_panels
        self._loader = loader
        self._ahead = ahead
        self._behind = behind
        self._cursor = 0
        self._loaded: Dict[int, T] = {}
        self._fill_window()

    @property
    def cursor(self) -> int:
        return self._cursor

    @property
    def total_panels(self) -> int:
        return self._total

    @property
    def loaded_indices(self) -> List[int]:
        return sorted(self._loaded)

    @property
    def at_end(self) -> bool:
        return self._cursor >= self._total - 1

    @property
    def at_start(self) -> bool:
        return self._cursor <= 0

    def current(self) -> T:
        return self._loaded[self._cursor]

    def peek(self, offset: int = 1) -> Optional[T]:
        """Nearby panel without moving; None outside document or window.
        Never triggers a load."""
        return self._loaded.get(self._cursor + offset)

    def advance(self) -> T:
        if self.at_end:
            raise IndexError("Already at the last panel")
        self._cursor += 1
        self._fill_window()
        return self.current()

    def retreat(self) -> T:
        if self.at_start:
            raise IndexError("Already at the first panel")
        self._cursor -= 1
        self._fill_window()
        return self.current()

    def seek(self, index: int) -> T:
        if not 0 <= index < self._total:
            raise IndexError(f"Panel index {index} out of range 0..{self._total - 1}")
        self._cursor = index
        self._fill_window()
        return self.current()

    def _window_range(self) -> range:
        lo = max(0, self._cursor - self._behind)
        hi = min(self._total - 1, self._cursor + self._ahead)
        return range(lo, hi + 1)

    def _fill_window(self) -> None:
        window = self._window_range()
        for index in list(self._loaded):
            if index not in window:
                del self._loaded[index]
        for index in window:
            if index not in self._loaded:
                self._loaded[index] = self._loader(index)
