"""Read-only проверка готовности к РК1. Ничего не создаёт, не пишет, не удаляет."""
import sys, subprocess
from pathlib import Path

LAB6 = Path("D:/VSCode-projects/data-eng/dataeng-lab6")
sys.path.insert(0, str(LAB6))

print("=== 1. Интерпретатор и библиотеки ===")
print("python:", sys.executable, "|", sys.version.split()[0])
for mod in ("pyspark", "pyiceberg", "pyarrow", "boto3", "pandas", "sqlalchemy"):
    try:
        m = __import__(mod)
        print(f"  OK  {mod:11}", getattr(m, "__version__", "?"))
    except Exception as e:
        print(f"  !!  {mod:11}", type(e).__name__, e)

print("\n=== 2. Конфиг и пути ===")
from src.config import load_settings, REPO_ROOT
s = load_settings()
print("REPO_ROOT:", REPO_ROOT)
for label, p in [("java.exe", Path(s.java_home) / "bin" / "java.exe"),
                 ("winutils.exe", Path(s.hadoop_home) / "bin" / "winutils.exe"),
                 ("catalog.db", Path(s.catalog_uri.replace("sqlite:///", ""))),
                 ("input_csv", Path(s.input_csv))]:
    print(f"  {'OK ' if p.is_file() else '!! '} {label:12} {p}")
try:
    out = subprocess.run([str(Path(s.java_home) / "bin" / "java.exe"), "-version"],
                         capture_output=True, text=True)
    print("  java:", (out.stderr or out.stdout).splitlines()[0])
except Exception as e:
    print("  !! java:", e)
print("  spark:", s.spark_master, "| driver", s.spark_driver_memory,
      "| shuffle.partitions", s.spark_shuffle_partitions)

print("\n=== 3. Хранилище (RustFS) ===")
try:
    from src.lake import s3_client
    c = s3_client()
    print("  OK  бакеты:", [b["Name"] for b in c.list_buckets().get("Buckets", [])])
    objs = c.list_objects_v2(Bucket=s.s3_bucket, Prefix="lake6/").get("Contents", [])
    print("  OK  объектов под lake6/:", len(objs))
except Exception as e:
    print("  !!", type(e).__name__, str(e)[:300])

print("\n=== 4. Каталог и silver (по метаданным, данные не читаем) ===")
try:
    from src.lake import get_catalog
    cat = get_catalog()
    print("  OK  namespaces:", cat.list_namespaces())
    for ns in ("bronze", "silver", "gold"):
        print(f"  {ns}:", cat.list_tables(ns))
    t = cat.load_table("silver.vacancies")
    print("  OK  silver строк:", sum(f["record_count"] for f in t.inspect.files().to_pylist()))
except Exception as e:
    print("  !!", type(e).__name__, str(e)[:300])

print("\n=== 5. Локальный staging (наш план Б) ===")
st = REPO_ROOT / "data" / "staging"
if st.is_dir():
    import pyarrow.parquet as pq
    for d in sorted(st.iterdir()):
        files = sorted(d.glob("*.parquet"))
        rows = sum(pq.ParquetFile(f).metadata.num_rows for f in files) if files else 0
        cols = pq.ParquetFile(files[0]).schema_arrow.names if files else []
        print(f"  {d.name:14} файлов={len(files):3} строк={rows:7} колонок={len(cols)}")
        if d.name in ("gold_read", "verify_read"):
            print("      колонки:", cols)
else:
    print("  !! каталога data/staging нет")