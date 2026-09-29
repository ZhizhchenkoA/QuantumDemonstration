"""
Отдельная интерактивная демонстрация для длинных волн / радиообласти.

Сравниваются:
- распределение Планка B_lambda(T);
- приближение Рэлея - Джинса;
- приближение Вина для спектра.

Особенность демо:
- левый график: абсолютные значения B_lambda в радио/миллиметровом диапазоне;
- правый график: безразмерный параметр
      x = h c / (lambda k_B T)
  и отношения приближений к Планку в логарифмическом виде.

Диапазон по умолчанию:
    lambda от 0.1 мм до 10 м
то есть примерно от субмиллиметрового диапазона до радио.

Запуск:
    python radio_longwave_demo.py
"""

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, CheckButtons


# ----------------------------------------------------------------------
# Оформление
# ----------------------------------------------------------------------

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "axes.unicode_minus": False,
})


# ----------------------------------------------------------------------
# Физические постоянные, СИ
# ----------------------------------------------------------------------

H = 6.62607015e-34          # Дж·с
C = 299792458.0             # м/с
K_B = 1.380649e-23          # Дж/К

# h*c/k_B в метр-кельвинах
HC_OVER_K_M = H * C / K_B

# То же самое в миллиметр-кельвинах:
# x = HC_OVER_K_MM / (lambda_mm * T)
HC_OVER_K_MM = HC_OVER_K_M * 1.0e3

MM_TO_M = 1.0e-3


# ----------------------------------------------------------------------
# Начальные параметры демонстрации
# ----------------------------------------------------------------------

# Нижняя граница диапазона длин волн, мм.
# 0.1 мм = 100 мкм, уже близко к субмиллиметровому / дальнему ИК.
LAMBDA_LOWER_MM = 0.1

# Температура по умолчанию: реликтовое излучение.
# Оно интересно именно в радио/мс диапазоне.
T_DEFAULT = 2.725

LOG_T_DEFAULT = float(np.log10(T_DEFAULT))

# Верхняя граница по умолчанию: 10^4 мм = 10 м.
LOG_LAMBDA_UPPER_DEFAULT = 4.0

N_POINTS = 1600


# ----------------------------------------------------------------------
# Формулы
# ----------------------------------------------------------------------

def planck_b_lambda_per_m(
    wavelength_m,
    temperature_k
):
    """
    Распределение Планка по длине волны:

        B_lambda(T) = 2 h c^2 / lambda^5 * 1 / (exp(h c / (lambda k_B T)) - 1)

    Единица результата:
        Вт / (м^2 · ср · м)
    """
    lam = np.asarray(wavelength_m, dtype=float)
    T = float(temperature_k)

    out = np.zeros(lam.shape, dtype=float)

    if T <= 0.0:
        return out

    mask = np.isfinite(lam) & (lam > 0.0)
    if not np.any(mask):
        return out

    x = H * C / (lam[mask] * K_B * T)

    with np.errstate(over="ignore", divide="ignore", invalid="ignore"):
        denom = np.expm1(x)
        vals = (2.0 * H * C * C) / (lam[mask] ** 5) / denom

    vals = np.where(np.isfinite(vals) & (vals > 0.0), vals, 0.0)
    out[mask] = vals

    return out


def wien_b_lambda_per_m(
    wavelength_m,
    temperature_k
):
    """
    Приближение Вина для коротких волн / высоких частот:

        B_lambda^W(T) = 2 h c^2 / lambda^5 * exp(-h c / (lambda k_B T))

    Единица результата:
        Вт / (м^2 · ср · м)

    В длинноволновой / радиообласти эта формула неприменима
    и сильно занижает излучение по сравнению с Планком.
    """
    lam = np.asarray(wavelength_m, dtype=float)
    T = float(temperature_k)

    out = np.zeros(lam.shape, dtype=float)

    if T <= 0.0:
        return out

    mask = np.isfinite(lam) & (lam > 0.0)
    if not np.any(mask):
        return out

    x = H * C / (lam[mask] * K_B * T)

    with np.errstate(over="ignore", divide="ignore", invalid="ignore"):
        vals = (2.0 * H * C * C) / (lam[mask] ** 5) * np.exp(-x)

    vals = np.where(np.isfinite(vals) & (vals > 0.0), vals, 0.0)
    out[mask] = vals

    return out


def rayleigh_jeans_b_lambda_per_m(
    wavelength_m,
    temperature_k
):
    """
    Приближение Рэлея - Джинса для длинных волн / низких частот:

        B_lambda^RJ(T) = 2 c k_B T / lambda^4

    Единица результата:
        Вт / (м^2 · ср · м)

    В радиообласти при x = h c / (lambda k_B T) << 1
    эта формула очень хорошо совпадает с Планком.
    """
    lam = np.asarray(wavelength_m, dtype=float)
    T = float(temperature_k)

    out = np.zeros(lam.shape, dtype=float)

    if T <= 0.0:
        return out

    mask = np.isfinite(lam) & (lam > 0.0)
    if not np.any(mask):
        return out

    with np.errstate(over="ignore", divide="ignore", invalid="ignore"):
        vals = (2.0 * C * K_B * T) / (lam[mask] ** 4)

    vals = np.where(np.isfinite(vals) & (vals > 0.0), vals, 0.0)
    out[mask] = vals

    return out


def safe_log10(values):
    """
    Логарифм по основанию 10 только для положительных конечных значений.
    Остальное заменяется на NaN.
    """
    arr = np.asarray(values, dtype=float)
    out = np.full(arr.shape, np.nan, dtype=float)

    mask = np.isfinite(arr) & (arr > 0.0)
    out[mask] = np.log10(arr[mask])

    return out


def concat_positive(*arrays):
    """
    Вспомогательная функция для автоматического выбора пределов оси Y.
    """
    chunks = []

    for arr in arrays:
        if arr is None:
            continue

        arr = np.asarray(arr, dtype=float)
        mask = np.isfinite(arr) & (arr > 0.0)

        if np.any(mask):
            chunks.append(arr[mask])

    if not chunks:
        return np.empty(0, dtype=float)

    return np.concatenate(chunks)


# ----------------------------------------------------------------------
# Окно демонстрации
# ----------------------------------------------------------------------

fig, (ax_abs, ax_rel) = plt.subplots(1, 2, figsize=(14.6, 7.4))
fig.subplots_adjust(left=0.07, right=0.97, top=0.89, bottom=0.35)

# Оси для виджетов
ax_t = fig.add_axes([0.10, 0.23, 0.34, 0.03])
ax_l = fig.add_axes([0.55, 0.23, 0.34, 0.03])
ax_check = fig.add_axes([0.10, 0.05, 0.38, 0.13])

# Ползунок температуры в логарифмическом виде:
# T = 10^value, K
slider_t = Slider(
    ax_t,
    "log10 T, K",
    0.0,
    4.30103,              # примерно 20000 K
    valinit=LOG_T_DEFAULT,
    valstep=0.001,
    valfmt="%.3f",
    color="crimson"
)

# Ползунок верхней границы длины волны в логарифмическом виде:
# lambda_upper = 10^value, мм
slider_l = Slider(
    ax_l,
    "log10 λ верх, мм",
    -0.7,                 # примерно 0.2 мм
    5.0,                  # 100000 мм = 100 м
    valinit=LOG_LAMBDA_UPPER_DEFAULT,
    valstep=0.01,
    valfmt="%.2f",
    color="tab:blue"
)

# Чекбоксы
checks = CheckButtons(
    ax_check,
    ["Планк", "Рэлей-Джинс", "Вин", "Границы зон"],
    [True, True, True, True]
)

try:
    for label in checks.labels:
        label.set_fontsize(9)
except Exception:
    pass


# ----------------------------------------------------------------------
# Начальные данные
# ----------------------------------------------------------------------

T_init = 10.0 ** slider_t.val
lambda_upper_init_mm = 10.0 ** slider_l.val

lam_mm_init = np.logspace(
    np.log10(LAMBDA_LOWER_MM),
    np.log10(lambda_upper_init_mm),
    N_POINTS
)
lam_m_init = lam_mm_init * MM_TO_M

B_init = planck_b_lambda_per_m(lam_m_init, T_init) * MM_TO_M
RJ_init = rayleigh_jeans_b_lambda_per_m(lam_m_init, T_init) * MM_TO_M
W_init = wien_b_lambda_per_m(lam_m_init, T_init) * MM_TO_M

x_init = HC_OVER_K_MM / (lam_mm_init * T_init)

with np.errstate(divide="ignore", invalid="ignore"):
    ratio_rj_init = np.where(B_init > 0.0, RJ_init / B_init, np.nan)
    ratio_w_init = np.where(B_init > 0.0, W_init / B_init, np.nan)

log_x_init = safe_log10(x_init)
log_ratio_rj_init = safe_log10(ratio_rj_init)
log_ratio_w_init = safe_log10(ratio_w_init)


# ----------------------------------------------------------------------
# Левый график: абсолютные значения B_lambda
# ----------------------------------------------------------------------

line_planck, = ax_abs.plot(
    lam_mm_init,
    np.where(B_init > 0.0, B_init, np.nan),
    lw=2.5,
    color="crimson",
    label="Планк"
)

line_rj, = ax_abs.plot(
    lam_mm_init,
    np.where(RJ_init > 0.0, RJ_init, np.nan),
    lw=2.1,
    color="tab:green",
    linestyle="--",
    label="Рэлей-Джинс"
)

line_wien, = ax_abs.plot(
    lam_mm_init,
    np.where(W_init > 0.0, W_init, np.nan),
    lw=2.1,
    color="goldenrod",
    linestyle="-.",
    label="Вин"
)

# Вертикальные границы зон применимости
bound_rj_abs, = ax_abs.plot(
    [np.nan, np.nan],
    [0.0, 1.0],
    transform=ax_abs.get_xaxis_transform(),
    color="tab:green",
    linestyle=":",
    linewidth=1.5
)

bound_wien_abs, = ax_abs.plot(
    [np.nan, np.nan],
    [0.0, 1.0],
    transform=ax_abs.get_xaxis_transform(),
    color="goldenrod",
    linestyle=":",
    linewidth=1.5
)

ax_abs.set_xscale("log")
ax_abs.set_yscale("log")

ax_abs.set_xlabel("Длина волны λ, мм")
ax_abs.set_ylabel(r"$B_\lambda$, Вт/(м²·ср·мм)")
ax_abs.set_title("Планк / Рэлей-Джинс / Вин в длинноволновой области")
ax_abs.grid(True, which="both", linestyle=":", alpha=0.4)
ax_abs.set_xlim(LAMBDA_LOWER_MM, lambda_upper_init_mm)

info_abs = ax_abs.text(
    0.02,
    0.95,
    "",
    transform=ax_abs.transAxes,
    fontsize=9,
    verticalalignment="top",
    bbox=dict(facecolor="white", alpha=0.78, edgecolor="none")
)


# ----------------------------------------------------------------------
# Правый график: логарифмы безразмерных величин
# ----------------------------------------------------------------------

line_log_x, = ax_rel.plot(
    lam_mm_init,
    log_x_init,
    lw=2.2,
    color="mediumpurple",
    label=r"$\log_{10} x,\ x=\frac{hc}{\lambda k_B T}$"
)

line_log_rj, = ax_rel.plot(
    lam_mm_init,
    log_ratio_rj_init,
    lw=2.1,
    color="tab:green",
    linestyle="--",
    label=r"$\log_{10}(B^{RJ}_\lambda / B_\lambda)$"
)

line_log_wien, = ax_rel.plot(
    lam_mm_init,
    log_ratio_w_init,
    lw=2.1,
    color="goldenrod",
    linestyle="-.",
    label=r"$\log_{10}(B^{W}_\lambda / B_\lambda)$"
)

ax_rel.axhline(
    0.0,
    color="black",
    linestyle=":",
    linewidth=1.3
)

bound_rj_rel, = ax_rel.plot(
    [np.nan, np.nan],
    [0.0, 1.0],
    transform=ax_rel.get_xaxis_transform(),
    color="tab:green",
    linestyle=":",
    linewidth=1.5
)

bound_wien_rel, = ax_rel.plot(
    [np.nan, np.nan],
    [0.0, 1.0],
    transform=ax_rel.get_xaxis_transform(),
    color="goldenrod",
    linestyle=":",
    linewidth=1.5
)

ax_rel.set_xscale("log")
ax_rel.set_xlabel("Длина волны λ, мм")
ax_rel.set_ylabel(r"$\log_{10}$ величины")
ax_rel.set_title("Параметр x и отношения приближений к Планку")
ax_rel.grid(True, which="both", linestyle=":", alpha=0.4)
ax_rel.set_ylim(-8.0, 8.0)
ax_rel.set_xlim(LAMBDA_LOWER_MM, lambda_upper_init_mm)
ax_rel.legend(loc="upper right", fontsize=8, framealpha=0.85)

info_rel = ax_rel.text(
    0.02,
    0.05,
    "",
    transform=ax_rel.transAxes,
    fontsize=8,
    verticalalignment="bottom",
    bbox=dict(facecolor="white", alpha=0.78, edgecolor="none")
)


# ----------------------------------------------------------------------
# Функция обновления
# ----------------------------------------------------------------------

def update(_event=None):
    """
    Пересчёт и обновление всех графиков.
    """
    T = 10.0 ** slider_t.val
    lambda_upper_mm = 10.0 ** slider_l.val

    if lambda_upper_mm <= LAMBDA_LOWER_MM:
        lambda_upper_mm = LAMBDA_LOWER_MM * 1.01

    lam_mm = np.logspace(
        np.log10(LAMBDA_LOWER_MM),
        np.log10(lambda_upper_mm),
        N_POINTS
    )
    lam_m = lam_mm * MM_TO_M

    B = planck_b_lambda_per_m(lam_m, T) * MM_TO_M
    RJ = rayleigh_jeans_b_lambda_per_m(lam_m, T) * MM_TO_M
    W = wien_b_lambda_per_m(lam_m, T) * MM_TO_M

    x = HC_OVER_K_MM / (lam_mm * T)

    with np.errstate(divide="ignore", invalid="ignore"):
        ratio_rj = np.where(B > 0.0, RJ / B, np.nan)
        ratio_w = np.where(B > 0.0, W / B, np.nan)

    log_x = safe_log10(x)
    log_ratio_rj = safe_log10(ratio_rj)
    log_ratio_w = safe_log10(ratio_w)

    statuses = checks.get_status()
    show_planck = bool(statuses[0])
    show_rj = bool(statuses[1])
    show_wien = bool(statuses[2])
    show_bounds = bool(statuses[3])

    # --------------------------------------------------------------
    # Левый график
    # --------------------------------------------------------------

    y_planck = np.where(show_planck & (B > 0.0), B, np.nan)
    y_rj = np.where(show_rj & (RJ > 0.0), RJ, np.nan)
    y_wien = np.where(show_wien & (W > 0.0), W, np.nan)

    line_planck.set_data(lam_mm, y_planck)
    line_planck.set_visible(show_planck)

    line_rj.set_data(lam_mm, y_rj)
    line_rj.set_visible(show_rj)

    line_wien.set_data(lam_mm, y_wien)
    line_wien.set_visible(show_wien)

    visible_arrays = []
    if show_planck:
        visible_arrays.append(B)
    if show_rj:
        visible_arrays.append(RJ)
    if show_wien:
        visible_arrays.append(W)

    finite = concat_positive(*visible_arrays)

    if finite.size:
        ymin = float(finite.min())
        ymax = float(finite.max())
        ax_abs.set_ylim(max(ymin * 0.1, 1e-300), ymax * 10.0)
    else:
        ax_abs.set_ylim(1e-30, 1e10)

    ax_abs.set_xlim(LAMBDA_LOWER_MM, lambda_upper_mm)

    # Границы зон применимости:
    #
    #   x = 0.1  -> начало области, где Рэлей-Джинс уже хорош
    #   x = 10   -> начало области, где Вин уже хорош
    #
    rj_boundary_mm = HC_OVER_K_MM / (0.1 * T)
    wien_boundary_mm = HC_OVER_K_MM / (10.0 * T)

    for line, xb in (
        (bound_rj_abs, rj_boundary_mm),
        (bound_wien_abs, wien_boundary_mm),
        (bound_rj_rel, rj_boundary_mm),
        (bound_wien_rel, wien_boundary_mm),
    ):
        if show_bounds and (LAMBDA_LOWER_MM < xb < lambda_upper_mm):
            line.set_xdata([xb, xb])
            line.set_visible(True)
        else:
            line.set_visible(False)

    # Динамическая легенда левого графика
    legend = ax_abs.get_legend()
    if legend is not None:
        legend.remove()

    handles = []
    labels = []

    if show_planck:
        handles.append(line_planck)
        labels.append("Планк")

    if show_rj:
        handles.append(line_rj)
        labels.append("Рэлей-Джинс")

    if show_wien:
        handles.append(line_wien)
        labels.append("Вин")

    if handles:
        ax_abs.legend(
            handles=handles,
            labels=labels,
            loc="upper right",
            fontsize=9,
            framealpha=0.85
        )

    # --------------------------------------------------------------
    # Правый график
    # --------------------------------------------------------------

    line_log_x.set_data(lam_mm, log_x)

    line_log_rj.set_data(
        lam_mm,
        np.where(show_rj, log_ratio_rj, np.nan)
    )
    line_log_rj.set_visible(show_rj)

    line_log_wien.set_data(
        lam_mm,
        np.where(show_wien, log_ratio_w, np.nan)
    )
    line_log_wien.set_visible(show_wien)

    ax_rel.set_xlim(LAMBDA_LOWER_MM, lambda_upper_mm)

    # --------------------------------------------------------------
    # Подписи и информация
    # --------------------------------------------------------------

    nu_max_GHz = C / (LAMBDA_LOWER_MM * MM_TO_M) / 1.0e9
    nu_min_GHz = C / (lambda_upper_mm * MM_TO_M) / 1.0e9

    x_lower = HC_OVER_K_MM / (LAMBDA_LOWER_MM * T)
    x_upper = HC_OVER_K_MM / (lambda_upper_mm * T)

    ax_abs.set_title(
        f"Длинноволновая область, T = {T:.4g} K"
    )

    ax_rel.set_title(
        f"x = hc/(λkT), λ = {LAMBDA_LOWER_MM:g}–{lambda_upper_mm:.4g} мм"
    )

    info_abs.set_text(
        f"T = {T:.4g} K\n"
        f"λ = {LAMBDA_LOWER_MM:g}–{lambda_upper_mm:.4g} мм\n"
        f"ν ≈ {nu_min_GHz:.3g}–{nu_max_GHz:.3g} ГГц\n"
        f"x(λ_min) = {x_lower:.3g}\n"
        f"x(λ_max) = {x_upper:.3g}"
    )

    info_rel.set_text(
        "x << 1: работает Рэлей-Джинс\n"
        "x >> 1: работает Вин\n"
        "Зелёная пунктирная линия: x = 0.1\n"
        "Оранжевая пунктирная линия: x = 10"
    )

    fig.canvas.draw_idle()


# ----------------------------------------------------------------------
# Привязка событий
# ----------------------------------------------------------------------

slider_t.on_changed(update)
slider_l.on_changed(update)
checks.on_clicked(lambda label: update())

# Первичная отрисовка
update()

plt.show()