# ОКИТ. Задание 6

Нужны Python 3.12 и Java 25. Из корня проекта выполните:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt -r requirements-analysis.txt
python scripts/run_checks.py
```

Системные тесты поднимают сервер из `server/` на свободном локальном порту. Для
использования уже запущенного сервера укажите его адрес в `SERVER_URL`.

[Аналитический отчёт](REPORT.md) ссылается на исходные логи в `evidence/`.
Фактический отчёт формируется в `static-analysis-report.md`. GitHub Actions
показывает его в Summary и публикует как artifact `static-analysis-report`.
