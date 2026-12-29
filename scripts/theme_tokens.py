"""Dandi / Engineering Glass. Units are SVG user units unless noted."""
from dataclasses import dataclass

DISPLAY = '"Helvetica Neue",Helvetica,Arial,sans-serif'
TECH = 'ui-monospace,Menlo,Consolas,monospace'
MARGIN = 44
DEPTH = 16
GLEAM_SECONDS = 12
PLOT = (760, 140)
RIM = 2
SILVER = "#EDF5FF"
BLUE = "#0866FF"
GALLERY_WIDTH = 1440
GALLERY_PAPER = ("#EDF3FA", "#D8E8FF")
GALLERY_INK = ("#101D30", "#080C12")


@dataclass(frozen=True)
class Material:
    canvas: str
    text: str
    accent: str
    edge: str
    sky: str
    bevel: tuple
    face: tuple


THEMES = {
    "light": Material("#FFFFFF", "#091629", "#0049C7", "#BDCEE6", "#D8E8FF",
                      ("#6195D7", "#FFFFFF", "#2265CE", "#EAF9FF", "#85AEED", "#0049C7"),
                      ("#FFFFFF", "#BCD6FF", "#F7FBFF", "#79ACFF", "#FFFFFF")),
    "dark": Material("#0D1117", "#F0F6FC", "#82B7FF", "#344767", "#112C58",
                     ("#E5F8FF", "#34548C", "#091629", "#81C6FF", "#173666", "#649DFF"),
                     ("#7596CA", "#172E52", "#426BB4", "#0B2146", "#9AD4FF")),
}
