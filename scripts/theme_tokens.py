from dataclasses import dataclass

FONT = "-apple-system,BlinkMacSystemFont,Segoe UI,Helvetica Neue,Arial,sans-serif"
GUTTER = 24
RULE = 2
RADIUS = 3
BAR_STEP = 16
CHART_HEIGHT = 84
WIDTH = 832


@dataclass(frozen=True)
class Ink:
    paper: str
    surface: str
    text: str
    muted: str
    line: str
    accent: str
    deep: str


THEMES = {
    "light": Ink("#FFFFFF", "#F5F7FA", "#101828", "#667085", "#DCEAFF", "#0866FF", "#0054D1"),
    "dark": Ink("#0D1117", "#161B22", "#F0F6FC", "#8B949E", "#30363D", "#5895FF", "#5895FF"),
}
