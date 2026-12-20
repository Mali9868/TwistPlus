"""Report WCAG 2.2 contrast for pairs of opaque sRGB hex colors."""
import argparse
import re


def luminance(color):
    if not re.fullmatch(r"#?(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{6})", color):
        raise ValueError(f"Expected #RGB or #RRGGBB, got {color!r}")
    digits = color.lstrip("#")
    if len(digits) == 3:
        digits = "".join(c * 2 for c in digits)
    channels = [int(digits[i:i+2], 16) / 255 for i in (0, 2, 4)]
    linear = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
              for c in channels]
    return sum(w * c for w, c in zip((0.2126, 0.7152, 0.0722), linear))


def ratio(a, b):
    dark, light = sorted((luminance(a), luminance(b)))
    return (light + 0.05) / (dark + 0.05)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("colors", nargs="+", help="Foreground background pairs")
    args = parser.parse_args()
    if len(args.colors) % 2:
        parser.error("Provide a foreground and background for each pair")
    for fg, bg in zip(args.colors[::2], args.colors[1::2]):
        try:
            r = ratio(fg, bg)
        except ValueError as exc:
            parser.error(str(exc))
        print(f"{fg} on {bg}: {r:.4f}:1  normal text >=4.5: {r >= 4.5}"
              f"  large text / meaningful UI >=3: {r >= 3}")
