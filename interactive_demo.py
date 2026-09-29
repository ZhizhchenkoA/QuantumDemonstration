"""
Интерактивная демонстрация:
- распределение Планка;
- закон смещения Вина;
- приближение Вина;
- приближение Рэлея — Джинса.

Запуск:
    python interactive_demo.py
"""

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, CheckButtons

from planck_wien_core import (
    planck_spectral_radiance_per_micron,
    wien_peak_wavelength_micron,
    planck_peak_spectral_radiance_per_micron,
    wien_approximation_per_micron,
    rayleigh_jeans_approximation_per_micron,
)

# Шрифт с поддержкой кириллицы.
plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "axes.unicode_minus": False,
})

# Начальные параметры
T_INIT = 5778.0              # K, примерно Солнце
LAMBDA_UPPER_INIT = 5.0      # мкм
LAMBDA_LOWER = 0.02          # мкм

# Основное окно
fig, (ax_planck, ax_wien) = plt.subplots(1, 2, figsize=(13.8, 7.0))
fig.subplots_adjust(left=0.07, right=0.97, top=0.90, bottom=0.34)

# Оси для виджетов
ax_t = fig.add_axes([0.10, 0.20, 0.34, 0.03])
ax_l = fig.add_axes([0.55, 0.20, 0.34, 0.03])
ax_check = fig.add_axes([0.09, 0.04, 0.31, 0.12])

# Ползунки
slider_t = Slider(
    ax_t,
    "T, K",
    100.0,
    20000.0,
    valinit=T_INIT,
    valstep=10.0,
    color="crimson"
)

slider_l = Slider(
    ax_l,
    "λ верх, мкм",
    1.0,
    50.0,
    valinit=LAMBDA_UPPER_INIT,
    valstep=0.5,
    color="tab:blue"
)

# Чекбоксы
checks = CheckButtons(
    ax_check,
    ["Видимый", "Норм.", "Вин", "Рэлей-Джинс"],
    [True, False, False, False]
)

# Попытка уменьшить шрифт подписей чекбоксов, если они не влезают
try:
    for label in checks.labels:
        label.set_fontsize(9)
except Exception:
    pass

# Начальные данные
lam_um = np.linspace(LAMBDA_LOWER, LAMBDA_UPPER_INIT, 1200)
lam_m = lam_um * 1e-6

B = planck_spectral_radiance_per_micron(lam_m, T_INIT)
W = wien_approximation_per_micron(lam_m, T_INIT)
RJ = rayleigh_jeans_approximation_per_micron(lam_m, T_INIT)

B_plot = np.where(B > 0, B, np.nan)
W_plot = np.where(W > 0, W, np.nan)
RJ_plot = np.where(RJ > 0, RJ, np.nan)

# Основные линии на графике Планка
line_planck, = ax_planck.plot(
    lam_um,
    B_plot,
    lw=2.4,
    color="crimson",
    label="Планк"
)

line_wien, = ax_planck.plot(
    lam_um,
    np.full_like(lam_um, np.nan),
    lw=2.0,
    color="goldenrod",
    linestyle="--",
    label="Вин"
)

line_rj, = ax_planck.plot(
    lam_um,
    np.full_like(lam_um, np.nan),
    lw=2.0,
    color="tab:green",
    linestyle="-.",
    label="Рэлей-Джинс"
)

visible_band = ax_planck.axvspan(
    0.38,
    0.78,
    color="gold",
    alpha=0.18,
    label="видимый диапазон"
)

peak_x = float(wien_peak_wavelength_micron(T_INIT))
peak_y = float(planck_peak_spectral_radiance_per_micron(T_INIT))

peak_vline, = ax_planck.plot(
    [peak_x, peak_x],
    [0.0, 1.0],
    transform=ax_planck.get_xaxis_transform(),
    color="black",
    linestyle="--",
    linewidth=1.3
)

peak_dot, = ax_planck.plot(
    [peak_x],
    [peak_y],
    "o",
    color="black",
    markersize=6
)

ax_planck.set_xlabel("Длина волны λ, мкм")
ax_planck.set_ylabel("B_λ, Вт/(м²·ср·мкм)")
ax_planck.set_title(f"Распределение Планка, T = {T_INIT:.0f} K")
ax_planck.set_yscale("log")
ax_planck.set_xlim(LAMBDA_LOWER, LAMBDA_UPPER_INIT)
ax_planck.grid(True, which="both", linestyle=":", alpha=0.4)

# График закона Вина
T_range = np.logspace(np.log10(100), np.log10(20000), 300)
lam_range = wien_peak_wavelength_micron(T_range)

ax_wien.loglog(
    T_range,
    lam_range,
    lw=2.3,
    color="tab:blue",
    label=r"$\lambda_{max}=b/T$"
)

wien_dot, = ax_wien.plot(
    [T_INIT],
    [peak_x],
    "ro",
    markersize=7,
    label="текущая точка"
)

ax_wien.set_xlabel("Температура T, K")
ax_wien.set_ylabel("λ_max, мкм")
ax_wien.set_title("Закон смещения Вина")
ax_wien.grid(True, which="both", linestyle=":", alpha=0.4)
ax_wien.legend(loc="upper right", fontsize=9)

ax_wien.text(
    0.05,
    0.92,
    r"$b=2.898\times10^{-3}\ \mathrm{m\,K}$",
    transform=ax_wien.transAxes,
    fontsize=10,
    bbox=dict(facecolor="white", alpha=0.8, edgecolor="none")
)


def _concat_positive(*arrays):
    """
    Вспомогательная функция: собрать все положительные конечные значения
    из переданных массивов в один плоский массив.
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


def update(_event=None):
    """
    Обновление графиков при движении ползунков и переключении чекбоксов.
    """
    T = float(slider_t.val)
    lam_upper = float(slider_l.val)

    statuses = checks.get_status()
    show_visible = bool(statuses[0])
    normalize = bool(statuses[1])
    show_wien = bool(statuses[2])
    show_rj = bool(statuses[3])

    lam_um = np.linspace(LAMBDA_LOWER, lam_upper, 1200)
    lam_m = lam_um * 1e-6

    B = planck_spectral_radiance_per_micron(lam_m, T)
    W = wien_approximation_per_micron(lam_m, T)
    RJ = rayleigh_jeans_approximation_per_micron(lam_m, T)

    peak_x = float(wien_peak_wavelength_micron(T))
    peak_y = float(planck_peak_spectral_radiance_per_micron(T))

    peak_in_range = (LAMBDA_LOWER <= peak_x <= lam_upper)

    visible_band.set_visible(show_visible)

    if normalize:
        # Нормировка к максимуму планковской кривой.
        # Если максимум вне текущего диапазона, используем максимум по сетке.
        positive_B = B[B > 0]
        norm = peak_y if peak_y > 0.0 else (
            float(positive_B.max()) if positive_B.size else 0.0
        )

        if norm > 0.0:
            yB = B / norm
            yW = W / norm
            yRJ = RJ / norm
        else:
            yB = np.zeros_like(B)
            yW = np.zeros_like(W)
            yRJ = np.zeros_like(RJ)

        yB = np.where(np.isfinite(yB), yB, np.nan)
        yW = np.where(np.isfinite(yW), yW, np.nan)
        yRJ = np.where(np.isfinite(yRJ), yRJ, np.nan)

        ax_planck.set_yscale("linear")

        arrays = [yB]
        if show_wien:
            arrays.append(yW)
        if show_rj:
            arrays.append(yRJ)

        finite = _concat_positive(*arrays)
        fmax = float(finite.max()) if finite.size else 1.0

        # Ограничиваем сверху, чтобы расходимость Рэлея-Джинса
        # не делала график нечитаемым.
        ymax = min(50.0, max(1.08, fmax * 1.1))
        ax_planck.set_ylim(0.0, ymax)

        dot_y = 1.0 if (peak_in_range and norm > 0.0) else np.nan

    else:
        # Абсолютные значения в логарифмическом масштабе.
        yB = np.where(B > 0, B, np.nan)
        yW = np.where(W > 0, W, np.nan)
        yRJ = np.where(RJ > 0, RJ, np.nan)

        ax_planck.set_yscale("log")

        arrays = [yB]
        if show_wien:
            arrays.append(yW)
        if show_rj:
            arrays.append(yRJ)

        finite = _concat_positive(*arrays)

        if finite.size:
            ymin = float(finite.min())
            ymax = float(finite.max())
            ax_planck.set_ylim(max(ymin * 0.1, 1e-300), ymax * 10.0)

        dot_y = peak_y if peak_in_range else np.nan

    # Обновляем линию Планка
    line_planck.set_data(lam_um, yB)

    # Обновляем приближение Вина
    if show_wien:
        line_wien.set_data(lam_um, yW)
    else:
        line_wien.set_data(lam_um, np.full_like(lam_um, np.nan))
    line_wien.set_visible(show_wien)

    # Обновля приближение Рэлея — Джинса
    if show_rj:
        line_rj.set_data(lam_um, yRJ)
    else:
        line_rj.set_data(lam_um, np.full_like(lam_um, np.nan))
    line_rj.set_visible(show_rj)

    # Пик и вертикальная линия
    peak_vline.set_xdata([peak_x, peak_x])
    peak_vline.set_visible(peak_in_range)

    peak_dot.set_data([peak_x], [dot_y])
    peak_dot.set_visible(bool(peak_in_range and np.isfinite(dot_y)))

    ax_planck.set_xlim(LAMBDA_LOWER, lam_upper)

    # Заголовок и подпись оси Y
    extra = ""
    if show_wien and show_rj:
        extra = " + Вин + Рэлей-Джинс"
    elif show_wien:
        extra = " + Вин"
    elif show_rj:
        extra = " + Рэлей-Джинс"

    ax_planck.set_title(f"Распределение Планка, T = {T:.0f} K{extra}")

    if normalize:
        ax_planck.set_ylabel(r"$B_\lambda / B_{\lambda,\max}$")
    else:
        ax_planck.set_ylabel(r"$B_\lambda$, Вт/(м²·ср·мкм)")

    # Динамическая легенда: показываем только активные элементы
    handles = [line_planck]
    labels = ["Планк"]

    if show_wien:
        handles.append(line_wien)
        labels.append("Вин")

    if show_rj:
        handles.append(line_rj)
        labels.append("Рэлей-Джинс")

    if show_visible:
        handles.append(visible_band)
        labels.append("видимый диапазон")

    ax_planck.legend(
        handles=handles,
        labels=labels,
        loc="upper right",
        fontsize=9,
        framealpha=0.85
    )

    # Точка на графике закона Вина
    wien_dot.set_data([T], [peak_x])

    fig.canvas.draw_idle()


# Привязка событий
slider_t.on_changed(update)
slider_l.on_changed(update)
checks.on_clicked(lambda label: update())

# Первичная отрисовка
update()

plt.show()