"""Font management for PilTable — fonts placed in ``fonts/`` directory."""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from enum import Enum
from typing import Optional

from PIL import ImageFont


@dataclass(frozen=True)
class ChineseFont:
    """A Chinese font family with regular and bold variants.

    Stores the filenames (not full paths) of font files placed in the
    ``piltable/fonts/`` directory.  Use :class:`FontPreset` for
    pre-defined fonts, or create your own instance for custom fonts.

    Usage::

        detect_font(prefer=FontPreset.NOTO_SERIF_CJK.value)
    """

    regular_filename: str
    bold_filename: str


class FontPreset(Enum):
    """Pre-defined :class:`ChineseFont` presets.

    Each member is a :class:`ChineseFont` instance.  Place the
    corresponding ``.ttf`` / ``.ttc`` / ``.otf`` files in the
    ``piltable/fonts/`` directory.

    Usage::

        detect_font(prefer=FontPreset.NOTO_SERIF_CJK.value)
    """

    NOTO_SERIF_CJK = ChineseFont(
        regular_filename="NotoSerifCJK-Regular.ttc",
        bold_filename="NotoSerifCJK-Bold.ttc",
    )


def _get_bundled_fonts_dir() -> str:
    """Return the path to the package's bundled fonts directory."""
    return os.path.join(os.path.dirname(__file__), "fonts")


def detect_font(prefer: Optional[ChineseFont] = None) -> tuple[str, str]:
    """Resolve a :class:`ChineseFont` against the bundled ``fonts/`` directory.

    When called without arguments, defaults to
    :attr:`FontPreset.NOTO_SERIF_CJK`.

    Args:
        prefer: A :class:`ChineseFont` instance.  When ``None``, the
                default ``NOTO_SERIF_CJK`` preset is used.

    Returns:
        ``(regular_path, bold_path)`` — absolute paths to the regular
        and bold font files.

    Raises:
        FileNotFoundError: The font directory is missing, or a requested
            font file does not exist.

    Examples::

        >>> detect_font()
        ('.../fonts/NotoSerifCJK-Regular.ttc', '.../fonts/NotoSerifCJK-Bold.ttc')

        >>> detect_font(prefer=FontPreset.NOTO_SERIF_CJK.value)
        ('.../fonts/NotoSerifCJK-Regular.ttc', '.../fonts/NotoSerifCJK-Bold.ttc')
    """
    if prefer is None:
        prefer = FontPreset.NOTO_SERIF_CJK.value

    fonts_dir = _get_bundled_fonts_dir()
    if not os.path.isdir(fonts_dir):
        raise FileNotFoundError(
            f"Font directory not found: {fonts_dir}"
        )

    regular_path = os.path.join(fonts_dir, prefer.regular_filename)
    bold_path = os.path.join(fonts_dir, prefer.bold_filename)

    if not os.path.isfile(regular_path):
        raise FileNotFoundError(
            f"Regular font not found: {regular_path}"
        )
    if not os.path.isfile(bold_path):
        raise FileNotFoundError(
            f"Bold font not found: {bold_path}"
        )

    return regular_path, bold_path


@dataclass
class FontManager:
    """Manages fonts for table rendering (regular & bold)."""

    font_path: Optional[str] = None
    bold_font_path: Optional[str] = None
    size: int = 14

    _regular_font: Optional[ImageFont.FreeTypeFont] = field(
        default=None, repr=False, compare=False
    )
    _bold_font: Optional[ImageFont.FreeTypeFont] = field(
        default=None, repr=False, compare=False
    )

    def __post_init__(self) -> None:
        if self.font_path is None:
            regular_path, bold_path = detect_font()
            self.font_path = regular_path
            self.bold_font_path = bold_path

    def get_font(self, bold: bool = False) -> ImageFont.FreeTypeFont:
        if bold:
            return self._get_bold_font()
        return self._get_regular_font()

    def _get_regular_font(self) -> ImageFont.FreeTypeFont:
        if self._regular_font is not None:
            return self._regular_font
        try:
            if self.font_path and os.path.isfile(self.font_path):
                self._regular_font = ImageFont.truetype(self.font_path, self.size)
            else:
                self._regular_font = ImageFont.load_default()
        except Exception:
            self._regular_font = ImageFont.load_default()
        return self._regular_font

    def _get_bold_font(self) -> ImageFont.FreeTypeFont:
        if self._bold_font is not None:
            return self._bold_font
        try:
            bold_path = self.bold_font_path or self.font_path
            if bold_path and os.path.isfile(bold_path):
                try:
                    self._bold_font = ImageFont.truetype(bold_path, self.size)
                except Exception:
                    self._bold_font = self._simulate_bold()
            else:
                self._bold_font = self._simulate_bold()
        except Exception:
            self._bold_font = self._get_regular_font()
        return self._bold_font

    def _simulate_bold(self) -> ImageFont.FreeTypeFont:
        """Simulate bold by loading regular font with ``stroke_width=1``."""
        regular = self._get_regular_font()
        if hasattr(regular, "font"):
            return regular  # default bitmap font — can't bold
        try:
            fp = self.font_path
            if fp and os.path.isfile(fp):
                return ImageFont.truetype(fp, self.size, stroke_width=1)
        except Exception:
            pass
        return regular

    def get_text_size(self, text: str, bold: bool = False) -> tuple[int, int]:
        """Return ``(width, height)`` of text rendered with the chosen font."""
        font = self.get_font(bold)
        if hasattr(font, "getbbox"):
            bbox = font.getbbox(text)
            w = bbox[2] - bbox[0]
            h = bbox[3] - bbox[1]
        elif hasattr(font, "getsize"):
            w, h = font.getsize(text)  # type: ignore[arg-type]
        else:
            w = len(text) * self.size * 0.6
            h = self.size + 2
        return (int(w) + 1, int(h) + 1)

    def get_line_height(self, bold: bool = False) -> int:
        """Return the height of a single line of text (including descender)."""
        font = self.get_font(bold)
        if hasattr(font, "getmetrics"):
            ascent, descent = font.getmetrics()
            return ascent + descent
        return self.size + 4
