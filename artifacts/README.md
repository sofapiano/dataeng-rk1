# Артефакты РК №1

После запуска `rk1_pairs_plan.ipynb` на твоём компьютере в этой папке появятся файлы **из одного прогона**:

1. `plan_before_formatted.txt` — физический план расчёта пар **до** `toArrow()` (`explain(mode="formatted")`, с пронумерованными узлами `(1)`, `(2)`... и `isFinalPlan=false`).
2. `plan_before_simple.txt` — обычный `explain()` до вычислений (видно звёздочки `*(1)`, `*(2)` — WholeStageCodegen).
3. `plan_all_plans.txt` — `explain(True)`: все 4 плана Catalyst (Parsed → Analyzed → Optimized → Physical).
4. `plan_after_formatted.txt` — физический план **после** `toArrow()` (`isFinalPlan=true` — финальная версия после AQE).
5. `plan_cached_formatted.txt` — физический план в эксперименте с кэшем (`InMemoryTableScan` / `InMemoryRelation`).
6. `dag_job_toarrow.png` — полный скриншот раздела **DAG Visualization** (вкладка **Jobs** → job от `toArrow()`) из Spark UI `http://127.0.0.1:4040`.
7. `rk1_pairs_top10.csv` — топ-10 пар навыков по числу вакансий (контрольная сверка с ДЗ №6).
