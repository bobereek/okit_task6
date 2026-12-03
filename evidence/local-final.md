# Результаты статического анализа и тестов

Python 3.12.16

## 1. Black

Код выхода: **0**

```text
$ black --check --diff .
All done! ✨ 🍰 ✨
18 files would be left unchanged.
```

## 2. Flake8

Код выхода: **0**

```text
$ flake8 src --extend-ignore=CCR001
(нет вывода)
```

## 3. Когнитивная сложность

Код выхода: **0**

```text
$ flake8 src --select=CCR001 --max-cognitive-complexity=7
(нет вывода)
```

## 4. Pyrefly

Код выхода: **0**

```text
$ pyrefly check
 INFO Checking project configured at `./pyrefly.toml`
 INFO 0 errors
```

## 5. Vulture

Код выхода: **0**

```text
$ vulture src vulture_whitelist.py
(нет вывода)
```

## 6. Bandit

Код выхода: **0**

```text
$ bandit -r src
[main]	INFO	profile include tests: None
[main]	INFO	profile exclude tests: None
[main]	INFO	cli include tests: None
[main]	INFO	cli exclude tests: None
[main]	INFO	running on Python 3.12.16
Run started:2026-12-03 15:30:04.369261+00:00

Test results:
	No issues identified.

Code scanned:
	Total lines of code: 546
	Total lines skipped (#nosec): 0
	Total potential issues skipped due to specifically being disabled (e.g., #nosec BXXX): 2

Run metrics:
	Total issues (by severity):
		Undefined: 0
		Low: 0
		Medium: 0
		High: 0
	Total issues (by confidence):
		Undefined: 0
		Low: 0
		Medium: 0
		High: 0
Files skipped (0):
```

## 7. Pytest

Код выхода: **0**

```text
$ pytest -q
.......................................................................  [100%]
71 passed in 7.87s
```
