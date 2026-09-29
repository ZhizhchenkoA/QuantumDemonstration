# 🌌 Распределение Планка, закон Вина, Рэлей—Джинс: интерактивные демонстрации и генератор презентации на Python

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10%2B-blue?logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/NumPy-vector%20math-013243?logo=numpy&logoColor=white" alt="NumPy">
  <img src="https://img.shields.io/badge/Matplotlib-interactive%20demo-C46A6A?logo=matplotlib&logoColor=white" alt="Matplotlib">
  <img src="https://img.shields.io/badge/python--pptx-.pptx%20generator-746DA5?logo=powerpoint&logoColor=white" alt="python-pptx">
  <img src="https://img.shields.io/badge/Pillow-image%20assets-99CC33?logo=pillow&logoColor=black" alt="Pillow">
  <img src="https://img.shields.io/badge/license-MIT-green" alt="License MIT">
</p>

> Учебно-демонстрационный проект по физике теплового излучения.
>
> Здесь есть расчёт распределения Планка, закона смещения Вина, приближений Вина и Рэлея—Джинса,
> интерактивные графики, отдельная частотная демонстрация, радио/длинноволновая демонстрация
> и автоматическая генерация красивой презентации `.pptx` кодом на Python.

---

## 📚 Содержание

- [✨ Возможности](#-возможности)
- [📁 Структура проекта](#-структура-проекта)
- [🚀 Быстрый старт](#-быстрый-старт)
- [🧪 Демонстрации](#-демонстрации)
  - [`interactive_demo.py`](#1-interactive_demopy)
  - [`frequency_demo.py`](#2-frequency_demopy)
  - [`radio_longwave_demo.py`](#3-radio_longwave_demopy)
- [📊 Физические формулы](#-физические-формулы)
- [🎨 Генерация презентации](#-генерация-презентации)
- [🖼️ Скриншоты и медиа](#️-скриншоты-и-медиа)
- [🧠 Важные физические замечания](#-важные-физические-замечания)
- [🛠️ Технологии](#️-технологии)
- [🔮 Идеи для расширения](#-идеи-для-расширения)
- [📄 Лицензия](#-лицензия)

---

## ✨ Возможности

### 🔬 Физика

- Расчёт спектральной плотности излучения абсолютно чёрного тела:
  - по длине волны: `B_λ(T)`;
  - по частоте: `B_ν(T)`.
- Закон смещения Вина:
  - для длины волны: `λ_max = b / T`;
  - для частоты: `ν_max = α k_B T / h`.
- Сравнение с классическими приближениями:
  - формула Вина для коротких волн / высоких частот;
  - закон Рэлея—Джинса для длинных волн / низких частот.
- Анализ безразмерного параметра:

  \[
  x = \frac{hc}{\lambda k_B T}
  \]

  который показывает, где работает каждое приближение.

### 🖥️ Интерактив

- Ползунки температуры и диапазона длин волн / частот.
- Переключение видимого диапазона.
- Нормировка спектра на максимум.
- Отображение положения максимума.
- Сравнение Планка, Вина и Рэлея—Джинса на одном графике.
- Отдельная демонстрация для радио/длинноволновой области.
- Отдельная демонстрация для частотного представления `B_ν`.

### 📽️ Презентация

- Автоматическая генерация `.pptx`.
- Тёмная современная тема.
- Градиентный фон.
- Карточки, акценты, иконки, мини-выводы.
- Все графики и формулы генерируются кодом.
- Заметки докладчика на слайдах.

---

## 📁 Структура проекта

```text
planck_wien_demo/
├── requirements.txt
├── planck_wien_core.py
├── interactive_demo.py
├── frequency_demo.py
├── radio_longwave_demo.py
├── generate_presentation.py
├── README.md
├── assets/                         # создаётся автоматически
│   ├── background_dark.png
│   ├── formula_planck.png
│   ├── formula_wien.png
│   ├── formula_rayleigh_jeans.png
│   ├── formula_wien_approx.png
│   ├── planck_curves_dark.png
│   ├── approximations_dark.png
│   ├── wien_plot_dark.png
│   ├── examples_chart.png
│   ├── interactive_snapshot_dark.png
│   └── ...
└── Planck_Wien_presentation.pptx   # создаётся автоматически
```

### Роли файлов

| Файл | Назначение |
|---|---|
| `planck_wien_core.py` | Физическое ядро: постоянные, формулы Планка, Вина, Рэлея—Джинса, закон смещения Вина. |
| `interactive_demo.py` | Интерактивная демонстрация для представления по длине волне `B_λ(T)`. |
| `frequency_demo.py` | Отдельная интерактивная демонстрация для представления по частоте `B_ν(T)`. |
| `radio_longwave_demo.py` | Длинноволновая / радио-демонстрация: Планк, Рэлей—Джинс, Вин, параметр `x`. |
| `generate_presentation.py` | Генератор красивой презентации `.pptx` с ассетами. |
| `requirements.txt` | Список зависимостей Python. |

---

## 🚀 Быстрый старт

### 1. Клонируйте или скачайте проект

```bash
git clone <ваш-repo-url>
cd planck_wien_demo
```

или просто положите все файлы в одну папку.

### 2. Создайте виртуальное окружение

```bash
python -m venv .venv
```

Активация:

```bash
# Linux / macOS
source .venv/bin/activate

# Windows PowerShell
.venv\Scripts\Activate.ps1

# Windows cmd
.venv\Scripts\activate.bat
```

### 3. Установите зависимости

```bash
pip install -r requirements.txt
```

Пример `requirements.txt`:

```text
numpy>=1.24
matplotlib>=3.7
python-pptx>=0.6.21
pillow>=9.0
```

### 4. Запустите что-нибудь

```bash
# Демонстрация по длине волны
python interactive_demo.py

# Демонстрация по частоте
python frequency_demo.py

# Радио / длинные волны
python radio_longwave_demo.py

# Генерация презентации
python generate_presentation.py
```

После генерации презентации появятся:

```text
assets/
Planck_Wien_presentation.pptx
```

---

## 🧪 Демонстрации

### 1. `interactive_demo.py`

Основная интерактивная демонстрация для распределения Планка по длине волне:

\[
B_\lambda(T)
\]

#### Что показывает

- Левый график: спектральная плотность `B_λ(T)`.
- Правый график: закон смещения Вина `λ_max(T)`.
- Текущее положение максимума спектра.
- Видимый диапазон `0.38–0.78 мкм`.
- Приближения Вина и Рэлея—Джинса.

#### Управление

| Элемент | Описание |
|---|---|
| `T, K` | Температура абсолютно чёрного тела. |
| `λ верх, мкм` | Верхняя граница отображаемого диапазона длин волн. |
| `Видимый` | Показать видимый диапазон. |
| `Норм.` | Нормировать кривые на максимум Планка. |
| `Вин` | Показать коротковолновое приближение Вина. |
| `Рэлей-Джинс` | Показать длинноволновое приближение Рэлея—Джинса. |

#### Хороший сценарий показа

1. Поставьте `T ≈ 5778 K`.
2. Включите `Видимый`.
3. Увидите, что максимум около `0.5 мкм`.
4. Уменьшите температуру до `2700 K`.
5. Максимум сместится вправо, в ближний ИК-диапазон.
6. Включите `Рэлей-Джинс` и посмотрите ультрафиолетовую катастрофу на коротких волнах.
7. Включите `Вин` и посмотрите хорошее согласие на коротких волнах.

---

### 2. `frequency_demo.py`

Отдельная демонстрация для частотного представления:

\[
B_\nu(T)
\]

Файл самостоятельный: он не требует обязательного использования `planck_wien_core.py`.

#### Что показывает

- Левый график: `B_ν(T)` в единицах `Вт/(м²·ср·ТГц)`.
- Правый график: закон смещения Вина для частоты `ν_max(T)`.
- Видимый диапазон частот.
- Приближения Вина и Рэлея—Джинса для частотного представления.

#### Управление

| Элемент | Описание |
|---|---|
| `T, K` | Температура. |
| `ν верх, ТГц` | Верхняя граница частотного диапазона. |
| `Видимый` | Показать видимый диапазон частот. |
| `Норм.` | Нормировка на максимум `B_ν`. |
| `Вин` | Высокочастотное приближение Вина. |
| `Рэлей-Джинс` | Низкочастотное приближение Рэлея—Джинса. |

#### Важный момент

Максимум по частоте не равен простому пересчёту максимума по длине волне:

\[
\nu_{\max} \neq \frac{c}{\lambda_{\max}}
\]

Это не ошибка, а следствие того, что `B_λ` и `B_ν` — разные плотности, связанные нелинейным преобразованием переменных.

---

### 3. `radio_longwave_demo.py`

Демонстрация для длинноволновой / радиообласти.

#### Что показывает

- Левый график: абсолютные значения `B_λ` в диапазоне от долей миллиметра до метров.
- Правый график:
  - безразмерный параметр

    \[
    x = \frac{hc}{\lambda k_B T}
    \]

  - отношения приближений к Планку:

    \[
    \frac{B_\lambda^{\mathrm{RJ}}}{B_\lambda},
    \quad
    \frac{B_\lambda^{\mathrm{W}}}{B_\lambda}
    \]

- Границы зон применимости приближений.

#### Управление

| Элемент | Описание |
|---|---|
| `log10 T, K` | Температура в логарифмическом масштабе. |
| `log10 λ верх, мм` | Верхняя граница длины волны в миллиметрах. |
| `Планк` | Точная квантовая формула. |
| `Рэлей-Джинс` | Длинноволновое классическое приближение. |
| `Вин` | Коротковолновое приближение, обычно плохое в радиообласти. |
| `Границы зон` | Вертикальные линии `x = 0.1` и `x = 10`. |

#### Интересные сценарии

##### Реликтовое излучение

```text
T ≈ 2.725 K
λ ≈ 0.1 мм … 10 м
```

Показывает микроволновый фон и область, где хорошо работает Рэлей—Джинс.

##### Комнатная температура

```text
T ≈ 300 K
```

В радио/миллиметровом диапазоне почти всегда выполняется `x << 1`, поэтому Планк и Рэлей—Джинс сливаются.

##### Горячий источник

```text
T ≈ 10000 K
```

Даже при высокой температуре в радиообласти `x << 1`, поэтому классическое приближение Рэлея—Джинса остаётся хорошим.

---

## 📊 Физические формулы

<details open>
<summary><b>Распределение Планка по длине волне</b></summary>

\[
B_\lambda(T)=
\frac{2hc^2}{\lambda^5}
\frac{1}{e^{hc/(\lambda k_B T)}-1}
\]

Единицы в проекте:

- вход: `λ` в метрах;
- вывод для графиков: `Вт/(м²·ср·мкм)`.

</details>

<details open>
<summary><b>Распределение Планка по частоте</b></summary>

\[
B_\nu(T)=
\frac{2h\nu^3}{c^2}
\frac{1}{e^{h\nu/(k_B T)}-1}
\]

Единицы в частотной демонстрации:

- вход: `ν` в герцах;
- вывод для графиков: `Вт/(м²·ср·ТГц)`.

</details>

<details open>
<summary><b>Закон смещения Вина для длины волны</b></summary>

\[
\lambda_{\max} T = b
\]

где

\[
b \approx 2.897771955 \times 10^{-3} \ \text{м·К}
\]

или

\[
\lambda_{\max} = \frac{b}{T}
\]

</details>

<details open>
<summary><b>Закон смещения Вина для частоты</b></summary>

Для максимума `B_ν(T)` выполняется:

\[
\nu_{\max} =
\alpha \frac{k_B}{h}T
\]

где

\[
\alpha \approx 2.821439372
\]

Численно:

\[
\nu_{\max}[\text{Гц}]
\approx
5.879 \times 10^{10} \, T[\text{К}]
\]

Важно:

\[
\nu_{\max} \neq \frac{c}{\lambda_{\max}}
\]

потому что максимумы `B_λ` и `B_ν` находятся в разных точках спектра.

</details>

<details open>
<summary><b>Приближение Вина</b></summary>

Для коротких волн / высоких частот:

\[
B_\lambda^{\mathrm{W}}(T)=
\frac{2hc^2}{\lambda^5}
e^{-hc/(\lambda k_B T)}
\]

Применимо при:

\[
x = \frac{hc}{\lambda k_B T} \gg 1
\]

Для частоты:

\[
B_\nu^{\mathrm{W}}(T)=
\frac{2h\nu^3}{c^2}
e^{-h\nu/(k_B T)}
\]

Применимо при:

\[
\frac{h\nu}{k_B T} \gg 1
\]

</details>

<details open>
<summary><b>Приближение Рэлея—Джинса</b></summary>

Для длинных волн / низких частот:

\[
B_\lambda^{\mathrm{RJ}}(T)=
\frac{2ck_B T}{\lambda^4}
\]

Применимо при:

\[
x = \frac{hc}{\lambda k_B T} \ll 1
\]

Для частоты:

\[
B_\nu^{\mathrm{RJ}}(T)=
\frac{2\nu^2 k_B T}{c^2}
\]

Применимо при:

\[
\frac{h\nu}{k_B T} \ll 1
\]

Проблема: при уменьшении длины волны / увеличении частоты классическое приближение расходится, что исторически называли ультрафиолетовой катастрофой.

</details>

---

## 🎨 Генерация презентации

Запуск:

```bash
python generate_presentation.py
```

Скрипт делает почти всё сам:

1. Создаёт папку `assets/`.
2. Генерирует:
   - тёмный градиентный фон;
   - формулы как PNG;
   - графики Планка;
   - графики закона Вина;
   - сравнение приближений;
   - примеры `λ_max`;
   - мок-ап терминала;
   - иконки;
   - схему проекта;
   - чек-лист;
   - рекомендации по медиа.
3. Собирает презентацию `Planck_Wien_presentation.pptx`.

### Особенности презентации

- Формат widescreen: `13.333 × 7.5 inch`.
- Тёмная тема.
- Карточный layout.
- Акцентные линии.
- Иконки для заголовков.
- Мини-выводы на слайдах с графиками.
- Заметки докладчика.
- Все изображения генерируются программно.

### Что можно улучшить вручную

Презентация самодостаточна, но для публичного выступления можно заменить сгенерированные картинки на реальные медиа:

| Слайд | Что можно вставить |
|---|---|
| Титульный | Фото раскалённого металла, лампы, Солнца, печи. |
| Формула Планка | Портрет Макса Планка, историческая статья, сравнение с ультрафиолетовой катастрофой. |
| Приближения | Реальные измеренные спектры, фото лабораторной установки. |
| Примеры `λ_max` | Тепловизор, Солнце, лампа, карта реликтового излучения. |
| Интерактив | Ваш реальный скриншот или GIF с движением ползунка. |
| Запуск проекта | QR-код на репозиторий. |

---

## 🖼️ Скриншоты и медиа

Если хотите добавить скриншоты в GitHub README, создайте папку:

```text
docs/screenshots/
```

и положите туда изображения, например:

```text
docs/screenshots/interactive_demo.png
docs/screenshots/frequency_demo.png
docs/screenshots/radio_longwave_demo.png
docs/screenshots/presentation_slide.png
```

Затем раскомментируйте и при необходимости поправьте блок ниже:

```md
## 📸 Галерея

<p align="center">
  <img src="docs/screenshots/interactive_demo.png" width="800" alt="Интерактивная демонстрация по длине волны">
</p>

<p align="center">
  <img src="docs/screenshots/frequency_demo.png" width="800" alt="Частотная демонстрация">
</p>

<p align="center">
  <img src="docs/screenshots/radio_longwave_demo.png" width="800" alt="Радио и длинные волны">
</p>
```

---

## 🧠 Важные физические замечания

### 1. `B_λ` и `B_ν` — разные функции

Спектральная плотность по длине волне и по частоте связаны соотношением:

\[
B_\nu(\nu) = B_\lambda(\lambda)
\left|
\frac{d\lambda}{d\nu}
\right|
\]

Так как:

\[
\lambda = \frac{c}{\nu}
\]

то преобразование нелинейное. Поэтому максимумы не совпадают простым образом:

\[
\nu_{\max} \neq \frac{c}{\lambda_{\max}}
\]

### 2. Закон Вина зависит от представления

Форма:

\[
\lambda_{\max}T=b
\]

верна для представления по длине волне `B_λ`.

Для частотного представления используется другой числовой коэффициент:

\[
\nu_{\max} =
\alpha \frac{k_B}{h}T
\]

где:

\[
\alpha \approx 2.821439
\]

### 3. Приближение Вина — это не закон смещения Вина

В проекте есть два разных понятия:

- **Закон смещения Вина**:

  \[
  \lambda_{\max}T=b
  \]

  говорит о положении максимума.

- **Формула Вина**:

  \[
  B_\lambda^{\mathrm{W}}(T)=
  \frac{2hc^2}{\lambda^5}
  e^{-hc/(\lambda k_B T)}
  \]

  является приближением для самого спектра на коротких волнах.

### 4. Рэлей—Джинс хорош в радиообласти

Для больших длин волн:

\[
x = \frac{hc}{\lambda k_B T} \ll 1
\]

и распределение Планка переходит в закон Рэлея—Джинса:

\[
B_\lambda(T) \approx \frac{2ck_B T}{\lambda^4}
\]

Поэтому в радиоастрономии и длинноволновой физике классическое приближение часто работает отлично.

---

## 🏗️ Архитектура проекта

```mermaid
flowchart LR
    Core["planck_wien_core.py<br/>B_lambda, Wien, RJ, Wien approx"]
    LambdaDemo["interactive_demo.py<br/>B_lambda(T)"]
    FreqDemo["frequency_demo.py<br/>B_nu(T), standalone"]
    RadioDemo["radio_longwave_demo.py<br/>radio / long wave"]
    Pres["generate_presentation.py<br/>PPTX generator"]
    Assets["assets/<br/>PNG, icons, plots"]
    PPTX["Planck_Wien_presentation.pptx"]

    Core --> LambdaDemo
    Core --> Pres
    Pres --> Assets
    Assets --> PPTX
    FreqDemo -.-> FreqDemo
    RadioDemo -.-> RadioDemo
```

---

## 🛠️ Технологии

| Технология | Зачем нужна |
|---|---|
| Python | Основной язык проекта. |
| NumPy | Векторные расчёты формул. |
| Matplotlib | Построение графиков и интерактивных окон. |
| Matplotlib widgets | Ползунки и чекбоксы. |
| python-pptx | Программная сборка презентации PowerPoint. |
| Pillow | Генерация фонов, иконок и растровых ассетов. |

---

## 📦 Пример минимального `requirements.txt`

```text
numpy>=1.24
matplotlib>=3.7
python-pptx>=0.6.21
pillow>=9.0
```

---

## 🔮 Идеи для расширения

- Добавить закон Стефана—Больцмана:

  \[
  j^\star = \sigma T^4
  \]

- Показать полную мощность как интеграл от `B_λ` или `B_ν`.
- Добавить серые тела с коэффициентом излучения `ε(λ)`.
- Сравнить реальные спектры:
  - Солнце;
  - лампа накаливания;
  - LED;
  - лазер;
  - черепная полость / лабораторный излучатель.
- Сделать экспорт данных в CSV.
- Добавить анимацию изменения температуры.
- Сделать веб-версию через Plotly / Dash / Streamlit.
- Добавить тесты на известные пределы:
  - `x << 1` → Рэлей—Джинс;
  - `x >> 1` → Вин;
  - интеграл Планка → Стефан—Больцман.
- Добавить слайд с историей: Вин, Рэлей, Джинс, Планк, Эйнштейн.

---

## 🧪 Быстрая проверка формул

Можно запустить Python и проверить несколько значений:

```python
from planck_wien_core import (
    wien_peak_wavelength_micron,
    planck_peak_spectral_radiance_per_micron,
)

T = 5778.0

print("lambda_max, мкм:", wien_peak_wavelength_micron(T))
print("B_peak, Вт/(м^2·ср·мкм):", planck_peak_spectral_radiance_per_micron(T))
```

Ожидаемо для Солнца:

```text
lambda_max ≈ 0.501 мкм
```

То есть максимум находится в видимом диапазоне.

---

## 📄 Лицензия

Проект можно распространять под лицензией MIT.

```text
MIT License

Copyright (c) 2026

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

---

<p align="center">
  <b>Сделано на Python для наглядной физики 🔭</b>
</p>