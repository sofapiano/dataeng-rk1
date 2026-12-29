"""Шаг 0 — быстрая диагностика «сцены» для РК №1 (Вариант 9 «Мобильная разработка»).

Скрипт НИЧЕГО не меняет, НЕ запускает JVM Spark (не тратит память и не создаёт лишних Jobs)
и за ~3 секунды проверяет все 4 пункта Шага 0:
  1. Наличие репозитория dataeng-lab6, файлов src/ и configs/settings*.env
  2. Настройки Java 21 (JAVA_HOME), Hadoop (winutils.exe), память и партиции Spark
  3. Версии библиотек в .venv (pyspark >= 4.0, pyiceberg, pyarrow, boto3)
  4. Доступность RustFS S3 (http://localhost:9000) и бакета hh-lake
  5. Наличие таблицы silver.vacancies в каталоге catalog.db и её статистику
  6. Наличие локальной резервной копии (План Б): data/staging/silver_check/*.parquet
  7. Что импорт `from src.lake import get_spark` проходит без ошибок

Запуск из папки dataeng-rk1 в PowerShell / терминале VS Code:
    D:\\VSCode-projects\\data-eng\\dataeng-lab6\\.venv\\Scripts\\python.exe -X utf8 check_step0.py
"""
from __future__ import annotations

import argparse
import importlib
import sys
import urllib.request
from pathlib import Path

DEFAULT_LAB6 = Path("D:/VSCode-projects/data-eng/dataeng-lab6")
EXPECTED_SILVER_ROWS = 4176


def ok(msg: str) -> None:
    print(f"  [OK]  {msg}")


def warn(msg: str) -> None:
    print(f"  [!]   {msg}")


def fail(msg: str) -> None:
    print(f"  [X]   {msg}")


def main() -> int:
    ap = argparse.ArgumentParser(description="Диагностика Шага 0 для РК №1")
    ap.add_argument(
        "--lab6",
        type=Path,
        default=DEFAULT_LAB6,
        help=f"Путь к репозиторию ДЗ №6 (по умолчанию: {DEFAULT_LAB6})",
    )
    args = ap.parse_args()
    lab6: Path = args.lab6

    print("=" * 72)
    print("ПРОВЕРКА ШАГА 0 (РК №1 — Вариант 9 «Мобильная разработка»)")
    print("=" * 72)

    problems: list[str] = []
    warnings_list: list[str] = []

    # --- 1. Репозиторий dataeng-lab6 и его структура ------------------------
    print("\n1) Проверяем папку dataeng-lab6 и ключевые файлы:")
    if not lab6.is_dir():
        fail(f"Папка ДЗ №6 не найдена: {lab6}")
        print("      Укажи правильный путь через --lab6 D:/путь/к/dataeng-lab6")
        return 1

    ok(f"Папка ДЗ №6 найдена: {lab6}")
    required_lab6 = [
        lab6 / "src" / "config.py",
        lab6 / "src" / "lake.py",
        lab6 / "src" / "stacks.py",
        lab6 / "src" / "variant.py",
        lab6 / "catalog.db",
        lab6 / "configs" / "settings.example.env",
    ]
    for p in required_lab6:
        if p.is_file():
            ok(f"Есть файл: {p.relative_to(lab6)}")
        else:
            fail(f"НЕТ файла: {p.relative_to(lab6)}")
            problems.append(f"Отсутствует {p}")

    env_local = lab6 / "configs" / "settings.env"
    if env_local.is_file():
        ok("Есть локальный файл переопределения: configs/settings.env")
    else:
        warn(
            "configs/settings.env нет — будут использованы значения по умолчанию "
            "из configs/settings.example.env (это нормально, если пути совпадают)"
        )
        warnings_list.append("Используется settings.example.env")

    # --- 2. Подключаем src из dataeng-lab6 и проверяем настройки -------------
    print("\n2) Проверяем настройки (settings) и инструменты Windows (Java 21, winutils):")
    if str(lab6) not in sys.path:
        sys.path.insert(0, str(lab6))

    try:
        from src.config import REPO_ROOT, load_settings
        from src.variant import VARIANT_NUMBER, VARIANT_TITLE

        s = load_settings()
        ok(f"Импортирован src.config (REPO_ROOT = {REPO_ROOT})")
        ok(f"Вариант из src.variant: №{VARIANT_NUMBER} — «{VARIANT_TITLE}»")
    except Exception as exc:
        fail(f"Не удалось загрузить настройки из src.config: {exc}")
        return 1

    print(f"        CATALOG_URI             = {s.catalog_uri}")
    print(f"        WAREHOUSE               = {s.warehouse}")
    print(f"        S3_ENDPOINT             = {s.s3_endpoint} (bucket: {s.s3_bucket})")
    print(f"        JAVA_HOME               = {s.java_home}")
    print(f"        HADOOP_HOME             = {s.hadoop_home}")
    print(f"        SPARK_MASTER            = {s.spark_master}")
    print(f"        SPARK_DRIVER_MEMORY     = {s.spark_driver_memory}")
    print(f"        SPARK_SHUFFLE_PARTITIONS= {s.spark_shuffle_partitions}")

    java_exe = Path(s.java_home) / "bin" / "java.exe"
    winutils_exe = Path(s.hadoop_home) / "bin" / "winutils.exe"
    if java_exe.is_file():
        ok(f"JDK 21 найден: {java_exe}")
    else:
        fail(f"Нет java.exe по пути {java_exe} — проверь JAVA_HOME в configs/settings.env")
        problems.append("Не найден java.exe (JAVA_HOME)")

    if winutils_exe.is_file():
        ok(f"winutils.exe найден: {winutils_exe}")
    else:
        fail(f"Нет winutils.exe по пути {winutils_exe} — проверь HADOOP_HOME")
        problems.append("Не найден winutils.exe (HADOOP_HOME)")

    # --- 3. Версии Python-библиотек -----------------------------------------
    print("\n3) Проверяем версии Python и библиотек:")
    print(f"        Python executable: {sys.executable}")
    print(f"        Python version:    {sys.version.split()[0]}")
    for pkg in ("pyspark", "pyiceberg", "pyarrow", "boto3"):
        try:
            mod = importlib.import_module(pkg)
            ver = getattr(mod, "__version__", "?")
            ok(f"{pkg} == {ver}")
            if pkg == "pyspark":
                major = int(str(ver).split(".")[0])
                if major < 4:
                    warn("Для метода toArrow() из условия РК №1 нужен PySpark 4.x!")
                    warnings_list.append("PySpark < 4.0 (toArrow() может не работать)")
        except Exception as exc:
            fail(f"Не удалось импортировать {pkg}: {exc}")
            problems.append(f"Не импортируется {pkg}")

    # --- 4. Проверка импорта get_spark (без старта JVM!) --------------------
    print("\n4) Проверяем импорт `from src.lake import get_spark` (без запуска JVM):")
    try:
        from src.lake import get_catalog, get_spark, s3_client, table_stats  # noqa: F401

        ok("`from src.lake import get_spark` прошёл без ошибок!")
    except Exception as exc:
        fail(f"Импорт из src.lake упал: {exc}")
        problems.append("Ошибка импорта src.lake")
        return 1

    # --- 5. Проверка локальной резервной копии (План Б) ---------------------
    print("\n5) Проверяем План Б (локальный staging silver_check):")
    plan_b_dir = lab6 / "data" / "staging" / "silver_check"
    plan_b_files = sorted(plan_b_dir.glob("*.parquet")) if plan_b_dir.is_dir() else []
    if plan_b_files:
        size_kb = sum(f.stat().st_size for f in plan_b_files) / 1024
        ok(
            f"План Б доступен: {len(plan_b_files)} Parquet-файл(ов) ({size_kb:.1f} КБ) "
            f"в {plan_b_dir}"
        )
    else:
        warn(
            f"Локальной папки {plan_b_dir} нет (это не страшно, если работает RustFS)"
        )
        warnings_list.append("Нет локальной папки silver_check (План Б)")

    # --- 6. Проверка RustFS S3 (Docker) -------------------------------------
    print("\n6) Проверяем RustFS в Docker (S3-хранилище):")
    rustfs_ok = False
    health_url = s.s3_endpoint.rstrip("/") + "/health"
    try:
        with urllib.request.urlopen(health_url, timeout=3) as resp:
            ok(f"HTTP {health_url} отвечает (статус {resp.status})")
    except Exception as exc:
        warn(f"Эндпоинт {health_url} не ответил ({exc}) — пробую проверить через boto3...")

    try:
        c = s3_client()
        buckets = [b["Name"] for b in c.list_buckets().get("Buckets", [])]
        ok(f"RustFS S3 отвечает! Бакеты: {buckets}")
        if s.s3_bucket in buckets:
            ok(f"Нужный бакет «{s.s3_bucket}» на месте")
            rustfs_ok = True
        else:
            fail(f"Бакета «{s.s3_bucket}» нет в списке бакетов RustFS!")
            problems.append(f"В RustFS нет бакета {s.s3_bucket}")
    except Exception as exc:
        fail(f"Не удалось подключиться к RustFS ({s.s3_endpoint}): {exc}")
        print("\n      Как поднять RustFS в Docker (PowerShell):")
        print("      1. Убедись, что запущен Docker Desktop.")
        print("      2. Посмотри, есть ли уже контейнер rustfs:")
        print("             docker ps -a")
        print("         Если контейнер есть, но остановлен (Exited):")
        print("             docker start rustfs")
        print("         Если контейнера ещё нет вообще:")
        print(
            "             docker run -d --name rustfs -p 9000:9000 -p 9001:9001 "
            "-v rustfs-data:/data "
            '-e RUSTFS_ACCESS_KEY="rustfsadmin" '
            '-e RUSTFS_SECRET_KEY="rustfsadmin" '
            '-e RUSTFS_ADDRESS=":9000" '
            '-e RUSTFS_CONSOLE_ADDRESS=":9001" '
            "-e RUSTFS_CONSOLE_ENABLE=true "
            "rustfs/rustfs:latest /data"
        )
        if plan_b_files:
            print(
                "\n      Напоминание: у тебя ЕСТЬ План Б — локальный staging silver_check! "
                "Если не хочешь возиться с Docker, можно читать его напрямую."
            )
        problems.append("RustFS в Docker не запущен или недоступен")

    # --- 7. Проверка таблицы silver.vacancies в catalog.db ------------------
    print("\n7) Проверяем таблицу silver.vacancies в каталоге Iceberg (catalog.db):")
    try:
        cat = get_catalog()
        tables = list(cat.list_tables("silver"))
        print(f"        Таблицы в неймспейсе silver: {tables}")
        if cat.table_exists("silver.vacancies"):
            silver = cat.load_table("silver.vacancies")
            st = table_stats(silver)
            ok(
                f"Таблица silver.vacancies найдена: {st['rows']} строк, "
                f"{st['files']} файл(ов), {st['bytes'] / 1024:.1f} КБ"
            )
            if st["rows"] == EXPECTED_SILVER_ROWS:
                ok(f"Число строк совпадает с эталоном ДЗ №6 ({EXPECTED_SILVER_ROWS})!")
            else:
                warn(
                    f"Строк {st['rows']}, а в отчёте ДЗ №6 было {EXPECTED_SILVER_ROWS} — "
                    "проверь, не перезаписывалась ли таблица"
                )
            if not rustfs_ok:
                warn(
                    "Метаданные в catalog.db есть, но сами Parquet-файлы лежат в RustFS — "
                    "для чтения через iceberg_to_spark нужно запустить Docker-контейнер RustFS!"
                )
        else:
            fail("В catalog.db нет таблицы silver.vacancies!")
            print(
                "      Нужно сначала выполнить в папке dataeng-lab6: "
                "python -X utf8 02_bronze.py и python -X utf8 03_silver.py"
            )
            problems.append("Таблица silver.vacancies отсутствует в catalog.db")
    except Exception as exc:
        fail(f"Ошибка при обращении к каталогу Iceberg: {exc}")
        problems.append(f"Ошибка catalog.db: {exc}")

    # --- 8. Проверка структуры репозитория dataeng-rk1 ----------------------
    print("\n8) Проверяем текущую папку dataeng-rk1:")
    cwd = Path.cwd()
    nb = cwd / "rk1_pairs_plan.ipynb"
    art = cwd / "artifacts"
    if nb.is_file():
        ok(f"Ноутбук на месте: {nb}")
    else:
        warn(f"В текущей папке ({cwd}) нет файла rk1_pairs_plan.ipynb")
        warnings_list.append("Запускай ноутбук из корня dataeng-rk1")

    if art.is_dir():
        ok(f"Папка артефактов на месте: {art}")
    else:
        warn(f"Папка {art} пока не создана (BOOT-ячейка ноутбука создаст её сама)")

    # --- Итог ---------------------------------------------------------------
    print("\n" + "=" * 72)
    if not problems:
        print("ИТОГ: ВСЁ ЗЕЛЁНОЕ! Шаг 0 готов — можно открывать rk1_pairs_plan.ipynb!")
        if warnings_list:
            print("Небольшие пометки:", "; ".join(warnings_list))
        return 0
    else:
        print("ИТОГ: Есть пункты, которые нужно поправить перед Шагом 1:")
        for i, p in enumerate(problems, 1):
            print(f"  {i}. {p}")
        if plan_b_files:
            print(
                "\nПодсказка: если проблема только в RustFS/Docker, у тебя есть План Б "
                f"({len(plan_b_files)} файлов в {plan_b_dir})."
            )
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
