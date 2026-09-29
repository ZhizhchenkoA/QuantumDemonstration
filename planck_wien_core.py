"""
Ядро расчётов:
- распределение Планка по длине волны;
- закон смещения Вина.

Единицы:
- длина волны входная: метры;
- температура: кельвины;
- спектральная плотность по длине волны: Вт/(м^2·ср·м);
- дополнительно есть перевод в Вт/(м^2·ср·мкм).
"""

from __future__ import annotations

import numpy as np

# Физические постоянные, СИ
H = 6.62607015e-34          # Дж·с, постоянная Планка
C = 299792458.0             # м/с, скорость света
K_B = 1.380649e-23          # Дж/К, постоянная Больцмана

# Постоянная Вина для представления по длине волны
WIEN_B = 2.897771955e-3     # м·К

# Корневое уравнение для максимума Planck B_lambda:
# x = 5 * (1 - exp(-x)), x ~= 4.965114231
PLANCK_PEAK_X = 4.965114231744276


def planck_spectral_radiance_per_meter(
    wavelength_m: np.ndarray | float,
    temperature_k: float
) -> np.ndarray:
    """
    Спектральная плотность энергииPlanck по длине волны:

        B_lambda(T) = 2 h c^2 / lambda^5 * 1 / (exp(h c / (lambda k_B T)) - 1)

    Единица результата: Вт/(м^2·ср·м).

    Параметры
    ----------
    wavelength_m : float или ndarray
        Длина волны в метрах.
    temperature_k : float
        Температура в кельвинах.

    Возвращает
    ----------
    ndarray
        Значения B_lambda в тех же форме, что и wavelength_m.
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

    # expm1 точнее при малых x; при больших x переполнение игнорируем,
    # после чего значения становятся равны нулю.
    with np.errstate(over="ignore", divide="ignore", invalid="ignore"):
        denom = np.expm1(x)
        vals = (2.0 * H * C * C) / (lam[mask] ** 5) / denom

    vals = np.where(np.isfinite(vals) & (vals > 0.0), vals, 0.0)
    out[mask] = vals

    return out


def planck_spectral_radiance_per_micron(
    wavelength_m: np.ndarray | float,
    temperature_k: float
) -> np.ndarray:
    """
    То же, но в удобных единицах: Вт/(м^2·ср·мкм).

    Если B_lambda дана на метр, то для перевода на микрометр:
        B_[Вт/(м^2·ср·мкм)] = B_[Вт/(м^2·ср·м)] * 1e-6
    """
    return planck_spectral_radiance_per_meter(wavelength_m, temperature_k) * 1e-6


def wien_peak_wavelength(temperature_k: np.ndarray | float) -> np.ndarray:
    """
    Закон смещения Вина для представления по длине волны:

        lambda_max = b / T

    Возвращает lambda_max в метрах.
    """
    T = np.asarray(temperature_k, dtype=float)

    with np.errstate(divide="ignore", invalid="ignore"):
        lam = WIEN_B / T

    return np.where(T > 0.0, lam, np.nan)


def wien_peak_wavelength_micron(temperature_k: np.ndarray | float) -> np.ndarray:
    """
    lambda_max в микрометрах.
    """
    return wien_peak_wavelength(temperature_k) * 1e6


def planck_peak_spectral_radiance_per_micron(temperature_k: float) -> float:
    """
    Значение спектральной плотности Planck в максимуме,
    соответствующем закону Вина.

    Единица: Вт/(м^2·ср·мкм).
    """
    T = float(temperature_k)

    if T <= 0.0:
        return 0.0

    lam_m = float(wien_peak_wavelength(T))
    values = planck_spectral_radiance_per_micron(np.array([lam_m]), T)

    return float(values[0])
def wien_approximation_per_meter(
    wavelength_m: np.ndarray | float,
    temperature_k: float
) -> np.ndarray:
    """
    Приближение Вина для спектральной плотности по длине волны:

        B_lambda_W(T) = 2 h c^2 / lambda^5 * exp(-h c / (lambda k_B T))

    Единица результата: Вт/(м^2·ср·м).

    Применимо в коротковолновой области:
        h c / (lambda k_B T) >> 1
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


def wien_approximation_per_micron(
    wavelength_m: np.ndarray | float,
    temperature_k: float
) -> np.ndarray:
    """
    Приближение Вина в единицах Вт/(м^2·ср·мкм).
    """
    return wien_approximation_per_meter(wavelength_m, temperature_k) * 1e-6


def rayleigh_jeans_approximation_per_meter(
    wavelength_m: np.ndarray | float,
    temperature_k: float
) -> np.ndarray:
    """
    Приближение Рэлея — Джинса для спектральной плотности по длине волны:

        B_lambda_RJ(T) = 2 c k_B T / lambda^4

    Единица результата: Вт/(м^2·ср·м).

    Применимо в длинноволновой области:
        h c / (lambda k_B T) << 1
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


def rayleigh_jeans_approximation_per_micron(
    wavelength_m: np.ndarray | float,
    temperature_k: float
) -> np.ndarray:
    """
    Приближение Рэлея — Джинса в единицах Вт/(м^2·ср·мкм).
    """
    return rayleigh_jeans_approximation_per_meter(wavelength_m, temperature_k) * 1e-6