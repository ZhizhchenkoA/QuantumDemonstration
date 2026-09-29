"""
Красивый генератор презентации:
- распределение Планка;
- закон смещения Вина;
- тёмная современная тема;
- генерация фонов, иконок, графиков и слайдов на Python.

Запуск:
    python generate_presentation.py

Результат:
    assets/
    Planck_Wien_presentation.pptx
"""

from pathlib import Path

import numpy as np

import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties, findfont
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch

from PIL import Image, ImageDraw, ImageFilter, ImageFont

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

from planck_wien_core import (
    H,
    C,
    K_B,
    WIEN_B,
    planck_spectral_radiance_per_micron,
    wien_peak_wavelength_micron,
    planck_peak_spectral_radiance_per_micron,
    wien_approximation_per_micron,
    rayleigh_jeans_approximation_per_micron,
)


ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "assets"
OUTPUT = ROOT / "Planck_Wien_presentation.pptx"

ASSETS.mkdir(exist_ok=True, parents=True)


# ----------------------------------------------------------------------
# Палитра
# ----------------------------------------------------------------------

# Для PowerPoint: RGB-кортежи
TEXT_LIGHT = (234, 240, 255)
TEXT_MUTED = (168, 183, 214)

CARD = (18, 27, 52)
CARD_BORDER = (72, 92, 140)

ACCENT_CYAN = (0, 229, 255)
ACCENT_GREEN = (72, 239, 158)
ACCENT_ORANGE = (255, 138, 76)
ACCENT_PURPLE = (155, 107, 255)
ACCENT_YELLOW = (255, 214, 10)
ACCENT_RED = (255, 92, 138)

BACKGROUND_TOP = (18, 30, 66)
BACKGROUND_BOTTOM = (4, 8, 18)

# Для matplotlib: HEX
LIGHT_TEXT = "#EAF0FF"
MUTED_TEXT = "#A8B7D6"

CYAN_HEX = "#00E5FF"
GREEN_HEX = "#48EF9E"
ORANGE_HEX = "#FF8A4C"
PURPLE_HEX = "#9B6BFF"
YELLOW_HEX = "#FFD60A"
RED_HEX = "#FF5C8A"
WHITE_HEX = "#EAF0FF"


FONT_MAIN = "Segoe UI"
FONT_MONO = "Consolas"

SW = Inches(13.333)
SH = Inches(7.5)


# ----------------------------------------------------------------------
# Пути к ассетам
# ----------------------------------------------------------------------

BACKGROUND = ASSETS / "background_dark.png"

TITLE_CURVE = ASSETS / "title_curve.png"
FORMULA_PLANCK = ASSETS / "formula_planck.png"
FORMULA_WIEN = ASSETS / "formula_wien.png"
FORMULA_RAYLEIGH_JEANS = ASSETS / "formula_rayleigh_jeans.png"
FORMULA_WIEN_APPROX = ASSETS / "formula_wien_approx.png"

PLANCK_CURVES = ASSETS / "planck_curves_dark.png"
WIEN_PLOT = ASSETS / "wien_plot_dark.png"
EXAMPLES_CHART = ASSETS / "examples_chart.png"
INTERACTIVE_SNAPSHOT = ASSETS / "interactive_snapshot_dark.png"

PLANCK_CURVES = ASSETS / "planck_curves_dark.png"
WIEN_PLOT = ASSETS / "wien_plot_dark.png"
APPROXIMATIONS_PLOT = ASSETS / "approximations_dark.png"

TERMINAL_MOCKUP = ASSETS / "terminal_mockup.png"
FLOWCHART = ASSETS / "flowchart.png"
CONSTANTS_DASHBOARD = ASSETS / "constants_dashboard.png"
MODEL_SCHEMA = ASSETS / "model_schema.png"
CHECKLIST = ASSETS / "checklist.png"
MEDIA_SUGGESTIONS = ASSETS / "media_suggestions.png"

ICON_T = ASSETS / "icon_T.png"
ICON_LAMBDA = ASSETS / "icon_lambda.png"
ICON_B = ASSETS / "icon_b.png"
ICON_H = ASSETS / "icon_h.png"
ICON_C = ASSETS / "icon_c.png"
ICON_K = ASSETS / "icon_k.png"
ICON_FORMULA = ASSETS / "icon_formula.png"
ICON_FLOW = ASSETS / "icon_flow.png"
ICON_PLAY = ASSETS / "icon_play.png"
ICON_CHECK = ASSETS / "icon_check.png"
ICON_INFO = ASSETS / "icon_info.png"
ICON_STAR = ASSETS / "icon_star.png"


# ----------------------------------------------------------------------
# Утилиты для генерации картинок
# ----------------------------------------------------------------------

def _pil_font(size: int, mono: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    """
    Пытается взять DejaVu Sans / DejaVu Sans Mono через matplotlib.
    Если не получается — возвращает дефолтный шрифт PIL.
    """
    try:
        family = "DejaVu Sans Mono" if mono else "DejaVu Sans"
        font_path = findfont(FontProperties(family=family), fallback_to_default=True)
        return ImageFont.truetype(font_path, size)
    except Exception:
        return ImageFont.load_default()


def _no_shadow(shape) -> None:
    """
    Отключает наследование тени у фигуры PowerPoint, если это возможно.
    """
    try:
        shape.shadow.inherit = False
    except Exception:
        pass


def _style_dark_ax(ax) -> None:
    """
    Тёмный стиль для осей matplotlib с прозрачным фоном.
    """
    ax.set_facecolor("none")
    ax.tick_params(colors=MUTED_TEXT, labelsize=10)

    for spine in ax.spines.values():
        spine.set_color("#4E6390")
        spine.set_linewidth(0.8)

    ax.xaxis.label.set_color(LIGHT_TEXT)
    ax.yaxis.label.set_color(LIGHT_TEXT)
    ax.title.set_color(LIGHT_TEXT)

    ax.grid(
        True,
        which="both",
        linestyle=":",
        linewidth=0.7,
        color="white",
        alpha=0.14,
    )


def make_background(path: Path) -> None:
    """
    Градиентный тёмный фон с сеткой и мягкими цветными свечениями.
    """
    w, h = 1920, 1080

    img = Image.new("RGB", (w, h), BACKGROUND_BOTTOM)
    draw = ImageDraw.Draw(img)

    # Вертикальный градиент
    for y in range(h):
        t = y / (h - 1)
        r = int(BACKGROUND_TOP[0] * (1 - t) + BACKGROUND_BOTTOM[0] * t)
        g = int(BACKGROUND_TOP[1] * (1 - t) + BACKGROUND_BOTTOM[1] * t)
        b = int(BACKGROUND_TOP[2] * (1 - t) + BACKGROUND_BOTTOM[2] * t)
        draw.line([(0, y), (w, y)], fill=(r, g, b))

    rgba = img.convert("RGBA")

    # Тонкая сетка
    grid = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    gd = ImageDraw.Draw(grid)

    step = 90
    for x in range(0, w, step):
        gd.line([(x, 0), (x, h)], fill=(255, 255, 255, 10), width=1)

    for y in range(0, h, step):
        gd.line([(0, y), (w, y)], fill=(255, 255, 255, 8), width=1)

    rgba = Image.alpha_composite(rgba, grid)

    # Мягкие цветовые пятна
    glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)

    gd.ellipse([1200, -300, 2250, 750], fill=ACCENT_CYAN + (42,))
    gd.ellipse([-350, 650, 750, 1550], fill=ACCENT_ORANGE + (34,))
    gd.ellipse([450, 300, 1150, 1000], fill=(120, 90, 255, 18))

    glow = glow.filter(ImageFilter.GaussianBlur(170))
    rgba = Image.alpha_composite(rgba, glow)

    rgba.convert("RGB").save(path, quality=95)


def make_icon(path: Path, symbol: str, color: tuple[int, int, int], size: int = 512) -> None:
    """
    Простая круглая иконка с символом.
    """
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))

    # Свечение
    glow = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    margin = 70
    gd.ellipse(
        [margin, margin, size - margin, size - margin],
        fill=color + (80,),
    )
    glow = glow.filter(ImageFilter.GaussianBlur(30))
    img = Image.alpha_composite(img, glow)

    d = ImageDraw.Draw(img)

    # Основной круг
    d.ellipse(
        [75, 75, size - 75, size - 75],
        fill=(17, 26, 50, 245),
        outline=color + (255,),
        width=10,
    )

    # Внутреннее кольцо
    d.ellipse(
        [100, 100, size - 100, size - 100],
        outline=(255, 255, 255, 35),
        width=2,
    )

    font = _pil_font(int(size * 0.40))
    bbox = d.textbbox((0, 0), symbol, font=font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]

    d.text(
        ((size - tw) / 2 - bbox[0], (size - th) / 2 - bbox[1] - int(size * 0.02)),
        symbol,
        font=font,
        fill=(240, 244, 255, 255),
    )

    img.save(path)


def make_formula(latex: str, path: Path, fontsize: int = 46, figsize: tuple[float, float] = (12.0, 2.2)) -> None:
    """
    Формула как прозрачный PNG через matplotlib mathtext.
    """
    fig = plt.figure(figsize=figsize, dpi=220)
    fig.patch.set_alpha(0)

    ax = fig.add_axes([0.0, 0.0, 1.0, 1.0])
    ax.axis("off")

    ax.text(
        0.5,
        0.5,
        latex,
        ha="center",
        va="center",
        fontsize=fontsize,
        color=LIGHT_TEXT,
    )

    fig.savefig(path, transparent=True, bbox_inches="tight", pad_inches=0.18)
    plt.close(fig)


def make_title_curve(path: Path) -> None:
    """
    Декоративная кривая Планка для титульного слайда.
    """
    T = 5778.0
    lam_um = np.linspace(0.05, 4.0, 1200)
    lam_m = lam_um * 1e-6

    B = planck_spectral_radiance_per_micron(lam_m, T)
    B = np.where(B > 0, B, np.nan)

    max_b = np.nanmax(B)
    if max_b > 0:
        B = B / max_b

    fig, ax = plt.subplots(figsize=(8.5, 5.5), dpi=220)
    fig.patch.set_alpha(0)
    ax.axis("off")

    # Эффект свечения
    for lw, alpha, color in [
        (20, 0.04, CYAN_HEX),
        (14, 0.07, CYAN_HEX),
        (9, 0.10, GREEN_HEX),
        (4.5, 0.35, WHITE_HEX),
        (2.4, 0.95, WHITE_HEX),
    ]:
        ax.plot(lam_um, B, lw=lw, color=color, alpha=alpha, solid_capstyle="round")

    lp = float(wien_peak_wavelength_micron(T))
    bp = float(np.interp(lp, lam_um, B))

    ax.plot(
        lp,
        bp,
        "o",
        ms=9,
        color=YELLOW_HEX,
        markeredgecolor="white",
        markeredgewidth=1.2,
    )

    ax.set_xlim(0.0, 4.2)
    ax.set_ylim(0.0, 1.16)

    fig.savefig(path, transparent=True, bbox_inches="tight", pad_inches=0.08)
    plt.close(fig)


def make_planck_curves(path: Path) -> None:
    """
    Семейство кривых Планка для разных температур.
    """
    temps = np.array([2000, 3000, 4000, 5000, 5778, 7000, 10000], dtype=float)
    colors = [CYAN_HEX, GREEN_HEX, YELLOW_HEX, ORANGE_HEX, RED_HEX, PURPLE_HEX, WHITE_HEX]

    lam_um = np.linspace(0.1, 5.0, 1600)
    lam_m = lam_um * 1e-6

    fig, ax = plt.subplots(figsize=(10.5, 6.2), dpi=200)
    fig.patch.set_alpha(0)

    for T, color in zip(temps, colors):
        B = planck_spectral_radiance_per_micron(lam_m, T)
        B = np.where(B > 0, B, np.nan)

        ax.plot(lam_um, B, lw=2.4, color=color, label=f"T = {T:g} K")

        lp = float(wien_peak_wavelength_micron(T))
        bp = float(planck_peak_spectral_radiance_per_micron(T))

        ax.plot(lp, bp, "o", color=color, ms=5)
        ax.plot([lp, lp], [bp * 0.18, bp], color=color, ls=":", lw=1.2, alpha=0.55)

    ax.axvspan(0.38, 0.78, color=YELLOW_HEX, alpha=0.10)

    ax.set_yscale("log")
    ax.set_xlim(0.1, 5.0)

    ax.set_xlabel("Длина волны λ, мкм")
    ax.set_ylabel(r"$B_\lambda$, Вт/(м²·ср·мкм)")
    ax.set_title("Распределение Планка при разных температурах")

    _style_dark_ax(ax)

    leg = ax.legend(title="Температура", frameon=False, loc="best", fontsize=9)
    leg.get_title().set_color(LIGHT_TEXT)
    for txt in leg.get_texts():
        txt.set_color(LIGHT_TEXT)

    fig.tight_layout()
    fig.savefig(path, transparent=True, bbox_inches="tight", pad_inches=0.12)
    plt.close(fig)

def make_approximations_plot(path: Path) -> None:
    """
    Сравнение распределения Планка с приближениями Вина и Рэлея-Джинса.
    """
    T = 5778.0

    lam_um = np.linspace(0.1, 5.0, 1600)
    lam_m = lam_um * 1e-6

    B = planck_spectral_radiance_per_micron(lam_m, T)
    W = wien_approximation_per_micron(lam_m, T)
    RJ = rayleigh_jeans_approximation_per_micron(lam_m, T)

    B_plot = np.where(B > 0, B, np.nan)
    W_plot = np.where(W > 0, W, np.nan)
    RJ_plot = np.where(RJ > 0, RJ, np.nan)

    with np.errstate(divide="ignore", invalid="ignore"):
        ratio_W = np.where(B > 0, W / B, np.nan)
        ratio_RJ = np.where(B > 0, RJ / B, np.nan)

    ratio_W = np.where(np.isfinite(ratio_W) & (ratio_W > 0), ratio_W, np.nan)
    ratio_RJ = np.where(np.isfinite(ratio_RJ) & (ratio_RJ > 0), ratio_RJ, np.nan)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.8, 5.4), dpi=200)
    fig.patch.set_alpha(0)

    # Левый график: абсолютные значения
    ax1.plot(lam_um, B_plot, lw=2.6, color=WHITE_HEX, label="Планк")
    ax1.plot(lam_um, W_plot, lw=2.0, color=YELLOW_HEX, linestyle="--", label="Вин")
    ax1.plot(lam_um, RJ_plot, lw=2.0, color=GREEN_HEX, linestyle="-.", label="Рэлей-Джинс")

    ax1.axvspan(0.38, 0.78, color=YELLOW_HEX, alpha=0.12)
    ax1.set_yscale("log")
    ax1.set_xlim(0.1, 5.0)

    ax1.set_xlabel("λ, мкм")
    ax1.set_ylabel(r"$B_\lambda$, Вт/(м²·ср·мкм)")
    ax1.set_title(f"Сравнение при T = {T:.0f} K")

    _style_dark_ax(ax1)

    leg1 = ax1.legend(frameon=False, fontsize=9, loc="upper right")
    for txt in leg1.get_texts():
        txt.set_color(LIGHT_TEXT)

    # Правый график: отношение к Планку
    ax2.semilogx(lam_um, ratio_W, lw=2.2, color=YELLOW_HEX, label="Вин / Планк")
    ax2.semilogx(lam_um, ratio_RJ, lw=2.2, color=GREEN_HEX, label="Рэлей-Джинс / Планк")
    ax2.axhline(1.0, color=WHITE_HEX, linestyle=":", linewidth=1.4, alpha=0.8)

    ax2.set_yscale("log")
    ax2.set_xlim(0.1, 5.0)
    ax2.set_ylim(1e-3, 1e3)

    ax2.set_xlabel("λ, мкм")
    ax2.set_ylabel("Отношение к $B_\lambda$ Планка")
    ax2.set_title("Где приближения совпадают, а где ошибаются")

    _style_dark_ax(ax2)

    leg2 = ax2.legend(frameon=False, fontsize=9, loc="upper right")
    for txt in leg2.get_texts():
        txt.set_color(LIGHT_TEXT)

    fig.tight_layout()
    fig.savefig(path, transparent=True, bbox_inches="tight", pad_inches=0.12)
    plt.close(fig)

def make_wien_plot(path: Path) -> None:
    """
    Лог-лог график закона Вина.
    """
    T = np.logspace(np.log10(100), np.log10(20000), 400)
    lam = wien_peak_wavelength_micron(T)

    fig, ax = plt.subplots(figsize=(9.5, 5.8), dpi=200)
    fig.patch.set_alpha(0)

    ax.loglog(T, lam, lw=2.8, color=CYAN_HEX, label=r"$\lambda_{\max}=b/T$")
    ax.axhspan(0.38, 0.78, color=YELLOW_HEX, alpha=0.12, label="видимый диапазон")

    examples = [
        ("Человек", 310.0),
        ("Печь", 1000.0),
        ("Лампа", 2700.0),
        ("Солнце", 5778.0),
    ]

    for name, temp in examples:
        lp = float(wien_peak_wavelength_micron(temp))
        ax.plot(temp, lp, "o", color=ORANGE_HEX, ms=6)
        ax.annotate(
            f"{name}\n{lp:.2f} мкм",
            (temp, lp),
            textcoords="offset points",
            xytext=(8, 8),
            fontsize=9,
            color=LIGHT_TEXT,
        )

    ax.set_xlabel("Температура T, K")
    ax.set_ylabel(r"$\lambda_{\max}$, мкм")
    ax.set_title("Закон смещения Вина")

    _style_dark_ax(ax)

    leg = ax.legend(frameon=False, loc="upper right", fontsize=9)
    for txt in leg.get_texts():
        txt.set_color(LIGHT_TEXT)

    ax.text(
        0.04,
        0.92,
        rf"$b={WIEN_B:.4e}\ \mathrm{{m\cdot K}}$",
        transform=ax.transAxes,
        fontsize=11,
        color=LIGHT_TEXT,
        bbox=dict(facecolor="#121C36", alpha=0.75, edgecolor="none", boxstyle="round,pad=0.35"),
    )

    fig.tight_layout()
    fig.savefig(path, transparent=True, bbox_inches="tight", pad_inches=0.12)
    plt.close(fig)


def make_examples_chart(path: Path) -> None:
    """
    Горизонтальная лог-шкала: где находится λ_max у разных объектов.
    """
    data = [
        ("Солнце", 5778.0, float(wien_peak_wavelength_micron(5778.0)), "видимый", CYAN_HEX),
        ("Лампа накаливания", 2700.0, float(wien_peak_wavelength_micron(2700.0)), "ближний ИК", YELLOW_HEX),
        ("Печь", 1000.0, float(wien_peak_wavelength_micron(1000.0)), "ИК", ORANGE_HEX),
        ("Человек", 310.0, float(wien_peak_wavelength_micron(310.0)), "дальний ИК", RED_HEX),
        ("Реликтовое излучение", 2.725, float(wien_peak_wavelength_micron(2.725)), "микроволны", PURPLE_HEX),
    ]

    data = sorted(data, key=lambda item: item[2])

    y = np.arange(len(data))

    fig, ax = plt.subplots(figsize=(10.5, 5.8), dpi=200)
    fig.patch.set_alpha(0)

    ax.axvspan(0.38, 0.78, color=YELLOW_HEX, alpha=0.12)

    for yi, (name, temp, lam, region, color) in zip(y, data):
        ax.hlines(yi, 0.1, lam, color=color, alpha=0.32, linewidth=10)
        ax.plot(
            lam,
            yi,
            "o",
            color=color,
            ms=12,
            markeredgecolor="white",
            markeredgewidth=1.2,
        )

        ax.annotate(
            f"{lam:.3g} мкм",
            (lam, yi),
            xytext=(12, 0),
            textcoords="offset points",
            color=LIGHT_TEXT,
            fontsize=10,
            va="center",
        )

        ax.annotate(
            region,
            (lam, yi),
            xytext=(12, -16),
            textcoords="offset points",
            color=MUTED_TEXT,
            fontsize=9,
            va="top",
        )

    ax.set_yticks(y)
    ax.set_yticklabels([d[0] for d in data], color=LIGHT_TEXT)
    ax.invert_yaxis()

    ax.set_xscale("log")
    ax.set_xlim(0.1, 5000.0)

    ax.set_xlabel(r"$\lambda_{\max}$, мкм")
    ax.set_title("Где находится максимум теплового излучения")

    _style_dark_ax(ax)
    ax.grid(axis="y", visible=False)

    fig.tight_layout()
    fig.savefig(path, transparent=True, bbox_inches="tight", pad_inches=0.12)
    plt.close(fig)


def make_interactive_snapshot(path: Path) -> None:
    """
    Статичный снимок, имитирующий окно интерактивной демонстрации.
    """
    T = 5778.0

    lam_um = np.linspace(0.02, 5.0, 1000)
    lam_m = lam_um * 1e-6

    B = planck_spectral_radiance_per_micron(lam_m, T)
    B = np.where(B > 0, B, np.nan)

    lp = float(wien_peak_wavelength_micron(T))
    bp = float(planck_peak_spectral_radiance_per_micron(T))

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.5, 5.2), dpi=200)
    fig.patch.set_alpha(0)

    # Левая панель: Планк
    ax1.plot(lam_um, B, color=CYAN_HEX, lw=2.6, label=r"$B_\lambda(T)$")
    ax1.axvline(lp, color=ORANGE_HEX, ls="--", lw=1.6, label=rf"$\lambda_{{\max}}={lp:.3f}$ мкм")
    ax1.plot(lp, bp, "o", color=YELLOW_HEX, ms=7)
    ax1.axvspan(0.38, 0.78, color=YELLOW_HEX, alpha=0.12, label="видимый диапазон")

    ax1.set_yscale("log")
    ax1.set_xlabel("λ, мкм")
    ax1.set_ylabel(r"$B_\lambda$, Вт/(м²·ср·мкм)")
    ax1.set_title(f"Планк, T = {T:.0f} K")

    _style_dark_ax(ax1)

    leg1 = ax1.legend(frameon=False, fontsize=8, loc="upper right")
    for txt in leg1.get_texts():
        txt.set_color(LIGHT_TEXT)

    # Правая панель: Вин
    T_range = np.logspace(np.log10(100), np.log10(20000), 300)
    lam_range = wien_peak_wavelength_micron(T_range)

    ax2.loglog(T_range, lam_range, color=CYAN_HEX, lw=2.4, label=r"$\lambda_{\max}=b/T$")
    ax2.plot(T, lp, "o", color=RED_HEX, ms=8, label="текущая точка")

    ax2.set_xlabel("T, K")
    ax2.set_ylabel(r"$\lambda_{\max}$, мкм")
    ax2.set_title("Закон Вина")

    _style_dark_ax(ax2)

    leg2 = ax2.legend(frameon=False, fontsize=8, loc="upper right")
    for txt in leg2.get_texts():
        txt.set_color(LIGHT_TEXT)

    fig.suptitle("Пример интерактивной демонстрации", color=LIGHT_TEXT, fontsize=14)
    fig.tight_layout(rect=[0, 0, 1, 0.94])

    fig.savefig(path, transparent=True, bbox_inches="tight", pad_inches=0.12)
    plt.close(fig)


def make_terminal_mockup(path: Path) -> None:
    """
    Красивый мок ап терминала для слайда «как запустить».
    """
    size = (1400, 820)
    img = Image.new("RGBA", size, (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    # Окно
    d.rounded_rectangle(
        [30, 30, size[0] - 30, size[1] - 30],
        radius=34,
        fill=(9, 14, 30, 245),
        outline=(82, 104, 156, 255),
        width=3,
    )

    # Заголовок окна
    d.rounded_rectangle(
        [30, 30, size[0] - 30, 128],
        radius=34,
        fill=(23, 34, 62, 255),
    )
    d.rectangle([30, 94, size[0] - 30, 128], fill=(23, 34, 62, 255))

    # Кнопки macOS-style
    for i, col in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
        d.ellipse([72 + i * 44, 66, 100 + i * 44, 94], fill=col)

    d.text(
        (size[0] // 2 - 135, 68),
        "interactive_demo.py",
        font=_pil_font(32),
        fill=(220, 232, 255, 255),
    )

    lines = [
        ("$ python interactive_demo.py", CYAN_HEX),
        ("", None),
        ("T = 5778 K", LIGHT_TEXT),
        ("λ_max = 0.501 мкм", GREEN_HEX),
        ("Двигайте ползунок — кривая и точка Вина обновляются", MUTED_TEXT),
    ]

    y = 190
    for text, color in lines:
        if text:
            d.text(
                (95, y),
                text,
                font=_pil_font(38, mono=True),
                fill=color,
            )
        y += 72

    # Курсор
    d.rectangle([95, y - 18, 123, y + 28], fill=(0, 229, 255, 230))

    img.save(path)


def make_flowchart(path: Path) -> None:
    """
    Схема проекта: формула -> демонстрация -> закон Вина -> презентация.
    """
    fig, ax = plt.subplots(figsize=(11.0, 5.5), dpi=200)
    fig.patch.set_alpha(0)

    ax.axis("off")
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 6)

    boxes = [
        (0.35, 3.35, "Формула\nПланка", CYAN_HEX),
        (3.35, 3.35, "Интерактив\nT, λ", GREEN_HEX),
        (6.35, 3.35, "Закон\nВина", ORANGE_HEX),
        (9.35, 3.35, "Презентация\n.pptx", PURPLE_HEX),
    ]

    box_w = 2.25
    box_h = 1.15

    for x, y, text, color in boxes:
        ax.add_patch(
            FancyBboxPatch(
                (x, y),
                box_w,
                box_h,
                boxstyle="round,pad=0.02,rounding_size=0.18",
                facecolor=color,
                edgecolor="none",
                alpha=0.92,
            )
        )
        ax.text(
            x + box_w / 2,
            y + box_h / 2,
            text,
            ha="center",
            va="center",
            color="#07101F",
            fontsize=13,
            fontweight="bold",
        )

    # Стрелки
    for i in range(len(boxes) - 1):
        x1 = boxes[i][0] + box_w
        y1 = boxes[i][1] + box_h / 2
        x2 = boxes[i + 1][0]
        y2 = boxes[i + 1][1] + box_h / 2

        ax.add_patch(
            FancyArrowPatch(
                (x1, y1),
                (x2, y2),
                arrowstyle="-|>",
                mutation_scale=18,
                linewidth=2,
                color="#7C90B8",
            )
        )

    ax.text(
        6.0,
        1.75,
        "Один скрипт генерирует графики, иконки, фон и готовую презентацию",
        ha="center",
        va="center",
        color=MUTED_TEXT,
        fontsize=13,
    )

    fig.savefig(path, transparent=True, bbox_inches="tight", pad_inches=0.12)
    plt.close(fig)


def make_constants_dashboard(path: Path) -> None:
    """
    Карточки с физическими постоянными.
    """
    items = [
        ("h", f"{H:.4e}", "Дж·с", CYAN_HEX),
        ("c", f"{C:.3e}", "м/с", GREEN_HEX),
        ("k_B", f"{K_B:.4e}", "Дж/К", ORANGE_HEX),
        ("b", f"{WIEN_B:.4e}", "м·К", PURPLE_HEX),
    ]

    positions = [
        (0.35, 3.15),
        (5.15, 3.15),
        (0.35, 0.35),
        (5.15, 0.35),
    ]

    fig, ax = plt.subplots(figsize=(10.5, 5.5), dpi=200)
    fig.patch.set_alpha(0)

    ax.axis("off")
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5.8)

    box_w = 4.5
    box_h = 2.2

    for (sym, value, unit, color), (x, y) in zip(items, positions):
        ax.add_patch(
            FancyBboxPatch(
                (x, y),
                box_w,
                box_h,
                boxstyle="round,pad=0.02,rounding_size=0.18",
                facecolor="#111B34",
                edgecolor=color,
                linewidth=2,
                alpha=0.96,
            )
        )

        ax.text(
            x + 0.45,
            y + 1.55,
            sym,
            color=color,
            fontsize=30,
            fontweight="bold",
            va="center",
        )

        ax.text(
            x + 0.45,
            y + 0.88,
            value,
            color=LIGHT_TEXT,
            fontsize=18,
            family="monospace",
            va="center",
        )

        ax.text(
            x + 0.45,
            y + 0.38,
            unit,
            color=MUTED_TEXT,
            fontsize=14,
            va="center",
        )

    fig.savefig(path, transparent=True, bbox_inches="tight", pad_inches=0.12)
    plt.close(fig)


def make_model_schema(path: Path) -> None:
    """
    Схема того, что показывает демонстрация.
    """
    T = 5000.0
    lam_um = np.linspace(0.05, 5.0, 1000)
    lam_m = lam_um * 1e-6

    B = planck_spectral_radiance_per_micron(lam_m, T)
    B = np.where(B > 0, B, np.nan)

    max_b = np.nanmax(B)
    if max_b > 0:
        B = B / max_b

    lp = float(wien_peak_wavelength_micron(T))
    bp = float(np.interp(lp, lam_um, B))

    fig, ax = plt.subplots(figsize=(10.0, 5.8), dpi=200)
    fig.patch.set_alpha(0)

    ax.plot(lam_um, B, color=WHITE_HEX, lw=3.0)
    ax.fill_between(lam_um, 0, B, color=CYAN_HEX, alpha=0.12)

    ax.axvspan(0.38, 0.78, color=YELLOW_HEX, alpha=0.15)
    ax.axvline(lp, color=ORANGE_HEX, ls="--", lw=1.8)
    ax.plot(lp, bp, "o", color=ORANGE_HEX, ms=8)

    ax.annotate(
        r"$\lambda_{\max}=b/T$",
        xy=(lp, bp),
        xytext=(lp + 0.9, bp + 0.14),
        color=LIGHT_TEXT,
        fontsize=12,
        arrowprops=dict(arrowstyle="->", color=ORANGE_HEX, lw=1.5),
    )

    ax.annotate(
        "видимый диапазон",
        xy=(0.58, 0.05),
        color=YELLOW_HEX,
        fontsize=11,
        ha="center",
    )

    ax.annotate(
        "ползунок T меняет\nвысоту и положение пика",
        xy=(2.7, 0.78),
        color=MUTED_TEXT,
        fontsize=11,
        ha="center",
    )

    ax.set_xlabel("λ, мкм")
    ax.set_ylabel("Нормированная $B_\lambda$")
    ax.set_title("Схема интерактивной модели")

    ax.set_xlim(0.0, 5.0)
    ax.set_ylim(0.0, 1.18)

    _style_dark_ax(ax)

    fig.tight_layout()
    fig.savefig(path, transparent=True, bbox_inches="tight", pad_inches=0.12)
    plt.close(fig)


def make_checklist(path: Path) -> None:
    """
    Чек-лист для слайда с выводами.
    """
    items = [
        ("Формула Планка убирает ультрафиолетовую катастрофу", CYAN_HEX),
        ("Закон Вина даёт λ_max без численного поиска по сетке", ORANGE_HEX),
        ("Ползунки делают физику наглядной", GREEN_HEX),
        ("Презентация собирается кодом на Python", PURPLE_HEX),
        ("Проект легко расширять новыми законами и графиками", YELLOW_HEX),
    ]

    fig, ax = plt.subplots(figsize=(10.5, 5.5), dpi=200)
    fig.patch.set_alpha(0)

    ax.axis("off")
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)

    y = 5.0

    for text, color in items:
        ax.add_patch(Circle((0.75, y), 0.28, color=color, alpha=0.20))
        ax.add_patch(Circle((0.75, y), 0.28, fill=False, edgecolor=color, lw=2))

        ax.text(
            0.75,
            y,
            "✓",
            ha="center",
            va="center",
            color=color,
            fontsize=18,
            fontweight="bold",
        )

        ax.text(
            1.35,
            y,
            text,
            va="center",
            color=LIGHT_TEXT,
            fontsize=15,
        )

        y -= 0.95

    fig.savefig(path, transparent=True, bbox_inches="tight", pad_inches=0.12)
    plt.close(fig)


def make_media_suggestions(path: Path) -> None:
    """
    Подсказки, какие реальные медиа можно вставить.
    """
    cards = [
        ("Полость АЧТ", "фото лаборатории / нагретый объект", CYAN_HEX),
        ("Солнце и звёзды", "спектр или фото солнечного диска", YELLOW_HEX),
        ("Лампа накаливания", "фото + ИК-съёмка", ORANGE_HEX),
        ("Тепловизор", "человек или животное в ИК", GREEN_HEX),
        ("CMB", "карта реликтового излучения", PURPLE_HEX),
        ("Скриншот демки", "ваше окно с ползунками", WHITE_HEX),
    ]

    positions = [
        (0.30, 3.45),
        (4.15, 3.45),
        (8.00, 3.45),
        (0.30, 0.35),
        (4.15, 0.35),
        (8.00, 0.35),
    ]

    fig, ax = plt.subplots(figsize=(11.0, 5.8), dpi=200)
    fig.patch.set_alpha(0)

    ax.axis("off")
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 6.4)

    box_w = 3.55
    box_h = 2.35

    for (title, desc, color), (x, y) in zip(cards, positions):
        ax.add_patch(
            FancyBboxPatch(
                (x, y),
                box_w,
                box_h,
                boxstyle="round,pad=0.02,rounding_size=0.18",
                facecolor="#111B34",
                edgecolor=color,
                linewidth=2,
                alpha=0.96,
            )
        )

        ax.add_patch(Circle((x + 0.58, y + 1.72), 0.28, color=color, alpha=0.22))
        ax.add_patch(Circle((x + 0.58, y + 1.72), 0.28, fill=False, edgecolor=color, lw=2))

        ax.text(
            x + 0.58,
            y + 1.72,
            "IMG",
            ha="center",
            va="center",
            color=color,
            fontsize=10,
            fontweight="bold",
        )

        ax.text(
            x + 1.08,
            y + 1.72,
            title,
            va="center",
            color=LIGHT_TEXT,
            fontsize=14,
            fontweight="bold",
        )

        ax.text(
            x + 0.35,
            y + 0.95,
            desc,
            va="top",
            color=MUTED_TEXT,
            fontsize=11,
        )

    fig.savefig(path, transparent=True, bbox_inches="tight", pad_inches=0.12)
    plt.close(fig)


# ----------------------------------------------------------------------
# PowerPoint helpers
# ----------------------------------------------------------------------

def rgb(color: tuple[int, int, int]) -> RGBColor:
    return RGBColor(color[0], color[1], color[2])


def add_slide(prs: Presentation):
    """
    Новый пустой слайд с фоном.
    """
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide.shapes.add_picture(str(BACKGROUND), 0, 0, width=SW, height=SH)
    return slide


def add_card(
    slide,
    left,
    top,
    width,
    height,
    fill: tuple[int, int, int] = CARD,
    line: tuple[int, int, int] | None = CARD_BORDER,
    radius: float = 0.07,
):
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)

    shape.fill.solid()
    shape.fill.fore_color.rgb = rgb(fill)

    if line is None:
        shape.line.fill.background()
    else:
        shape.line.color.rgb = rgb(line)
        shape.line.width = Pt(1)

    try:
        shape.adjustments[0] = radius
    except Exception:
        pass

    _no_shadow(shape)
    return shape


def add_accent(
    slide,
    left,
    top,
    width,
    height,
    color: tuple[int, int, int] = ACCENT_CYAN,
):
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, left, top, width, height)
    shape.fill.solid()
    shape.fill.fore_color.rgb = rgb(color)
    shape.line.fill.background()
    _no_shadow(shape)
    return shape


def add_text(
    slide,
    left,
    top,
    width,
    height,
    text: str,
    size: int = 18,
    bold: bool = False,
    color: tuple[int, int, int] = TEXT_LIGHT,
    align=PP_ALIGN.LEFT,
    font: str = FONT_MAIN,
    anchor=MSO_ANCHOR.TOP,
    line_spacing: float = 1.12,
):
    tb = slide.shapes.add_textbox(left, top, width, height)
    tf = tb.text_frame

    tf.word_wrap = True
    tf.vertical_anchor = anchor

    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0

    lines = str(text).split("\n")

    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = line_spacing

        run = p.add_run()
        run.text = line
        run.font.size = Pt(size)
        run.font.bold = bold
        run.font.color.rgb = rgb(color)
        run.font.name = font

    return tb


def add_bullets(
    slide,
    left,
    top,
    width,
    height,
    items: list[str],
    size: int = 18,
    color: tuple[int, int, int] = TEXT_LIGHT,
    bullet_color: tuple[int, int, int] = ACCENT_CYAN,
    spacing: int = 9,
):
    tb = slide.shapes.add_textbox(left, top, width, height)
    tf = tb.text_frame

    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.TOP

    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0

    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(spacing)
        p.line_spacing = 1.18

        r_bullet = p.add_run()
        r_bullet.text = "•  "
        r_bullet.font.size = Pt(size)
        r_bullet.font.bold = True
        r_bullet.font.color.rgb = rgb(bullet_color)
        r_bullet.font.name = FONT_MAIN

        r_text = p.add_run()
        r_text.text = item
        r_text.font.size = Pt(size)
        r_text.font.color.rgb = rgb(color)
        r_text.font.name = FONT_MAIN

    return tb


def add_picture_fit(slide, path: Path, left, top, width, height):
    """
    Вставляет картинку с сохранением пропорций и центрированием в боксе.
    """
    with Image.open(path) as im:
        iw, ih = im.size

    scale = min(width / iw, height / ih)

    new_w = int(iw * scale)
    new_h = int(ih * scale)

    new_left = int(left + (width - new_w) / 2)
    new_top = int(top + (height - new_h) / 2)

    pic = slide.shapes.add_picture(str(path), new_left, new_top, width=new_w, height=new_h)
    _no_shadow(pic)
    return pic


def add_header(slide, title: str, subtitle: str | None = None, icon: Path | None = None):
    icon_size = Inches(0.78)
    title_left = Inches(1.55) if icon else Inches(0.70)

    if icon is not None:
        add_picture_fit(slide, icon, Inches(0.62), Inches(0.44), icon_size, icon_size)

    add_text(
        slide,
        title_left,
        Inches(0.42),
        Inches(11.0),
        Inches(0.65),
        title,
        size=29,
        bold=True,
        color=TEXT_LIGHT,
    )

    add_accent(
        slide,
        title_left,
        Inches(1.08),
        Inches(1.70),
        Pt(4),
        ACCENT_CYAN,
    )

    if subtitle:
        add_text(
            slide,
            title_left,
            Inches(1.17),
            Inches(11.2),
            Inches(0.42),
            subtitle,
            size=14,
            color=TEXT_MUTED,
        )


def set_notes(slide, text: str) -> None:
    slide.notes_slide.notes_text_frame.text = text


def add_two_column_slide(
    prs: Presentation,
    title: str,
    subtitle: str,
    bullets: list[str],
    image_path: Path,
    caption: str | None = None,
    icon: Path | None = None,
    notes: str | None = None,
):
    slide = add_slide(prs)
    add_header(slide, title, subtitle, icon)

    left = Inches(0.62)
    top = Inches(1.85)
    col_h = Inches(4.95)

    left_w = Inches(5.75)
    right_l = Inches(6.82)
    right_w = Inches(5.88)

    # Левая карточка с текстом
    add_card(
        slide,
        left - Inches(0.10),
        top - Inches(0.10),
        left_w + Inches(0.20),
        col_h + Inches(0.20),
        fill=CARD,
        line=CARD_BORDER,
    )

    add_bullets(
        slide,
        left + Inches(0.18),
        top + Inches(0.12),
        left_w - Inches(0.36),
        col_h - Inches(0.24),
        bullets,
        size=18,
    )

    # Правая карточка с картинкой
    add_card(
        slide,
        right_l - Inches(0.10),
        top - Inches(0.10),
        right_w + Inches(0.20),
        col_h + Inches(0.20),
        fill=CARD,
        line=CARD_BORDER,
    )

    pad = Inches(0.24)
    caption_h = Inches(0.42) if caption else Inches(0.0)

    add_picture_fit(
        slide,
        image_path,
        right_l + pad,
        top + pad,
        right_w - pad * 2,
        col_h - pad * 2 - caption_h,
    )

    if caption:
        add_text(
            slide,
            right_l + pad,
            top + col_h - Inches(0.40),
            right_w - pad * 2,
            Inches(0.35),
            caption,
            size=12,
            color=TEXT_MUTED,
            align=PP_ALIGN.CENTER,
        )

    if notes:
        set_notes(slide, notes)

    return slide


def add_wide_image_slide(
    prs: Presentation,
    title: str,
    subtitle: str,
    image_path: Path,
    caption: str | None,
    takeaways: list[tuple[str, str, tuple[int, int, int]]],
    icon: Path | None = None,
    notes: str | None = None,
):
    slide = add_slide(prs)
    add_header(slide, title, subtitle, icon)

    card_left = Inches(0.58)
    card_top = Inches(1.78)
    card_width = SW - Inches(1.16)
    card_height = Inches(4.00)

    add_card(
        slide,
        card_left,
        card_top,
        card_width,
        card_height,
        fill=CARD,
        line=CARD_BORDER,
    )

    pad = Inches(0.22)
    caption_h = Inches(0.38) if caption else Inches(0.0)

    add_picture_fit(
        slide,
        image_path,
        card_left + pad,
        card_top + pad,
        card_width - pad * 2,
        card_height - pad * 2 - caption_h,
    )

    if caption:
        add_text(
            slide,
            card_left + pad,
            card_top + card_height - Inches(0.40),
            card_width - pad * 2,
            Inches(0.35),
            caption,
            size=12,
            color=TEXT_MUTED,
            align=PP_ALIGN.CENTER,
        )

    # Нижние карточки-выводы
    t_top = Inches(6.02)
    t_h = Inches(1.08)
    gap = Inches(0.22)
    n = len(takeaways)

    total_w = SW - Inches(1.16)
    t_width = int((total_w - gap * (n - 1)) / n)

    for i, (head, body, color) in enumerate(takeaways):
        left = int(card_left + i * (t_width + gap))

        add_card(
            slide,
            left,
            t_top,
            t_width,
            t_h,
            fill=CARD,
            line=color,
            radius=0.10,
        )

        add_accent(
            slide,
            left + Inches(0.18),
            t_top + Inches(0.16),
            Inches(0.55),
            Pt(3),
            color,
        )

        add_text(
            slide,
            left + Inches(0.18),
            t_top + Inches(0.28),
            t_width - Inches(0.36),
            Inches(0.32),
            head,
            size=13,
            bold=True,
            color=TEXT_LIGHT,
        )

        add_text(
            slide,
            left + Inches(0.18),
            t_top + Inches(0.60),
            t_width - Inches(0.36),
            Inches(0.42),
            body,
            size=11,
            color=TEXT_MUTED,
            line_spacing=1.05,
        )

    if notes:
        set_notes(slide, notes)

    return slide


def add_formula_slide(
    prs: Presentation,
    title: str,
    subtitle: str,
    formula_path: Path,
    cards: list[tuple[str, str, tuple[int, int, int]]],
    icon: Path | None = None,
    notes: str | None = None,
):
    slide = add_slide(prs)
    add_header(slide, title, subtitle, icon)

    card_left = Inches(0.75)
    card_top = Inches(1.72)
    card_width = SW - Inches(1.50)
    card_height = Inches(3.15)

    add_card(
        slide,
        card_left,
        card_top,
        card_width,
        card_height,
        fill=CARD,
        line=CARD_BORDER,
    )

    add_picture_fit(
        slide,
        formula_path,
        card_left + Inches(0.35),
        card_top + Inches(0.30),
        card_width - Inches(0.70),
        card_height - Inches(0.60),
    )

    # Мини-карточки объяснений
    top = Inches(5.25)
    height = Inches(1.55)
    gap = Inches(0.24)
    n = len(cards)

    total_w = SW - Inches(1.50)
    width = int((total_w - gap * (n - 1)) / n)

    for i, (head, body, color) in enumerate(cards):
        left = int(Inches(0.75) + i * (width + gap))

        add_card(
            slide,
            left,
            top,
            width,
            height,
            fill=CARD,
            line=color,
            radius=0.10,
        )

        add_accent(
            slide,
            left + Inches(0.20),
            top + Inches(0.18),
            Inches(0.60),
            Pt(3),
            color,
        )

        add_text(
            slide,
            left + Inches(0.20),
            top + Inches(0.32),
            width - Inches(0.40),
            Inches(0.35),
            head,
            size=15,
            bold=True,
            color=TEXT_LIGHT,
        )

        add_text(
            slide,
            left + Inches(0.20),
            top + Inches(0.70),
            width - Inches(0.40),
            Inches(0.70),
            body,
            size=12,
            color=TEXT_MUTED,
            line_spacing=1.10,
        )

    if notes:
        set_notes(slide, notes)

    return slide


def add_title_slide(prs: Presentation) -> None:
    slide = add_slide(prs)

    # Правая декоративная кривая
    add_picture_fit(
        slide,
        TITLE_CURVE,
        Inches(6.45),
        Inches(0.95),
        Inches(6.55),
        Inches(5.45),
    )

    # Акцентная линия
    add_accent(
        slide,
        Inches(0.78),
        Inches(1.25),
        Inches(2.00),
        Pt(6),
        ACCENT_CYAN,
    )

    # Заголовок
    add_text(
        slide,
        Inches(0.78),
        Inches(1.55),
        Inches(5.55),
        Inches(1.75),
        "Распределение Планка\nи закон смещения Вина",
        size=40,
        bold=True,
        color=TEXT_LIGHT,
        line_spacing=1.03,
    )

    # Подзаголовок
    add_text(
        slide,
        Inches(0.78),
        Inches(3.15),
        Inches(5.35),
        Inches(0.95),
        "Интерактивная демонстрация на Python: температура, длина волны, максимум спектра и автоматическая генерация презентации.",
        size=18,
        color=TEXT_MUTED,
        line_spacing=1.18,
    )

    # Чипы с иконками
    chip_data = [
        ("T", "температура", ACCENT_CYAN, ICON_T),
        ("λ", "длина волны", ACCENT_ORANGE, ICON_LAMBDA),
        ("b", "постоянная Вина", ACCENT_GREEN, ICON_B),
    ]

    chip_top = Inches(4.35)
    chip_h = Inches(1.05)
    chip_w = Inches(1.72)
    gap = Inches(0.18)

    for i, (sym, label, color, icon) in enumerate(chip_data):
        left = Inches(0.78) + i * (chip_w + gap)

        add_card(
            slide,
            left,
            chip_top,
            chip_w,
            chip_h,
            fill=CARD,
            line=color,
            radius=0.14,
        )

        add_picture_fit(
            slide,
            icon,
            left + Inches(0.14),
            chip_top + Inches(0.14),
            Inches(0.48),
            Inches(0.48),
        )

        add_text(
            slide,
            left + Inches(0.70),
            chip_top + Inches(0.18),
            Inches(0.90),
            Inches(0.32),
            sym,
            size=16,
            bold=True,
            color=color,
        )

        add_text(
            slide,
            left + Inches(0.18),
            chip_top + Inches(0.62),
            chip_w - Inches(0.36),
            Inches(0.32),
            label,
            size=11,
            color=TEXT_MUTED,
            align=PP_ALIGN.CENTER,
        )

    add_text(
        slide,
        Inches(0.78),
        Inches(6.65),
        Inches(7.50),
        Inches(0.35),
        "Python • NumPy • Matplotlib • python-pptx • Pillow",
        size=13,
        color=ACCENT_GREEN,
    )

    set_notes(
        slide,
        "Тема: тепловое излучение абсолютно чёрного тела. "
        "Показываем формулу Планка, закон смещения Вина и интерактивную демонстрацию на Python. "
        "Презентация тоже генерируется кодом.",
    )


# ----------------------------------------------------------------------
# Сборка презентации
# ----------------------------------------------------------------------

def build_presentation() -> None:
    prs = Presentation()
    prs.slide_width = SW
    prs.slide_height = SH

    # 1. Титульный
    add_title_slide(prs)

    # 2. Цель
    add_two_column_slide(
        prs,
        "Цель работы",
        "Что должно получиться в итоге",
        [
            "Показать зависимость спектральной плотности теплового излучения от длины волны и температуры.",
            "Продемонстрировать закон смещения Вина: при росте T максимум спектра уходит в коротковолновую область.",
            "Собрать интерактивное приложение с ползунками температуры и диапазона длин волн.",
            "Автоматически сгенерировать презентацию .pptx кодом на Python.",
        ],
        FLOWCHART,
        caption="Логика проекта: от физической формулы к готовой презентации",
        icon=ICON_FLOW,
        notes=(
            "Важно подчеркнуть, что это не просто набор графиков, а исследовательский инструмент. "
            "Пользователь меняет температуру и сразу видит изменение формы спектра и положения максимума."
        ),
    )

    # 3. Что моделируется
    add_two_column_slide(
        prs,
        "Что моделируется",
        "Физическая модель и единицы измерения",
        [
            "B_λ(T) — спектральная плотность излучения абсолютно чёрного тела по длине волны.",
            "Вход: длина волны в микрометрах, температура в кельвинах.",
            "Вывод: Вт/(м²·ср·мкм).",
            "λ_max вычисляется по закону Вина, а не ищется численно по сетке.",
            "Видимый диапазон 0.38–0.78 мкм помогает связать спектр с цветом источника.",
        ],
        MODEL_SCHEMA,
        caption="Схема: кривая Планка, видимый диапазон и положение максимума",
        icon=ICON_LAMBDA,
        notes=(
            "Закон Вина в форме λ_max*T=b относится именно к представлению по длине волны. "
            "Для представления по частоте максимум формально находится в другой точке."
        ),
    )

    # 4. Формула Планка
    add_formula_slide(
        prs,
        "Формула Планка",
        "Спектральная плотность излучения абсолютно чёрного тела",
        FORMULA_PLANCK,
        [
            (
                "Короткие λ",
                "Экспонента подавляет излучение, поэтому нет ультрафиолетовой катастрофы.",
                ACCENT_CYAN,
            ),
            (
                "Максимум",
                "Пик спектра существует и смещается при изменении температуры.",
                ACCENT_ORANGE,
            ),
            (
                "Длинные λ",
                "В длинноволновом пределе восстанавливается классическое поведение.",
                ACCENT_GREEN,
            ),
        ],
        icon=ICON_FORMULA,
        notes=(
            "Формула Планка решает проблему классической физики: на малых длинах волн "
            "множитель 1/(exp(hc/(λkT))-1) быстро стремится к нулю."
        ),
    )

    # 4.1. Формула Рэлея — Джинса
    add_formula_slide(
        prs,
        "Формула Рэлея — Джинса",
        "Длинноволновое классическое приближение для B_λ(T)",
        FORMULA_RAYLEIGH_JEANS,
        [
            (
                "Предел Планка",
                "Получается из формулы Планка при x = hc/(λk_BT) << 1, "
                "когда e^x - 1 ≈ x.",
                ACCENT_CYAN,
            ),
            (
                "Где работает",
                "Инфракрасный и радиодиапазон, большие длины волн, "
                "умеренные температуры.",
                ACCENT_GREEN,
            ),
            (
                "Главная проблема",
                "При λ -> 0 растёт как 1/λ^4 и даёт ультрафиолетовую катастрофу.",
                ACCENT_RED,
            ),
        ],
        icon=ICON_K,
        notes=(
            "Закон Рэлея — Джинса — классическое приближение. Он следует из идеи "
            "равномерного распределения энергии по модам излучения. "
            "В длинноволновой области он хорошо совпадает с формулой Планка, "
            "но на малых длинах волн предсказывает бесконечную плотность энергии. "
            "Это и есть ультрафиолетовая катастрофа."
        ),
    )

    # 4.2. Формула Вина
    add_formula_slide(
        prs,
        "Формула Вина",
        "Коротковолновое приближение для B_λ(T), не путать с законом смещения Вина",
        FORMULA_WIEN_APPROX,
        [
            (
                "Предел Планка",
                "Получается из формулы Планка при x = hc/(λk_BT) >> 1, "
                "когда e^x - 1 ≈ e^x.",
                ACCENT_YELLOW,
            ),
            (
                "Где работает",
                "Короткие волны, высокочастотная область, горячие излучатели.",
                ACCENT_PURPLE,
            ),
            (
                "Ограничение",
                "Не воспроизводит длинноволновый предел Рэлея — Джинса, "
                "поэтому не является универсальной формулой.",
                ACCENT_ORANGE,
            ),
        ],
        icon=ICON_H,
        notes=(
            "Важно различать два понятия. Закон смещения Вина говорит о положении максимума: "
            "λ_max T = b. А формула Вина — это приближённое выражение для самого спектра "
            "B_λ(T). Исторически формула Вина хорошо описывала коротковолновую ветвь "
            "теплового излучения, но не работала в длинноволновой области. "
            "Формула Планка обобщила её и дала правильный предел при малых x."
        ),
    )

    # 5. Константы
    add_two_column_slide(
        prs,
        "Константы и параметры",
        "Сколько значений используется в расчётах",
        [
            "Все внутренние расчёты выполняются в системе СИ.",
            "Постоянные h, c и k_B фиксированы в СИ с 2019 года.",
            "Постоянная Вина b получается из условия максимума B_λ.",
            "Уравнение для максимума: x = 5(1 - exp(-x)), x ≈ 4.965.",
            "Для удобства вывода длина волны переводится в микрометры.",
        ],
        CONSTANTS_DASHBOARD,
        caption="Физические постоянные и постоянная Вина",
        icon=ICON_H,
        notes=(
            "Можно сказать, что постоянная Вина не является независимой фундаментальной константой: "
            "она выражается через h, c, k_B и числовое решение трансцендентного уравнения."
        ),
    )

    # 6. Семейство кривых Планка
    add_wide_image_slide(
        prs,
        "Семейство кривых Планка",
        "Как меняется спектр при разных температурах",
        PLANCK_CURVES,
        "Чем выше температура, тем сильнее излучение и тем левее максимум",
        [
            (
                "Рост мощности",
                "Полная интенсивность излучения сильно растёт с температурой.",
                ACCENT_CYAN,
            ),
            (
                "Смещение пика",
                "Максимум смещается в сторону меньших длин волн.",
                ACCENT_ORANGE,
            ),
            (
                "Видимый свет",
                "Горячие источники начинают ярко излучать в видимом диапазоне.",
                ACCENT_YELLOW,
            ),
        ],
        icon=ICON_T,
        notes=(
            "На этом слайде хорошо видно два главных эффекта: рост высоты кривой и сдвиг максимума влево."
        ),
    )
        # 6.1. Приближения Вина и Рэлея-Джинса
    add_wide_image_slide(
        prs,
        "Приближения: Вин и Рэлей-Джинс",
        "Где классические формулы работают, а где приводят к ошибке",
        APPROXIMATIONS_PLOT,
        "Слева — абсолютные спектры, справа — отношение приближений к распределению Планка",
        [
            (
                "Вин",
                "Хорошо работает на коротких волнах, где квантовые эффекты подавляют излучение.",
                ACCENT_YELLOW,
            ),
            (
                "Рэлей-Джинс",
                "Хорошо работает на длинных волнах, но даёт ультрафиолетовую катастрофу.",
                ACCENT_GREEN,
            ),
            (
                "Планк",
                "Единая формула, корректная во всём диапазоне длин волн.",
                ACCENT_CYAN,
            ),
        ],
        icon=ICON_FORMULA,
        notes=(
            "Этот слайд показывает исторический контекст: "
            "до Планка существовали отдельные формулы Вина и Рэлея-Джинса. "
            "Каждая работала только в своём диапазоне. "
            "Формула Планка объединила оба предела и устранила ультрафиолетовую катастрофу."
        ),
    )
    # 7. Закон Вина
    add_formula_slide(
        prs,
        "Закон смещения Вина",
        "Связь температуры и положения максимума спектра",
        FORMULA_WIEN,
        [
            (
                "Обратная зависимость",
                "λ_max пропорционален 1/T: нагрев уменьшает длину волны максимума.",
                ACCENT_CYAN,
            ),
            (
                "Постоянная b",
                "Произведение λ_max*T постоянно для любого абсолютно чёрного тела.",
                ACCENT_GREEN,
            ),
            (
                "Практика",
                "По цвету или пику излучения можно оценивать температуру объекта.",
                ACCENT_ORANGE,
            ),
        ],
        icon=ICON_B,
        notes=(
            "Закон Вина изначально был эмпирическим, но затем естественно следует из формулы Планка."
        ),
    )

    # 8. Примеры λ_max
    add_wide_image_slide(
        prs,
        "Примеры λ_max",
        "Где находится максимум излучения у привычных объектов",
        EXAMPLES_CHART,
        "От Солнца и ламп до человеческого тела и реликтового излучения",
        [
            (
                "Солнце",
                "λ_max около 0.5 мкм — видимый диапазон.",
                ACCENT_CYAN,
            ),
            (
                "Лампа",
                "λ_max около 1 мкм — ближний инфракрасный.",
                ACCENT_YELLOW,
            ),
            (
                "Человек",
                "λ_max около 9–10 мкм — тепловой инфракрасный диапазон.",
                ACCENT_RED,
            ),
        ],
        icon=ICON_STAR,
        notes=(
            "Хороший пример для аудитории: почему нас видно в тепловизоре, но не видно глазом."
        ),
    )

    # 9. График закона Вина
    add_wide_image_slide(
        prs,
        "График закона Вина",
        "Лог-лог представление зависимости λ_max(T)",
        WIEN_PLOT,
        "В лог-лог координатах λ_max = b/T выглядит прямой с наклоном -1",
        [
            (
                "Широкий диапазон",
                "Логарифмическая шкала позволяет показать температуры от 100 до 20000 K.",
                ACCENT_CYAN,
            ),
            (
                "Наклон -1",
                "Это прямое следствие обратной пропорциональности.",
                ACCENT_GREEN,
            ),
            (
                "Видимое окно",
                "Жёлтая полоса показывает диапазон человеческого зрения.",
                ACCENT_YELLOW,
            ),
        ],
        icon=ICON_B,
        notes=(
            "Если нужно быстро оценить температуру по пику спектра, закон Вина — самый простой инструмент."
        ),
    )

    # 10. Интерактивная демонстрация
    add_wide_image_slide(
        prs,
        "Интерактивная демонстрация",
        "Как выглядит живое приложение",
        INTERACTIVE_SNAPSHOT,
        "Запустите interactive_demo.py и двигайте ползунки температуры и диапазона λ",
        [
            (
                "Ползунок T",
                "Меняете температуру — мгновенно обновляются оба графика.",
                ACCENT_CYAN,
            ),
            (
                "Ползунок λ",
                "Меняете верхнюю границу просмотра спектра.",
                ACCENT_ORANGE,
            ),
            (
                "Режимы",
                "Можно включать видимый диапазон и нормировку кривой.",
                ACCENT_GREEN,
            ),
        ],
        icon=ICON_PLAY,
        notes=(
            "Лучше всего показать эту часть вживую: открыть окно демонстрации и подвигать ползунок температуры."
        ),
    )

    # 11. Как запустить
    add_two_column_slide(
        prs,
        "Как запустить проект",
        "Минимальные команды",
        [
            "1. Установите зависимости: pip install -r requirements.txt",
            "2. Запустите демонстрацию: python interactive_demo.py",
            "3. Сгенерируйте презентацию: python generate_presentation.py",
            "4. Откройте файл Planck_Wien_presentation.pptx.",
            "Для интерактивной части нужно графическое окно Matplotlib.",
        ],
        TERMINAL_MOCKUP,
        caption="Пример запуска интерактивной демонстрации",
        icon=ICON_PLAY,
        notes=(
            "Проект самодостаточен: физическое ядро, демонстрация и генератор презентации разделены по файлам."
        ),
    )

    # 12. Выводы
    add_two_column_slide(
        prs,
        "Выводы",
        "Что показала работа",
        [
            "Формула Планка корректно описывает спектр теплового излучения без классических расходимостей.",
            "Закон Вина удобно связывает температуру и цвет/положение максимума излучения.",
            "Интерактивная модель делает зависимость B_λ(T, λ) наглядной.",
            "Презентация полностью генерируется кодом на Python.",
            "Проект легко расширять: закон Стефана—Больцмана, частотное представление, реальные спектры источников.",
        ],
        CHECKLIST,
        caption="Основные результаты проекта",
        icon=ICON_CHECK,
        notes=(
            "Главная идея: один Python-проект может одновременно быть учебной моделью, инструментом исследования и генератором отчёта."
        ),
    )

    # 13. Что вставить визуально
    add_two_column_slide(
        prs,
        "Рекомендации по визуалу",
        "Чем заменить сгенерированные диаграммы на реальные медиа",
        [
            "Титул: фото нагретой металлической детали, печи или абстрактный спектральный градиент.",
            "Примеры: реальное фото Солнца, лампы накаливания, тепловизорного снимка человека, карты реликтового излучения.",
            "Интерактив: ваш скриншот или короткий GIF/видео с движением ползунка.",
            "Запуск: QR-код на репозиторий или папку проекта.",
            "Источники: обложки книг/статей или скриншоты оригинальных работ Планка и Вина.",
        ],
        MEDIA_SUGGESTIONS,
        caption="Идеи для реальных изображений и медиа",
        icon=ICON_INFO,
        notes=(
            "Сгенерированные картинки хороши для автономности проекта, но для публичного выступления реальные фото сделают презентацию убедительнее."
        ),
    )

    prs.save(OUTPUT)

    print(f"Презентация сохранена: {OUTPUT}")
    print(f"Ассеты сохранены в: {ASSETS}")


def generate_assets() -> None:
    """
    Генерация всех картинок, иконок и фона.
    """
    make_background(BACKGROUND)

    make_title_curve(TITLE_CURVE)

    make_formula(
        r"$B_\lambda(T)=\frac{2hc^2}{\lambda^5}"
        r"\frac{1}{e^{hc/(\lambda k_B T)}-1}$",
        FORMULA_PLANCK,
        fontsize=46,
        figsize=(12.0, 2.3),
    )

    make_formula(
        r"$\lambda_{\max} T = b,\quad "
        r"b=2.897771955\times 10^{-3}\ \mathrm{m\,K}$",
        FORMULA_WIEN,
        fontsize=44,
        figsize=(12.0, 2.1),
    )
    make_formula(
        r"$B_\lambda^{\mathrm{RJ}}(T)=\frac{2 c k_B T}{\lambda^4}$",
        FORMULA_RAYLEIGH_JEANS,
        fontsize=46,
        figsize=(10.5, 2.0),
    )

    make_formula(
        r"$B_\lambda^{\mathrm{W}}(T)=\frac{2 h c^2}{\lambda^5} "
        r"e^{-\frac{h c}{\lambda k_B T}}$",
        FORMULA_WIEN_APPROX,
        fontsize=40,
        figsize=(13.0, 2.3),
    )

    make_planck_curves(PLANCK_CURVES)
    make_approximations_plot(APPROXIMATIONS_PLOT)
    make_wien_plot(WIEN_PLOT)
    make_examples_chart(EXAMPLES_CHART)
    make_interactive_snapshot(INTERACTIVE_SNAPSHOT)

    make_terminal_mockup(TERMINAL_MOCKUP)
    make_flowchart(FLOWCHART)
    make_constants_dashboard(CONSTANTS_DASHBOARD)
    make_model_schema(MODEL_SCHEMA)
    make_checklist(CHECKLIST)
    make_media_suggestions(MEDIA_SUGGESTIONS)

    # Иконки
    make_icon(ICON_T, "T", ACCENT_CYAN)
    make_icon(ICON_LAMBDA, "λ", ACCENT_ORANGE)
    make_icon(ICON_B, "b", ACCENT_GREEN)
    make_icon(ICON_H, "h", ACCENT_CYAN)
    make_icon(ICON_C, "c", ACCENT_GREEN)
    make_icon(ICON_K, "k", ACCENT_ORANGE)
    make_icon(ICON_FORMULA, "B", ACCENT_PURPLE)
    make_icon(ICON_FLOW, "→", ACCENT_CYAN)
    make_icon(ICON_PLAY, "▶", ACCENT_PURPLE)
    make_icon(ICON_CHECK, "✓", ACCENT_GREEN)
    make_icon(ICON_INFO, "i", ACCENT_YELLOW)
    make_icon(ICON_STAR, "★", ACCENT_YELLOW)
    


def main() -> None:
    generate_assets()
    build_presentation()


if __name__ == "__main__":
    main()