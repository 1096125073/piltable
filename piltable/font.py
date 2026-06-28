"""Font management for PilTable — with Chinese font auto-detection."""

from __future__ import annotations

import logging
import os
import platform
from dataclasses import dataclass, field
from typing import Optional

from PIL import ImageFont

logger = logging.getLogger(__name__)


# Known Chinese font file names (searched in order of preference)
_CHINESE_FONTS: list[str] = [
    # Windows
    "simhei.ttf",       # 黑体 (bold by nature — good for regular + bold)
    "msyh.ttc",         # Microsoft YaHei
    "msyhbd.ttc",       # Microsoft YaHei Bold
    "simsun.ttc",       # 宋体
    "SIMLI.TTF",        # 隶书
    "STZHONGS.TTF",     # 华文楷体
    # macOS
    "PingFang.ttc",     # PingFang SC
    "PingFangSC-Regular.otf",
    "STHeiti Light.ttc",
    "STHeiti Medium.ttc",
    "NotoSansCJK-Regular.ttc",
    # Linux / WSL (common paths)
    "NotoSansCJK-Regular.ttc",
    "NotoSerifCJK-Regular.ttc",
    "wqy-zenhei.ttc",   # WenQuanYi
    "wqy-microhei.ttc",
]


class ChineseFont:
    """Common Chinese font family names for use with ``auto_detect_chinese_font()``.

    Usage::

        from piltable import auto_detect_chinese_font, ChineseFont

        font = auto_detect_chinese_font(prefer=ChineseFont.MICROSOFT_YA_HEI)
    """

    # Windows
    SIM_HEI = "simhei.ttf"                     # 黑体
    MICROSOFT_YA_HEI = "msyh.ttc"              # 微软雅黑
    SIM_SUN = "simsun.ttc"                     # 宋体 (宋体)
    FANG_SONG = "simfang.ttf"                  # 仿宋
    KAI_SHU = "simkai.ttf"                     # 楷体
    LI_SHU = "SIMLI.TTF"                       # 隶书
    # macOS
    PING_FANG = "PingFang.ttc"                 # 苹方
    # Linux / cross-platform
    NOTO_SANS_CJK = "NotoSansCJK-Regular.ttc"  # Noto Sans CJK
    NOTO_SERIF_CJK = "NotoSerifCJK-Regular.ttc"  # Noto Serif CJK
    WQY_ZEN_HEI = "wqy-zenhei.ttc"             # 文泉驿正黑
    WQY_MICRO_HEI = "wqy-microhei.ttc"         # 文泉驿微米黑


def _get_font_search_dirs() -> list[str]:
    """Return platform-specific directories to search for fonts."""
    system = platform.system()
    dirs: list[str] = []

    if system == "Windows":
        # Common Windows font directories
        windir = os.environ.get("WINDIR", "C:\\Windows")
        dirs.append(os.path.join(windir, "Fonts"))
        dirs.append(os.path.join(windir, "WinSxS", "amd64_microsoft-windows-fonts*"))
        # Local user fonts
        local_appdata = os.environ.get("LOCALAPPDATA", "")
        if local_appdata:
            dirs.append(os.path.join(local_appdata, "Microsoft", "Windows", "Fonts"))
    elif system == "Darwin":
        dirs.extend([
            "/System/Library/Fonts",
            "/Library/Fonts",
            os.path.expanduser("~/Library/Fonts"),
        ])
    else:  # Linux / other
        dirs.extend([
            "/usr/share/fonts",
            "/usr/local/share/fonts",
            os.path.expanduser("~/.fonts"),
            os.path.expanduser("~/.local/share/fonts"),
        ])

    return dirs


def auto_detect_chinese_font(prefer: Optional[str] = None) -> Optional[str]:
    """Search for a Chinese-capable font on the system.

    Args:
        prefer: Optional font filename or path to prefer.
                If the preferred font is found, it is returned immediately.
                Otherwise, falls back to the standard search across all font
                directories. Use :class:`ChineseFont` constants for common names.

    Returns:
        The first matching font file path, or *None* if none found.

    Examples::

        >>> auto_detect_chinese_font()
        'C:\\\\Windows\\\\Fonts\\\\simhei.ttf'

        >>> auto_detect_chinese_font(prefer=ChineseFont.MICROSOFT_YA_HEI)
        'C:\\\\Windows\\\\Fonts\\\\msyh.ttc'
    """
    search_dirs = _get_font_search_dirs()

    # --- Try user preference first ---
    if prefer is not None:
        # If it is an absolute path and exists, return it directly
        if os.path.isabs(prefer) and os.path.isfile(prefer):
            return prefer
        # Search for the preferred font filename in all font directories
        for _dir in search_dirs:
            if not os.path.isdir(_dir):
                continue
            try:
                entries = os.listdir(_dir)
            except PermissionError:
                continue
            entries_lower = {e.lower(): e for e in entries}
            if prefer.lower() in entries_lower:
                path = os.path.join(_dir, entries_lower[prefer.lower()])
                if os.path.isfile(path):
                    return path
        # Preferred font not found — log a warning and fall through
        logger.warning(
            "Preferred font '%s' not found on this system. "
            "Falling back to automatic font detection.",
            prefer,
        )

    # --- Standard search ---
    for _dir in search_dirs:
        if not os.path.isdir(_dir):
            continue
        try:
            entries = os.listdir(_dir)
        except PermissionError:
            continue
        entries_lower = {e.lower(): e for e in entries}
        for font_name in _CHINESE_FONTS:
            if font_name.lower() in entries_lower:
                path = os.path.join(_dir, entries_lower[font_name.lower()])
                if os.path.isfile(path):
                    return path

    # Broader scan: look for any .ttf / .ttc that contains CJK keywords
    keywords = ("cjk", "chinese", "hans", "sc", "sim", "hei", "ming", "song", "fang", "kai")
    for _dir in search_dirs:
        if not os.path.isdir(_dir):
            continue
        try:
            for entry in os.listdir(_dir):
                lower = entry.lower()
                ext = os.path.splitext(lower)[1]
                if ext not in (".ttf", ".ttc", ".otf"):
                    continue
                if any(kw in lower for kw in keywords):
                    path = os.path.join(_dir, entry)
                    if os.path.isfile(path):
                        return path
        except PermissionError:
            continue

    return None


def _resolve_bold_path(font_path: str) -> Optional[str]:
    """Try to find the bold variant for a given font path.

    E.g. 'msyh.ttc' -> 'msyhbd.ttc', 'simhei.ttf' -> None (already bold).
    """
    dirname = os.path.dirname(font_path)
    basename = os.path.basename(font_path)
    name_lower = basename.lower()

    # Known bold pairings
    bold_pairs = {
        "msyh.ttc": "msyhbd.ttc",
        "msyh.ttf": "msyhbd.ttf",
        "simsun.ttc": "simsun.ttc",  # simsun has a built-in bold weight within same file
        "simsun.ttf": "simsun.ttf",
        "pingfang.ttc": "pingfang.ttc",
        "stheitisc.ttf": "stheitisc.ttf",
    }

    for normal, bold_name in bold_pairs.items():
        if name_lower == normal:
            bold_path = os.path.join(dirname, bold_name)
            if os.path.isfile(bold_path):
                return bold_path
            break

    # If font name contains 'bold' / 'bd' / 'heavy', it's already bold
    for tag in ("bold", "bd", "heavy", "black"):
        if tag in name_lower:
            return font_path  # already bold

    return None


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
        # Auto-detect Chinese font if none set
        if self.font_path is None:
            detected = auto_detect_chinese_font()
            if detected is not None:
                self.font_path = detected
                # Try to find bold variant
                bold_path = _resolve_bold_path(detected)
                if bold_path and bold_path != detected:
                    self.bold_font_path = bold_path
                # If the auto-detected font itself is bold (like SimHei),
                # use the same path for both
                elif bold_path == detected:
                    self.bold_font_path = detected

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
                    # Fall back to regular font + stroke simulation
                    self._bold_font = self._simulate_bold()
            else:
                # No custom font — simulate bold on default
                self._bold_font = self._simulate_bold()
        except Exception:
            self._bold_font = self._get_regular_font()
        return self._bold_font

    def _simulate_bold(self) -> ImageFont.FreeTypeFont:
        """Simulate bold by loading regular font with a small stroke width.

        Note: stroke_width is only available in Pillow >= 9.0 and the font
        must be a TrueType font, not the default bitmap font.
        """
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
        """Return (width, height) of text rendered with the chosen font."""
        font = self.get_font(bold)
        if hasattr(font, "getbbox"):
            bbox = font.getbbox(text)
            w = bbox[2] - bbox[0]
            h = bbox[3] - bbox[1]
        elif hasattr(font, "getsize"):
            w, h = font.getsize(text)  # type: ignore[arg-type]
        else:
            # Fallback: approximate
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
