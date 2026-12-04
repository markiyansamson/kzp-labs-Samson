# Python — звіт до лабораторної роботи №6

> **Примітка щодо структури репозиторію (Issue #60).**
> Python-проєкт LAB 06 розміщено в корені гілки `main`.
> Java-проєкт LAB 01–05 винесено в незалежну гілку `java`.
> Усі команди встановлення, тестування, пакетування та
> запуску Python виконуються з кореня репозиторію.
> Workflow: `.github/workflows/python-ci.yml`.
> Попередні версії, Git-теги та історію збережено.

---

# Звіт до лабораторної роботи №6

## 1. Тема, номер, варіант та середовище виконання

**Тема:** Обробка даних засобами Python.

**Лабораторна робота:** №6.

**Варіант:** №21.

**Предметна область:** Ветклініка.

Для варіанта №21 задано CSV-поля:

```text
animal,species,owner,date,diagnosis,cost
```

Умова відбору:

```text
cost > threshold
```

Агрегування:

```text
кількість візитів за species
```

Множина:

```text
унікальні owner
```

Основні показники звіту:

```text
середня вартість
найдорожчий візит
```

Для виконання роботи використано числовий поріг:

```text
threshold = 500.0
```

Основне середовище виконання:

```text
OS: Windows
Python: 3.12.6
Package manager: pip
Testing: pytest 9.2.0
Linting/formatting: Ruff 0.17.6
Packaging: build 1.6.1
Version control: Git + GitHub
CI: GitHub Actions
```

Версія Python задовольняє вимогу Python 3.11 або новішого.

Версія LAB 06:

```text
6.0.0
```

Git-гілка розробки:

```text
lab06-python
```

Репозиторій:

https://github.com/markiyansamson/kzp-labs-Samson

---

## 2. Мета роботи

Мета лабораторної роботи — створити окремий Python-застосунок для обробки CSV-даних предметної області «Ветклініка».

У межах роботи необхідно:

- створити Python-пакет;
- описати його через `pyproject.toml`;
- створити ізольоване віртуальне середовище;
- читати CSV стандартним модулем `csv`;
- використовувати `csv.DictReader`;
- явно задавати UTF-8;
- перетворювати текстові значення у типізовані;
- використовувати список, словник та множину;
- застосувати comprehensions;
- реалізувати функцію з типовим параметром, `*args` та `**kwargs`;
- розділити завантаження, аналіз, формування звіту та CLI на окремі модулі;
- створити власний `DataError`;
- зберігати першопричину помилки через `raise ... from`;
- записувати звіт через `with` та `Path.open`;
- реалізувати CLI;
- перевірити поведінку через `pytest`;
- перевірити якість коду через Ruff;
- зібрати wheel;
- перевірити wheel у чистому середовищі;
- налаштувати GitHub Actions для Ubuntu, Windows та macOS;
- публікувати wheel як artifact.

Після виконання роботи отримано відтворюваний Python-пакет, який читає CSV, виконує аналіз даних ветклініки, формує стабільний текстовий звіт та працює як CLI.

---

## 3. Формат CSV

### 3.1. Заголовок

Для варіанта №21 використовується заголовок:

```csv
animal,species,owner,date,diagnosis,cost
```

### 3.2. Типи полів

Після завантаження даних використовуються такі типи:

| Поле | Тип |
|---|---|
| `animal` | `str` |
| `species` | `str` |
| `owner` | `str` |
| `date` | `datetime.date` |
| `diagnosis` | `str` |
| `cost` | `float` |

### 3.3. Фактичний вхідний файл

Шлях:

```text
data/input.csv
```

Вміст:

```csv
animal,species,owner,date,diagnosis,cost
Мурка,кіт,Іван Петренко,2026-10-01,огляд,350.0
Бім,собака,Олена Коваль,2026-10-02,вакцинація,500.0
Рекс,собака,Андрій Мельник,2026-10-05,травма лапи,1200.0
Луна,кіт,Ірина Савчук,2026-10-04,"аналізи, повторний контроль",700.0
Барсик,кіт,Іван Петренко,2026-10-06,контроль,450.0
Граф,кінь,Марія Бойко,2026-10-07,огляд,900.0
```

Набір містить шість записів.

Виконано вимоги щодо крайових випадків:

```text
дубльований owner: Іван Петренко
граничний cost: 500.0
quoted поле з комою: "аналізи, повторний контроль"
значення нижче threshold
значення вище threshold
кілька species
```

### 3.4. Читання CSV

CSV читається через:

```python
csv.DictReader
```

Файл відкривається:

```python
with path.open(
    "r",
    encoding="utf-8",
    newline="",
) as source:
```

`newline=""` передає обробку CSV-перенесень модулю `csv`.

Ручне:

```python
split(",")
```

не використовується, оскільки воно некоректно обробляє quoted поля з комою.

### 3.5. Правило порожнього входу

Визначено два окремі випадки.

Фізично порожній CSV:

```text
0 bytes
```

вважається помилковим:

```text
DataError: Порожній CSV: відсутній заголовок
```

CSV з правильним заголовком, але без записів:

```csv
animal,species,owner,date,diagnosis,cost
```

є коректним і повертає:

```python
[]
```

---

## 4. Структура модулів

Python-етап LAB 06 винесено в окрему папку:

```text
kzp-labs-samson/
├── .gitignore
├── README.md
├── REPORT.md
├── pyproject.toml
├── data/
│   └── input.csv
├── reports/
│   └── summary.txt
├── src/
│   └── kzp_lab06/
│       ├── __init__.py
│       ├── analysis.py
│       ├── cli.py
│       ├── errors.py
│       ├── loader.py
│       └── reporting.py
└── tests/
    ├── test_analysis.py
    ├── test_cli.py
    ├── test_loader.py
    └── test_reporting.py
```

### `errors.py`

Містить:

```python
DataError
```

Модуль відповідає лише за власний тип помилки даних.

### `loader.py`

Відповідає за:

- відкриття CSV;
- `csv.DictReader`;
- перевірку заголовка;
- перевірку обов'язкових значень;
- перетворення `date`;
- перетворення `cost`;
- валідацію числових значень;
- формування `DataError`.

### `analysis.py`

Відповідає за:

- фільтрацію;
- словник кількості візитів за species;
- множину owner;
- середню вартість;
- найдорожчий візит;
- узагальнювальну функцію `make_summary`.

### `reporting.py`

Відповідає за:

- детерміноване форматування результату;
- стабільний порядок;
- запис текстового звіту через `with`.

### `cli.py`

Відповідає за:

- аргументи командного рядка;
- об'єднання loader, analysis та reporting;
- CLI-коди завершення;
- повідомлення в `stderr`.

Таким чином завантаження, обробка та запис не змішані в одному модулі.

---

## 5. Перетворення даних, колекції та comprehensions

Після `csv.DictReader` усі значення спочатку є рядками.

### Перетворення дати

Використовується:

```python
date.fromisoformat(raw_date)
```

Формат:

```text
YYYY-MM-DD
```

### Перетворення cost

Використовується:

```python
float(raw_cost)
```

Від'ємна вартість відхиляється.

### Нормалізація текстових полів

Текст нормалізується через:

```python
strip()
```

Порожні обов'язкові поля відхиляються через `DataError`.

### Список

Для відбору використовується list comprehension:

```python
return [record for record in records if float(record["cost"]) > threshold]
```

### Словник

Для варіанта №21 будується:

```text
species → кількість візитів
```

Фактичний результат:

```text
кінь: 1
кіт: 3
собака: 2
```

### Множина

Для owner використовується:

```python
set[str]
```

Фактичні унікальні власники:

```text
Іван Петренко
Ірина Савчук
Андрій Мельник
Марія Бойко
Олена Коваль
```

У початкових даних `Іван Петренко` зустрічається двічі, але множина містить його один раз.

### Comprehensions

У роботі застосовано:

```text
list comprehension
set comprehension
dict comprehension
```

Тобто вимога про щонайменше два comprehensions виконана.

---

## 6. Функції, типові параметри, *args та **kwargs

У `analysis.py` реалізовано функцію:

```python
def make_summary(
    records,
    *metrics,
    threshold=500.0,
    **labels,
):
```

### Типове значення

Типовий threshold:

```text
500.0
```

### `*args`

Параметр:

```python
*metrics
```

збирає довільний перелік метрик.

Приклад:

```text
average_cost
most_expensive
```

### `**kwargs`

Параметр:

```python
**labels
```

дозволяє передати назви для результатів.

Приклад виклику:

```python
summary = make_summary(
    records,
    "average_cost",
    "most_expensive",
    threshold=500.0,
    average_cost="Середня вартість",
    most_expensive="Найдорожчий візит",
)
```

Для невідомої метрики генерується:

```text
ValueError: Невідома метрика
```

Це не дозволяє мовчки створити неправильний результат.

---

## 7. Алгоритм аналізу

### 7.1. Відбір

Для варіанта №21 задано:

```text
cost > threshold
```

Threshold:

```text
500.0
```

Відібрані записи:

```text
Рекс — 1200.0
Луна — 700.0
Граф — 900.0
```

Кількість:

```text
3
```

Запис:

```text
Бім — 500.0
```

не потрапляє у вибірку, оскільки умова є строгою:

```text
>
```

### 7.2. Граничний випадок

Перевірено:

```text
cost == 500.0
```

Результат:

```text
не відібрано
```

### 7.3. Порожній результат відбору

Для:

```text
threshold = 5000.0
```

результат:

```python
[]
```

Це коректний випадок, а не помилка.

### 7.4. Агрегування

За `species`:

```text
кінь: 1
кіт: 3
собака: 2
```

### 7.5. Унікальні значення

За `owner` отримано 5 унікальних власників.

### 7.6. Середня вартість

Сума:

```text
350 + 500 + 1200 + 700 + 450 + 900 = 4100
```

Кількість:

```text
6
```

Середнє:

```text
4100 / 6 = 683.333...
```

У звіті:

```text
683.33
```

### 7.7. Найдорожчий візит

Максимальна вартість:

```text
1200.0
```

Запис:

```text
animal: Рекс
species: собака
owner: Андрій Мельник
```

У звіті:

```text
Рекс — 1200.00
```

### 7.8. Детермінований порядок

Категорії та власники перед форматуванням сортуються.

Це гарантує стабільний текстовий результат.

---

## 8. Обробка помилок

Створено:

```python
class DataError(ValueError):
    """Помилка формату або значення вхідних даних."""
```

### Неправильний cost

Для:

```text
cost = abc
```

генерується помилка, що містить:

```text
Рядок 2
cost
```

Першопричина:

```text
ValueError
```

зберігається через:

```python
raise DataError(...) from error
```

### Неправильна дата

Для:

```text
wrong-date
```

помилка містить:

```text
Рядок 2
date
```

і зберігає `ValueError`.

### Від'ємний cost

Наприклад:

```text
-1.0
```

відхиляється:

```text
Рядок 2: поле cost не може бути від'ємним
```

### Missing value

Наприклад відсутній `owner`.

Помилка містить:

```text
Рядок 2
owner
```

### Missing column

Неправильний заголовок відхиляється через:

```text
DataError
```

### Malformed CSV

Для незакритого quoted field використовується strict parsing.

Первинна:

```text
csv.Error
```

зберігається як `cause`.

### Файлова помилка

`OSError` загортається:

```python
raise DataError(f"Не вдалося прочитати файл: {path}") from error
```

### Голий except

У коді не використовується:

```python
except:
```

Винятки перехоплюються явно.

### CLI-коди завершення

```text
0 — успіх
2 — очікувана DataError
3 — файлова помилка на межі CLI
```

---

## 9. Файловий звіт

Фактичний шлях:

```text
reports/summary.txt
```

Запис:

```python
with path.open(
    "w",
    encoding="utf-8",
    newline="\n",
) as target:
    target.write(text)
```

Перед записом створюється parent directory.

### Повний фактичний текст

```text
Звіт: Ветклініка
Усього записів: 6
Поріг вартості: 500.00
Записів дорожче порогу: 3

Кількість візитів за видом:
кінь: 1
кіт: 3
собака: 2

Власники:
Іван Петренко
Ірина Савчук
Андрій Мельник
Марія Бойко
Олена Коваль

Середня вартість: 683.33
Найдорожчий візит: Рекс — 1200.00
```

Звіт записується у UTF-8.

Формат чисел стабільний:

```text
2 знаки після десяткової крапки
```

---

## 10. Тестування

Для тестування використано:

```text
pytest 9.2.0
```

Команда:

```powershell
.\.venv\Scripts\python.exe -m pytest
```

Фінальний локальний результат:

```text
28 passed
```

### Позитивні сценарії

Перевірено:

- коректний CSV;
- правильне перетворення дати;
- правильне перетворення cost;
- поле diagnosis з комою;
- правильну агрегацію;
- правильний report;
- успішний CLI;
- запис UTF-8.

### Крайові сценарії

Перевірено:

- CSV лише із заголовком;
- фізично порожній файл;
- порожній список;
- порожній результат відбору;
- boundary `cost == 500.0`;
- дубль owner;
- один максимальний запис;
- власний threshold.

### Негативні сценарії

Перевірено:

- неправильний cost;
- неправильну дату;
- від'ємний cost;
- missing value;
- missing column;
- malformed quoted CSV;
- невідому метрику;
- відсутній input file;
- CLI error.

### Cause

Окремо перевірено:

```text
ValueError → DataError
csv.Error → DataError
```

Першопричина не втрачається.

### CLI

У тестах перевірено:

```text
success exit code = 0
error exit code = 2
stderr
створення report
відсутність report при помилці
```

---

## 11. Якість коду та пакетування

### Ruff lint

Команда:

```powershell
.\.venv\Scripts\ruff.exe check .
```

Результат:

```text
All checks passed!
```

### Ruff format

Команда:

```powershell
.\.venv\Scripts\ruff.exe format --check .
```

Результат:

```text
10 files already formatted
```

Отже lint і форматування проходять без помилок.

### Wheel build

Команда:

```powershell
.\.venv\Scripts\python.exe -m build
```

Отримано:

```text
kzp_lab06_vetclinic-6.0.0.tar.gz
kzp_lab06_vetclinic-6.0.0-py3-none-any.whl
```

Wheel:

```text
dist/kzp_lab06_vetclinic-6.0.0-py3-none-any.whl
```

### Чисте середовище

Створено:

```text
.venv-wheel
```

Команда:

```powershell
python -m venv .venv-wheel
```

Встановлення:

```powershell
.\.venv-wheel\Scripts\python.exe -m pip install --no-deps dist\kzp_lab06_vetclinic-6.0.0-py3-none-any.whl
```

### Запуск wheel як module

```powershell
.\.venv-wheel\Scripts\python.exe -m kzp_lab06.cli data\input.csv reports\wheel-summary.txt
```

Результат правильний.

### Запуск встановленого CLI

```powershell
.\.venv-wheel\Scripts\kzp-lab06.exe data\input.csv reports\wheel-cli-summary.txt
```

Результат також правильний.

Таким чином wheel не лише збирається, а й реально встановлюється та запускається у чистому середовищі без dev-залежностей.

---

## 12. GitHub Actions

Для Python LAB 06 створено окремий workflow:

```text
.github/workflows/python-ci.yml
```

Workflow:

```text
Python LAB 06
```

Матриця ОС:

```text
ubuntu-latest
windows-latest
macos-latest
```

Для кожної ОС виконуються:

```text
Checkout
Set up Python 3.12
Install project with dev dependencies
Run pytest
Run Ruff lint
Check Ruff formatting
Run CLI
Build wheel
Upload wheel
```

### Фактичний результат

```text
Python checks (ubuntu-latest)  ✅
Python checks (windows-latest) ✅
Python checks (macos-latest)   ✅
```

CI run:

https://github.com/markiyansamson/kzp-labs-Samson/actions/runs/45384042032

Wheel artifact:

https://github.com/markiyansamson/kzp-labs-Samson/actions/runs/45384042032/artifacts/14914369371

Усі три ОС пройшли успішно.

Таким чином у CI перевіряються:

```text
pytest ✅
ruff check ✅
ruff format --check ✅
CLI ✅
wheel build ✅
wheel artifact ✅
```

---

## 13. GitHub Issues і Pull Request

Для LAB 06 створено шість Issues.

| Issue | Зміна | Перевірка |
|---|---|---|
| #50 | CSV loader і DataError | loader pytest, Ruff |
| #51 | аналіз даних варіанта №21 | analysis pytest |
| #52 | reporting та CLI | reporting/CLI pytest |
| #53 | розширене pytest coverage | 28 passed |
| #54 | Ruff і wheel packaging | Ruff + clean wheel install |
| #55 | Python CI та documentation | 3 OS CI + artifact |

### Issue #50

```text
LAB 06: Implement CSV loader and DataError
```

https://github.com/markiyansamson/kzp-labs-Samson/issues/50

### Issue #51

```text
LAB 06: Implement veterinary clinic data analysis
```

https://github.com/markiyansamson/kzp-labs-Samson/issues/51

### Issue #52

```text
LAB 06: Implement report generation and CLI
```

https://github.com/markiyansamson/kzp-labs-Samson/issues/52

### Issue #53

```text
LAB 06: Add pytest coverage
```

https://github.com/markiyansamson/kzp-labs-Samson/issues/53

### Issue #54

```text
LAB 06: Configure Ruff and wheel packaging
```

https://github.com/markiyansamson/kzp-labs-Samson/issues/54

### Issue #55

```text
LAB 06: Add Python CI and documentation
```

https://github.com/markiyansamson/kzp-labs-Samson/issues/55

Основний Pull Request LAB 06 буде створено після завершення поточного документаційного commit.

У PR буде додано:

```text
Closes #50
Closes #51
Closes #52
Closes #53
Closes #54
Closes #55
```

Також у PR будуть зафіксовані:

- приклад CSV;
- повний звіт;
- pytest;
- Ruff;
- wheel;
- результати CI.

---

## 14. Академічна доброчесність та використання ШІ

Під час LAB 06 використовувався ChatGPT як допоміжний консультативний інструмент.

### Інструмент

```text
ChatGPT
```

### Ролі ШІ

#### Менеджер

Допоміг:

- розбити роботу на Issues;
- визначити послідовність loader → analysis → reporting → CLI → tests → CI.

#### Розробник

Запропонував варіанти реалізації:

- `DataError`;
- loader;
- analysis;
- reporting;
- CLI;
- pytest.

#### Валідатор

Допоміг знайти крайові випадки:

- фізично порожній CSV;
- header-only CSV;
- неправильний cost;
- неправильну дату;
- від'ємний cost;
- missing value;
- missing column;
- malformed quoted CSV;
- duplicate owner;
- `cost == threshold`;
- empty filter result.

#### DevOps

Допоміг перевірити:

- `.venv`;
- pytest;
- Ruff;
- wheel build;
- `.venv-wheel`;
- clean installation;
- GitHub Actions;
- wheel artifact.

#### Документатор

Допоміг структурувати:

- README;
- REPORT;
- опис CSV;
- результати тестування;
- CI-посилання.

#### Рецензент

Допоміг перевірити:

- модульні межі;
- зайві локальні артефакти;
- `.egg-info`;
- форматування Ruff;
- повноту тестів.

### Приклади запитів

Приклади звернень до ШІ:

```text
Які Issues потрібно створити для LAB 06?
```

```text
Як реалізувати loader через csv.DictReader?
```

```text
Як реалізувати відбір cost > threshold для варіанта №21?
```

```text
Як перевірити wheel у чистому середовищі?
```

```text
Які крайові випадки вимагає методичка?
```

### Прийняті пропозиції

Було прийнято:

- окремий `lab06/` (початкова назва каталогу Python-проєкту; у межах Issue #58 перейменовано на `python/`);
- модульну структуру;
- `DataError`;
- strict CSV parsing;
- threshold `500.0`;
- окреме `.venv-wheel`;
- GitHub Actions matrix;
- окремий Python workflow.

### Відхилені або виправлені пропозиції

Під час роботи пропозиції ШІ перевірялися практично.

Зокрема:

- виправлено проблему BOM у `pyproject.toml`;
- видалено `.egg-info` з Git;
- виправлено порядок детермінованого сортування у тесті;
- Ruff використано для фактичного форматування;
- виправлено відсутній `import csv` у тесті;
- PowerShell-автоматизацію створення коду замінено на ручне створення файлів у VS Code за бажаним стилем роботи.

### Власний внесок

Власний внесок автора:

- створення структури проєкту;
- створення та редагування файлів у VS Code;
- виконання локальних команд;
- перевірка фактичних результатів;
- створення Issues;
- робота з Git;
- запуск wheel;
- перевірка CLI;
- перевірка GitHub Actions;
- аналіз та прийняття остаточних рішень.

Усі результати ШІ перевірялися запуском реального коду.

---

## 15. Відповіді на контрольні питання

### 1. Яку роль виконує pyproject.toml у Python-проєкті?

`pyproject.toml` є основним конфігураційним файлом Python-проєкту.

У ньому описуються:

- build system;
- назва пакета;
- версія;
- мінімальна версія Python;
- залежності;
- dev-залежності;
- CLI scripts;
- pytest settings;
- Ruff settings.

У LAB 06 через нього відтворюється середовище та збирається wheel.

---

### 2. Навіщо створюється віртуальне середовище?

Virtual environment ізолює залежності конкретного проєкту від глобального Python.

LAB 06 використовує:

```text
.venv
```

Для перевірки wheel окремо використовується:

```text
.venv-wheel
```

Це дозволяє перевірити, що пакет не залежить випадково від локальних dev-залежностей.

---

### 3. Чому CSV-файл відкривається з newline=""?

`newline=""` передає обробку роздільників рядків самому модулю `csv`.

Це потрібно для коректної роботи quoted та multiline CSV-полів на різних операційних системах.

---

### 4. Які типи повертає csv.DictReader без додаткового перетворення?

`csv.DictReader` повертає словники, в яких назви стовпців є ключами, а значення CSV — рядками.

Наприклад:

```python
{"cost": "350.0"}
```

Тому `cost` потрібно окремо перетворити через:

```python
float()
```

---

### 5. Чому split(",") не є коректним CSV-парсером?

Поле CSV може містити кому всередині лапок:

```csv
"аналізи, повторний контроль"
```

`split(",")` помилково розділить таке поле.

Стандартний модуль `csv` враховує quoting та escaping.

---

### 6. Як відрізняються список, словник і множина?

Список:

```text
list
```

зберігає впорядковану послідовність та допускає повтори.

Словник:

```text
dict
```

зіставляє ключ зі значенням.

Множина:

```text
set
```

зберігає унікальні значення.

У LAB 06 список використовується для записів, словник — для кількості за species, множина — для owner.

---

### 7. Коли comprehension робить код зрозумілішим, а коли краще використати цикл?

Comprehension зручний для короткого прозорого перетворення або фільтрації.

Наприклад:

```python
[record for record in records if float(record["cost"]) > threshold]
```

Якщо логіка має багато умов, побічні ефекти або складну обробку помилок, звичайний цикл читабельніший.

---

### 8. Що містять *args і **kwargs усередині функції?

`*args` збирає додаткові позиційні аргументи в tuple.

У LAB 06:

```text
metrics
```

є tuple назв метрик.

`**kwargs` збирає іменовані аргументи в dict.

У LAB 06:

```text
labels
```

містить назви для результатів.

---

### 9. Чому змінний об'єкт небезпечний як значення за замовчуванням?

Mutable default створюється один раз під час визначення функції.

Якщо функція його змінює, стан може зберігатися між викликами.

Тому безпечніше використовувати immutable значення, наприклад:

```python
threshold: float = 500.0
```

---

### 10. Як raise ... from error зберігає першопричину?

Конструкція:

```python
raise DataError(...) from error
```

створює нову помилку, але зберігає початкову як:

```text
__cause__
```

Наприклад:

```text
ValueError
↓
DataError
```

Це допомагає діагностувати реальну технічну причину.

---

### 11. Чому завантаження, аналіз і запис звіту розділяються на модулі?

Кожен модуль має одну відповідальність.

`loader.py` не формує звіт.

`analysis.py` не відкриває файли.

`reporting.py` не читає CSV.

Це спрощує тестування, підтримку та повторне використання коду.

---

### 12. Яку гарантію дає with під час роботи з файлом?

Контекстний менеджер:

```python
with
```

гарантує закриття файлу після завершення блоку, навіть якщо під час роботи виник виняток.

---

### 13. Чому звіт має формуватися в детермінованому порядку?

Без стабільного порядку множини або словники можуть створювати різний текст.

Це ускладнює:

- тести;
- Git diff;
- порівняння результатів.

У LAB 06 категорії та owners сортуються перед форматуванням.

---

### 14. Які випадки повинні бути перевірені для порожнього CSV?

Потрібно розрізняти:

1. фізично порожній файл;
2. файл із заголовком без записів;
3. порожній результат аналізу після фільтрації.

У LAB 06 всі три випадки мають визначену поведінку.

---

### 15. Чим тест поведінки відрізняється від перевірки внутрішньої реалізації?

Тест поведінки перевіряє зовнішній результат.

Наприклад:

```text
для cost > 500 отримано 3 записи
```

Такий тест не залежить від назви локальної змінної або конкретної структури циклу.

---

### 16. Які файли знаходить pytest?

За стандартними правилами pytest знаходить:

```text
test_*.py
*_test.py
```

та тестові функції:

```text
test_*
```

У LAB 06 використано:

```text
test_loader.py
test_analysis.py
test_reporting.py
test_cli.py
```

---

### 17. Які перевірки виконує ruff?

У LAB 06 використовуються:

```text
ruff check .
```

для lint-перевірок та:

```text
ruff format --check .
```

для перевірки форматування.

Налаштування містяться у `pyproject.toml`.

---

### 18. Які коди завершення має CLI для успіху та очікуваної помилки?

У LAB 06:

```text
0 — успіх
2 — DataError
3 — файлова помилка
```

У pytest окремо перевірено success і error scenarios.

---

### 19. Чому в CI запускаються і тести, і аналізатор, і пакетування?

Ці перевірки відповідають за різні аспекти якості.

`pytest` перевіряє поведінку.

Ruff перевіряє якість і форматування.

`python -m build` перевіряє, що пакет реально можна зібрати.

Wheel artifact показує, що результат збірки доступний для встановлення.

---

### 20. Які дані та результати потрібно задекларувати в REPORT?

У REPORT потрібно зафіксувати:

- тему;
- номер;
- варіант;
- Python та ОС;
- формат CSV;
- типи полів;
- threshold;
- приклад CSV;
- правило порожнього входу;
- модулі;
- алгоритм аналізу;
- помилки;
- CLI-коди;
- повний report;
- pytest;
- Ruff;
- wheel;
- clean installation;
- CI;
- artifact;
- Issues;
- PR;
- використання ШІ;
- Git tag та фінальні посилання.

---

## 16. Висновки

У лабораторній роботі №6 реалізовано окремий Python-етап наскрізного проєкту для предметної області «Ветклініка».

Було створено модулі:

```text
errors.py
loader.py
analysis.py
reporting.py
cli.py
```

CSV читається через:

```text
csv.DictReader
```

із:

```text
UTF-8
newline=""
```

Дані перетворюються з рядкових значень у типізовані:

```text
str
datetime.date
float
```

Використано базові Python-колекції:

```text
list
dict
set
```

та comprehensions.

Для варіанта №21 реалізовано:

```text
cost > 500.0
```

Агрегування:

```text
species → count
```

Множина:

```text
unique owners
```

Основні результати:

```text
середня вартість: 683.33
найдорожчий візит: Рекс — 1200.00
```

Використано:

```text
default parameter
*args
**kwargs
```

Створено власний:

```text
DataError
```

Першопричини зберігаються через:

```text
raise ... from
```

Файловий звіт формується детерміновано та записується через `with`.

CLI працює як:

```text
python -m kzp_lab06.cli
```

та як встановлена команда:

```text
kzp-lab06
```

Локальні результати:

```text
pytest: 28 passed
ruff check: All checks passed
ruff format --check: passed
wheel build: passed
clean wheel install: passed
CLI from wheel: passed
```

GitHub Actions успішно перевірив Python LAB 06 на:

```text
Ubuntu  ✅
Windows ✅
macOS   ✅
```

Поточна версія:

```text
6.0.0
```

Після створення й merge основного Pull Request буде створено фінальний Git tag:

```text
v6.0.0
```

Також після merge до REPORT будуть додані фінальні посилання на основний PR, CI `main`, tag CI та фінальний wheel artifact.

Отримані навички є основою для наступного Python-етапу курсу, де обробку даних можна буде перенести на класи, `@property`, `@dataclass` та спеціальні методи.

## Фінальні результати LAB 06

Лабораторну роботу №6 завершено та інтегровано в гілку `main`.

Pull Request LAB 06:  
https://github.com/markiyansamson/kzp-labs-Samson/pull/56

Після злиття Pull Request виконано GitHub Actions для гілки `main`.

Python LAB 06 CI на `main`:  
https://github.com/markiyansamson/kzp-labs-Samson/actions/runs/45389767873

Wheel artifact на `main`:  
https://github.com/markiyansamson/kzp-labs-Samson/actions/runs/45389767873/artifacts/14918925071

Для лабораторної роботи встановлено версію пакета `6.0.0` та створено Git tag `v6.0.0`.

Git tag `v6.0.0`:  
https://github.com/markiyansamson/kzp-labs-Samson/tree/v6.0.0

Після створення тегу повторно виконано Python CI.

Python LAB 06 CI для `v6.0.0`:  
https://github.com/markiyansamson/kzp-labs-Samson/actions/runs/45390315249

Wheel artifact для `v6.0.0`:  
https://github.com/markiyansamson/kzp-labs-Samson/actions/runs/45390315249/artifacts/14917554492

Підсумкові перевірки:

- `pytest` — 28 tests passed;
- `ruff check .` — успішно;
- `ruff format --check .` — успішно;
- wheel версії `6.0.0` — успішно зібрано та встановлено в окреме середовище;
- CLI — перевірено для успішного та помилкового сценаріїв;
- GitHub Actions — успішно виконано на Ubuntu, Windows та macOS;
- wheel опубліковано як GitHub Actions artifact;
- створено Git tag `v6.0.0`.

## Виправлення повторних зауважень викладача

### Розділення незалежних проєктів (Issue #60)

Java-проєкт лабораторних робіт №1–5 перенесено в незалежну Git-гілку `java`. Python-проєкт лабораторної роботи №6 розміщено в корені окремої гілки, підготовленої для інтеграції в `main`.

Кожен проєкт має власні README.md, REPORT.md, конфігурацію збірки та GitHub Actions. Попередні Git-теги та історію репозиторію збережено.

### Захист від перезапису вхідного CSV (Issue #61)

У модулі `cli.py` реалізовано функцію `_ensure_distinct_paths()`, яка перевіряє вхідний та вихідний шляхи перед обробкою даних.

При виявленні збігу шляхів генерується виняток DataError. CLI виводить відповідне повідомлення та завершується з кодом 2 без перезапису вхідного файла.

До `tests/test_cli.py` додано п'ять регресійних сценаріїв:

- однакові вхідний та вихідний шляхи;
- абсолютний та відносний шляхи до одного файла;
- еквівалентні шляхи з використанням `../`;
- жорстке файлове посилання;
- символічне файлове посилання.

### Результати повторного локального тестування

- pytest: 32 passed, 1 skipped, 0 failed;
- Ruff lint: All checks passed;
- Ruff format: 12 files already formatted;
- збірка wheel: успішно;
- встановлення wheel у чистому середовищі: успішно;
- перевірка захисту CSV: код завершення 2;
- SHA256 вхідного CSV до та після відхилення операції: однакові;
- SHA256 сформованого та попереднього звітів: однакові.

Отримані результати підтверджують усунення дефекту перезапису вхідних даних та збереження попередньої функціональності Python-застосунку.