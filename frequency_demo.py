"""
Интерактивная демонстрация распределения Планка по частоте.

Графики:
- левый: B_nu(T), спектральная плотность излучения по частоте;
- правый: закон смещения Вина для частоты nu_max(T).

Дополнительно можно включать:
- видимый диапазон частот;
- нормировку к максимуму;
- приближение Вина для высоких частот;
- приближение Рэлея — Джинса для низких частот.

Важно:
    Максимум B_nu(T) по частоте НЕ равен c / lambda_max,
    где lambda_max — максимум представления B_lambda(T).

Запуск:
    python frequency_demo.py
"""

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, CheckButtons


# ----------------------------------------------------------------------
# Настройки шрифтов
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


# ----------------------------------------------------------------------
# Константа для максимума распределения Планка по частоте
# ----------------------------------------------------------------------

# Условие максимума B_nu:
#
#   x = 3 * (1 - exp(-x)),
#
# где x = h nu / (k_B T).
#
# Численный корень:
NU_PEAK_X = 2.821439372122078

# Тогда:
#
#   nu_max = (NU_PEAK_X * k_B / h) * T
#
WIEN_NU_B = NU_PEAK_X * K_B / H     # Гц/К

# Знаменатель в максимуме: exp(x) - 1
PLANCK_NU_PEAK_DENOM = np.expm1(NU_PEAK_X)


# ----------------------------------------------------------------------
# Начальные параметры демонстрации
# ----------------------------------------------------------------------

T_INIT = 5778.0                 # K, примерно Солнце

FREQ_LOWER_THZ = 0.1            # нижняя граница частоты, ТГц
FREQ_UPPER_INIT_THZ = 1000.0    # начальная верхняя граница, ТГц

# Видимый диапазон в частоте:
#
#   nu = c / lambda
#
# Для lambda = 0.78 мкм -> нижняя граница видимого по частоте.
# Для lambda = 0.38 мкм -> верхняя граница видимого по частоте.
#
VISIBLE_LOW_THZ = C / (0.78e-6) * 1e-12
VISIBLE_HIGH_THZ = C / (0.38e-6) * 1e-12


# ----------------------------------------------------------------------
# Формулы
# ----------------------------------------------------------------------

def planck_spectral_radiance_per_hz(
    frequency_hz: np.ndarray | float,
    temperature_k: float
) -> np.ndarray:
    """
    Распределение Планка по частоте:

        B_nu(T) = 2 h nu^3 / c^2 * 1 / (exp(h nu / (k_B T)) - 1)

    Единица результата:
        Вт / (м^2 · ср · Гц)

    Параметры
    ----------
    frequency_hz : float или ndarray
        Частота в герцах.
    temperature_k : float
        Температура в кельвинах.

    Возвращает
    ----------
    ndarray
        Значения B_nu.
    """
    nu = np.asarray(frequency_hz, dtype=float)
    T = float(temperature_k)

    out = np.zeros(nu.shape, dtype=float)

    if T <= 0.0:
        return out

    mask = np.isfinite(nu) & (nu > 0.0)
    if not np.any(mask):
        return out

    x = H * nu[mask] / (K_B * T)

    with np.errstate(over="ignore", divide="ignore", invalid="ignore"):
        denom = np.expm1(x)
        vals = (2.0 * H * nu[mask] ** 3) / (C * C) / denom

    vals = np.where(np.isfinite(vals) & (vals > 0.0), vals, 0.0)
    out[mask] = vals

    return out


def planck_spectral_radiance_per_thz(
    frequency_hz: np.ndarray | float,
    temperature_k: float
) -> np.ndarray:
    """
    То же, но в удобных единицах:

        Вт / (м^2 · ср · ТГц)

    Перевод:
        B_[Вт/(м^2·ср·ТГц)] = B_[Вт/(м^2·ср·Гц)] * 1e12
    """
    return planck_spectral_radiance_per_hz(frequency_hz, temperature_k) * 1e12


def wien_approximation_per_hz(
    frequency_hz: np.ndarray | float,
    temperature_k: float
) -> np.ndarray:
    """
    Приближение Вина для высоких частот:

        B_nu^W(T) = 2 h nu^3 / c^2 * exp(-h nu / (k_B T))

    Применимо при:

        x = h nu / (k_B T) >> 1

    Единица результата:
        Вт / (м^2 · ср · Гц)
    """
    nu = np.asarray(frequency_hz, dtype=float)
    T = float(temperature_k)

    out = np.zeros(nu.shape, dtype=float)

    if T <= 0.0:
        return out

    mask = np.isfinite(nu) & (nu > 0.0)
    if not np.any(mask):
        return out

    x = H * nu[mask] / (K_B * T)

    with np.errstate(over="ignore", divide="ignore", invalid="ignore"):
        vals = (2.0 * H * nu[mask] ** 3) / (C * C) * np.exp(-x)

    vals = np.where(np.isfinite(vals) & (vals > 0.0), vals, 0.0)
    out[mask] = vals

    return out


def wien_approximation_per_thz(
    frequency_hz: np.ndarray | float,
    temperature_k: float
) -> np.ndarray:
    """
    Приближение Вина в единицах Вт/(м^2·ср·ТГц).
    """
    return wien_approximation_per_hz(frequency_hz, temperature_k) * 1e12


def rayleigh_jeans_approximation_per_hz(
    frequency_hz: np.ndarray | float,
    temperature_k: float
) -> np.ndarray:
    """
    Приближение Рэлея — Джинса для низких частот:

        B_nu^RJ(T) = 2 nu^2 k_B T / c^2

    Применимо при:

        x = h nu / (k_B T) << 1

    Единица результата:
        Вт / (м^2 · ср · Гц)
    """
    nu = np.asarray(frequency_hz, dtype=float)
    T = float(temperature_k)

    out = np.zeros(nu.shape, dtype=float)

    if T <= 0.0:
        return out

    mask = np.isfinite(nu) & (nu > 0.0)
    if not np.any(mask):
        return out

    with np.errstate(over="ignore", divide="ignore", invalid="ignore"):
        vals = (2.0 * nu[mask] ** 2 * K_B * T) / (C * C)

    vals = np.where(np.isfinite(vals) & (vals > 0.0), vals, 0.0)
    out[mask] = vals

    return out


def rayleigh_jeans_approximation_per_thz(
    frequency_hz: np.ndarray | float,
    temperature_k: float
) -> np.ndarray:
    """
    Приближение Рэлея — Джинса в единицах Вт/(м^2·ср·ТГц).
    """
    return rayleigh_jeans_approximation_per_hz(frequency_hz, temperature_k) * 1e12


def wien_frequency_peak_hz(temperature_k: np.ndarray | float) -> np.ndarray:
    """
    Закон смещения Вина для частотного представления:

        nu_max = (NU_PEAK_X * k_B / h) * T

    Возвращает nu_max в Гц.
    """
    T = np.asarray(temperature_k, dtype=float)

    with np.errstate(divide="ignore", invalid="ignore"):
        nu = WIEN_NU_B * T

    return np.where(T > 0.0, nu, np.nan)


def wien_frequency_peak_thz(temperature_k: np.ndarray | float) -> np.ndarray:
    """
    nu_max в ТГц.
    """
    return wien_frequency_peak_hz(temperature_k) * 1e-12


def planck_peak_spectral_radiance_per_thz(temperature_k: float) -> float:
    """
    Значение B_nu(T) в максимуме частотного распределения Планка.

    Единица:
        Вт / (м^2 · ср · ТГц)
    """
    T = float(temperature_k)

    if T <= 0.0:
        return 0.0

    nu_max_hz = float(WIEN_NU_B * T)

    value_per_hz = (
        (2.0 * H * nu_max_hz ** 3)
        / (C * C)
        / PLANCK_NU_PEAK_DENOM
    )

    return float(value_per_hz * 1e12)


# ----------------------------------------------------------------------
# Вспомогательная функция
# ----------------------------------------------------------------------

def _concat_positive(*arrays):
    """
    Собирает все положительные конечные значения из массивов в один flat array.
    Используется для автоматического выбора пределов оси Y.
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
# Основная демонстрация
# ----------------------------------------------------------------------

def main() -> None:
    fig, (ax_planck, ax_nu_wien) = plt.subplots(1, 2, figsize=(13.8, 7.0))
    fig.subplots_adjust(left=0.07, right=0.97, top=0.90, bottom=0.36)

    # Оси для виджетов
    ax_t = fig.add_axes([0.10, 0.24, 0.34, 0.03])
    ax_f = fig.add_axes([0.55, 0.24, 0.34, 0.03])
    ax_check = fig.add_axes([0.09, 0.05, 0.31, 0.15])

    # Ползунок температуры
    slider_t = Slider(
        ax_t,
        "T, K",
        100.0,
        20000.0,
        valinit=T_INIT,
        valstep=10.0,
        color="crimson"
    )

    # Ползунок верхней границы частоты
    slider_f = Slider(
        ax_f,
        "ν верх, ТГц",
        10.0,
        5000.0,
        valinit=FREQ_UPPER_INIT_THZ,
        valstep=10.0,
        color="tab:blue"
    )

    # Чекбоксы
    checks = CheckButtons(
        ax_check,
        ["Видимый", "Норм.", "Вин", "Рэлей-Джинс"],
        [True, False, False, False]
    )

    try:
        for label in checks.labels:
            label.set_fontsize(9)
    except Exception:
        pass

    # ------------------------------------------------------------------
    # Начальные данные
    # ------------------------------------------------------------------

    freq_thz = np.logspace(
        np.log10(FREQ_LOWER_THZ),
        np.log10(FREQ_UPPER_INIT_THZ),
        1400
    )
    freq_hz = freq_thz * 1e12

    B = planck_spectral_radiance_per_thz(freq_hz, T_INIT)
    W = wien_approximation_per_thz(freq_hz, T_INIT)
    RJ = rayleigh_jeans_approximation_per_thz(freq_hz, T_INIT)

    B_plot = np.where(B > 0, B, np.nan)
    W_plot = np.where(W > 0, W, np.nan)
    RJ_plot = np.where(RJ > 0, RJ, np.nan)

    # ------------------------------------------------------------------
    # Левый график: распределение Планка по частоте
    # ------------------------------------------------------------------

    line_planck, = ax_planck.plot(
        freq_thz,
        B_plot,
        lw=2.4,
        color="crimson",
        label="Планк"
    )

    line_wien, = ax_planck.plot(
        freq_thz,
        np.full_like(freq_thz, np.nan),
        lw=2.0,
        color="goldenrod",
        linestyle="--",
        label="Вин"
    )

    line_rj, = ax_planck.plot(
        freq_thz,
        np.full_like(freq_thz, np.nan),
        lw=2.0,
        color="tab:green",
        linestyle="-.",
        label="Рэлей-Джинс"
    )

    visible_band = ax_planck.axvspan(
        VISIBLE_LOW_THZ,
        VISIBLE_HIGH_THZ,
        color="gold",
        alpha=0.18,
        label="видимый диапазон"
    )

    peak_thz = float(wien_frequency_peak_thz(T_INIT))
    peak_y = float(planck_peak_spectral_radiance_per_thz(T_INIT))

    peak_vline, = ax_planck.plot(
        [peak_thz, peak_thz],
        [0.0, 1.0],
        transform=ax_planck.get_xaxis_transform(),
        color="black",
        linestyle="--",
        linewidth=1.3
    )

    peak_dot, = ax_planck.plot(
        [peak_thz],
        [peak_y],
        "o",
        color="black",
        markersize=6
    )

    ax_planck.set_xlabel("Частота ν, ТГц")
    ax_planck.set_ylabel(r"$B_\nu$, Вт/(м²·ср·ТГц)")
    ax_planck.set_title(
        f"Распределение Планка по частоте, T = {T_INIT:.0f} K"
    )

    ax_planck.set_xscale("log")
    ax_planck.set_yscale("log")
    ax_planck.set_xlim(FREQ_LOWER_THZ, FREQ_UPPER_INIT_THZ)
    ax_planck.grid(True, which="both", linestyle=":", alpha=0.4)

    # ------------------------------------------------------------------
    # Правый график: закон смещения Вина для частоты
    # ------------------------------------------------------------------

    T_range = np.logspace(np.log10(100), np.log10(20000), 300)
    nu_range_thz = wien_frequency_peak_thz(T_range)

    ax_nu_wien.loglog(
        T_range,
        nu_range_thz,
        lw=2.3,
        color="tab:blue",
        label=r"$\nu_{\max}=\alpha k_B T/h$"
    )

    ax_nu_wien.axhspan(
        VISIBLE_LOW_THZ,
        VISIBLE_HIGH_THZ,
        color="gold",
        alpha=0.15,
        label="видимый диапазон"
    )

    wien_dot, = ax_nu_wien.plot(
        [T_INIT],
        [peak_thz],
        "ro",
        markersize=7,
        label="текущая точка"
    )

    ax_nu_wien.set_xlabel("Температура T, K")
    ax_nu_wien.set_ylabel(r"$\nu_{\max}$, ТГц")
    ax_nu_wien.set_title("Закон смещения Вина для частоты")
    ax_nu_wien.grid(True, which="both", linestyle=":", alpha=0.4)
    ax_nu_wien.legend(loc="upper right", fontsize=9)

    ax_nu_wien.text(
        0.05,
        0.92,
        rf"$\alpha\simeq {NU_PEAK_X:.3f}$"
        + "\n"
        + r"$\nu_{\max}\neq c/\lambda_{\max}(B_\lambda)$",
        transform=ax_nu_wien.transAxes,
        fontsize=9,
        bbox=dict(facecolor="white", alpha=0.85, edgecolor="none")
    )

    # ------------------------------------------------------------------
    # Функция обновления
    # ------------------------------------------------------------------

    def update(_event=None):
        """
        Обновление графиков при движении ползунков и переключении чекбоксов.
        """
        T = float(slider_t.val)
        freq_upper_thz = float(slider_f.val)

        statuses = checks.get_status()
        show_visible = bool(statuses[0])
        normalize = bool(statuses[1])
        show_wien = bool(statuses[2])
        show_rj = bool(statuses[3])

        freq_thz = np.logspace(
            np.log10(FREQ_LOWER_THZ),
            np.log10(freq_upper_thz),
            1400
        )
        freq_hz = freq_thz * 1e12

        B = planck_spectral_radiance_per_thz(freq_hz, T)
        W = wien_approximation_per_thz(freq_hz, T)
        RJ = rayleigh_jeans_approximation_per_thz(freq_hz, T)

        peak_thz = float(wien_frequency_peak_thz(T))
        peak_y = float(planck_peak_spectral_radiance_per_thz(T))

        peak_in_range = (FREQ_LOWER_THZ <= peak_thz <= freq_upper_thz)

        visible_band.set_visible(show_visible)

        if normalize:
            # Нормировка к теоретическому максимуму B_nu.
            # Если по какой-то причине он недоступен, используем максимум по сетке.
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

            # Ограничиваем сверху, чтобы приближение Рэлея — Джинса
            # на высоких частотах не делало график нечитаемым.
            ymax = min(100.0, max(1.08, fmax * 1.1))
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
        line_planck.set_data(freq_thz, yB)

        # Обновляем приближение Вина
        if show_wien:
            line_wien.set_data(freq_thz, yW)
        else:
            line_wien.set_data(freq_thz, np.full_like(freq_thz, np.nan))
        line_wien.set_visible(show_wien)

        # Обновляем приближение Рэлея — Джинса
        if show_rj:
            line_rj.set_data(freq_thz, yRJ)
        else:
            line_rj.set_data(freq_thz, np.full_like(freq_thz, np.nan))
        line_rj.set_visible(show_rj)

        # Пик и вертикальная линия
        peak_vline.set_xdata([peak_thz, peak_thz])
        peak_vline.set_visible(peak_in_range)

        peak_dot.set_data([peak_thz], [dot_y])
        peak_dot.set_visible(bool(peak_in_range and np.isfinite(dot_y)))

        ax_planck.set_xlim(FREQ_LOWER_THZ, freq_upper_thz)

        # Заголовок
        extra = ""
        if show_wien and show_rj:
            extra = " + Вин + Рэлей-Джинс"
        elif show_wien:
            extra = " + Вин"
        elif show_rj:
            extra = " + Рэлей-Джинс"

        ax_planck.set_title(
            f"Распределение Планка по частоте, T = {T:.0f} K{extra}"
        )

        # Подпись оси Y
        if normalize:
            ax_planck.set_ylabel(r"$B_\nu / B_{\nu,\max}$")
        else:
            ax_planck.set_ylabel(r"$B_\nu$, Вт/(м²·ср·ТГц)")

        # Динамическая легенда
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

        # Точка на графике закона Вина для частоты
        wien_dot.set_data([T], [peak_thz])

        fig.canvas.draw_idle()

    # Привязка событий
    slider_t.on_changed(update)
    slider_f.on_changed(update)
    checks.on_clicked(lambda label: update())

    # Первичная отрисовка
    update()

    plt.show()


if __name__ == "__main__":
    main()