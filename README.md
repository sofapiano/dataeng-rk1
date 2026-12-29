# РК №1 — физический план и граф стадий расчёта пар навыков

Вариант 9 «Мобильная разработка». Курс «Инженерия данных».

- **Ноутбук:** [`rk1_pairs_plan.ipynb`](rk1_pairs_plan.ipynb)
- **Скринкаст (6–8 мин):** `<ВСТАВЬ_ССЫЛКУ_НА_ОБЛАКО_ИЛИ_ВИДЕОХОСТИНГ>` *(см. сценарий в [`screencast_script.md`](screencast_script.md))*
- **Код расчёта и данные (ДЗ №6):** https://github.com/sofapiano/dataeng-lab6
- **Артефакты:** [`artifacts/`](artifacts/) — текст планов до/после `toArrow()` и с кэшем, скриншот `DAG Visualization`, топ-10 пар

## Структура репозитория

```text
dataeng-rk1/
├── rk1_pairs_plan.ipynb   # основной ноутбук со всеми шагами (0–8), планом, графом и ответами
├── check_step0.py         # быстрая проверка готовности окружения (Шаг 0) без запуска Spark
├── screencast_script.md   # готовый поминутный сценарий записи скринкаста (Блок 3, 4 балла)
├── artifacts/             # текстовые планы Spark, скриншот DAG Visualization и контрольный CSV
│   ├── plan_before_formatted.txt
│   ├── plan_before_simple.txt
│   ├── plan_all_plans.txt
│   ├── plan_after_formatted.txt
│   ├── plan_cached_formatted.txt
│   ├── dag_job_toarrow.png
│   └── rk1_pairs_top10.csv
├── .gitignore
└── README.md
```

## Как воспроизвести

1. Поднять **RustFS** в Docker (бакет `hh-lake`, порт `9000`, ключи `rustfsadmin` / `rustfsadmin`).
2. Убедиться, что в `dataeng-lab6` настроен `configs/settings.env` (или подходят значения из `configs/settings.example.env`: `JAVA_HOME=D:/tools/jdk21`, `HADOOP_HOME` с `winutils.exe`, `SPARK_DRIVER_MEMORY=1500m`, `SPARK_SHUFFLE_PARTITIONS=8`), а в `catalog.db` есть таблица `silver.vacancies` (4 176 строк, 10 файлов).
3. Проверить готовность одной командой:
   ```powershell
   D:\VSCode-projects\data-eng\dataeng-lab6\.venv\Scripts\python.exe -X utf8 check_step0.py
   ```
4. Открыть `rk1_pairs_plan.ipynb` в VS Code с ядром `.venv` из `dataeng-lab6`, выполнить **Restart Kernel and Run All** (все улики должны быть получены в одном непрерывном запуске!).
5. Пока жива `SparkSession` (не вызывать `spark.stop()`!), открыть `http://127.0.0.1:4040` → **Jobs** → job от `toArrow()` → **DAG Visualization** → сохранить полный скриншот в `artifacts/dag_job_toarrow.png`.
6. Заполнить точные номера узлов плана / стадии / job ID в ответах на 5 вопросов, вставить рабочую ссылку на скринкаст, проверить её в режиме инкогнито и закоммитить ноутбук **вместе с выводами ячеек**.

> Ноутбук работает с таблицей `silver.vacancies` **только на чтение** и не изменяет данные ДЗ №6.
