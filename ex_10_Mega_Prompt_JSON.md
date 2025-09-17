Você deve analisar o conteúdo do CSV fornecido e retornar **apenas** um **JSON válido** com as análises solicitadas.

### Objetivos da resposta

1. Calcular estatísticas de idade (média, mínima, máxima) e **distribuição por faixas**: `[0-24]`, `[25-34]`, `[35-44]`, `[45-54]`, `55+`.
2. Calcular métricas de receita: `total_mrr`, `mrr_por_plano`, `arpu_por_plano` (ARPU = média de MRR por usuário do plano).
3. Contagens por `plano` e por `pais`.
4. **Top 5** usuários por `mrr` (id, username, plano, mrr).
5. Taxa de **ativos** vs **inativos** (`is_active`), e **distribuição de recência de login** em buckets (em dias): `0-7`, `8-30`, `31-90`, `>90`.
6. **Cohort simples por ano de signup** (`signup_date` → ano).
7. **Frequência de tags** (campo `tags` separado por `;`, ignorar vazias; contar ocorrência por tag).
8. **Qualidade de dados**: linhas inválidas (ex.: `age` não numérico, `mrr` não numérico, datas inválidas) com os motivos; e usernames duplicados (case-insensitive), mantendo apenas a primeira ocorrência como válida no restante das métricas.

### Regras e Restrições

* **Saída deve ser exclusivamente JSON**, sem texto adicional.
* Ignore linhas inválidas **apenas** nas métricas; reporte-as em `data_quality.invalid_rows`.
* Datas estão em ISO `YYYY-MM-DD`. Calcule “dias desde o último login” considerando **hoje como 2025-09-16**.
* `is_active` aceita `true/false` (case-insensitive). Qualquer outro valor torna a linha inválida.
* `mrr` é numérico (ponto como separador decimal). Valores vazios ou não numéricos tornam a linha inválida.
* `country` use como está (não normalizar).
* Para username duplicado (ignorando caixa), **considere apenas a primeira linha válida** para as métricas; as duplicatas vão para `data_quality.duplicates`.

### Entrada (CSV)

```csv
id,username,age,country,signup_date,last_login,plan,is_active,mrr,tags
1,Ana,25,Brazil,2023-01-10,2025-09-10,Free,true,0,learning;mobile
2,Bob,34,USA,2022-11-05,2025-09-14,Pro,true,39.9,etl;analytics
3,Carlos,29,Brazil,2024-03-22,2025-08-01,Pro,false,29.9,analytics
4,Daniela,42,Portugal,2021-07-19,2025-07-30,Enterprise,true,120.0,security;gdpr
5,Erick,37,USA,2022-04-03,2025-09-12,Pro,true,29.9,devops
6,Fernanda,45,Brazil,2020-12-11,2025-06-01,Enterprise,false,200.0,mlops;security
7,Gustavo,41,Brazil,2023-09-09,2025-09-15,Pro,true,49.0,analytics
8,Helena,39,Spain,2024-02-14,2025-09-01,Free,true,0,learning
9,Igor,50,USA,2019-05-27,2025-03-03,Enterprise,false,300.0,governance;gdpr
10,Juliana,28,Portugal,2025-01-05,2025-09-13,Pro,true,35.0,etl
11,Karen,33,USA,2023-05-21,2025-08-28,Free,false,0,
12,Lucas,47,Brazil,2021-10-10,2025-08-15,Enterprise,true,150.0,mlops
13,Mariana,36,Brazil,2024-06-18,2025-09-10,Pro,true,29.9,analytics;mobile
14,Nelson,44,USA,2020-02-29,2025-07-20,Pro,false,19.0,security
15,Olivia,31,Spain,2022-09-01,2025-09-16,Free,true,0,learning
16,Paulo,52,Brazil,2018-11-30,2024-12-31,Enterprise,false,500.0,governance
17,Quintino,27,Brazil,2025-07-07,2025-09-15,Free,true,0,
18,Rafaela,49,Portugal,2023-03-03,2025-09-10,Enterprise,true,250.0,gdpr
19,Sergio,38,USA,2022-10-10,2025-09-02,Pro,true,45.0,devops
20,Tatiana,40,Spain,2024-01-20,2025-06-30,Pro,false,25.0,etl
21,ana,26,Brazil,2024-08-08,2025-09-12,Free,true,0,learning   # duplicate username (case-insensitive)
22,Bruno,,Brazil,2023-02-02,2025-09-10,Pro,true,29.9,analytics  # invalid age
23,Chiara,35,Italy,2024-04-04,2025-09-09,Pro,TRUE,39.0,etl
24,Dario,notanumber,Italy,2024-05-05,2025-09-01,Free,false,0,            # invalid age
25,Elisa,32,USA,2025-02-02,2025-09-14,Enterprise,true,180.0,security;mlops
26,Fabio,43,Brazil,2023-12-12,2025-09-08,Pro,false,xx,analytics         # invalid mrr
27,Giulia,37,Italy,2022-06-06,2025-08-20,Free,false,0,learning
28,Hugo,46,Spain,2020-03-03,2023-09-01,Enterprise,false,220.0,gdpr
29,Ines,41,Portugal,2021-01-01,2025-09-15,Pro,true,55.0,analytics;etl
30,Jane,30,USA,2023-03-15,2025-09-10,Free,true,0,
```

### Saída esperada (exemplo)

> Observação: valores numéricos abaixo são ilustrativos para demonstrar o **formato** e o **nível de detalhe** esperado.

```json
{
  "meta": {
    "generated_at": "2025-09-16",
    "source_type": "csv",
    "total_rows_input": 30,
    "total_rows_valid": 26,
    "total_rows_invalid": 4,
    "deduplicated_usernames": 1
  },
  "totals": {
    "total_users": 26,
    "total_active": 15,
    "total_inactive": 11,
    "active_rate": 0.58
  },
  "age": {
    "stats": {
      "average": 38.8,
      "min": 25,
      "max": 52
    },
    "buckets": {
      "0_24": 0,
      "25_34": 9,
      "35_44": 9,
      "45_54": 6,
      "55_plus": 2
    }
  },
  "plans": {
    "counts": {
      "Free": 7,
      "Pro": 11,
      "Enterprise": 8
    },
    "mrr_by_plan": {
      "Free": 0.0,
      "Pro": 397.6,
      "Enterprise": 1920.0
    },
    "arpu_by_plan": {
      "Free": 0.0,
      "Pro": 36.15,
      "Enterprise": 240.0
    }
  },
  "geography": {
    "by_country": {
      "Brazil": 9,
      "USA": 8,
      "Portugal": 4,
      "Spain": 4,
      "Italy": 3
    }
  },
  "revenue": {
    "total_mrr": 2317.6,
    "top_5_users_by_mrr": [
      { "id": 16, "username": "Paulo", "plan": "Enterprise", "mrr": 500.0 },
      { "id": 9,  "username": "Igor",  "plan": "Enterprise", "mrr": 300.0 },
      { "id": 18, "username": "Rafaela","plan": "Enterprise", "mrr": 250.0 },
      { "id": 28, "username": "Hugo",  "plan": "Enterprise", "mrr": 220.0 },
      { "id": 25, "username": "Elisa", "plan": "Enterprise", "mrr": 180.0 }
    ]
  },
  "activity": {
    "last_login_buckets_days": {
      "0_7": 9,
      "8_30": 10,
      "31_90": 5,
      "gt_90": 2
    }
  },
  "cohorts": {
    "by_signup_year": {
      "2018": 1,
      "2019": 1,
      "2020": 2,
      "2021": 3,
      "2022": 4,
      "2023": 7,
      "2024": 6,
      "2025": 2
    }
  },
  "tags": {
    "top_tags": [
      { "tag": "analytics", "count": 7 },
      { "tag": "learning",  "count": 5 },
      { "tag": "gdpr",      "count": 4 },
      { "tag": "security",  "count": 4 },
      { "tag": "mlops",     "count": 3 },
      { "tag": "etl",       "count": 5 },
      { "tag": "devops",    "count": 2 },
      { "tag": "governance","count": 2 },
      { "tag": "mobile",    "count": 2 }
    ]
  },
  "data_quality": {
    "duplicates": [
      { "username": "ana", "kept_id": 1, "ignored_id": 21, "reason": "duplicate username (case-insensitive)" }
    ],
    "invalid_rows": [
      { "row_id": 22, "reason": "invalid age" },
      { "row_id": 24, "reason": "invalid age" },
      { "row_id": 26, "reason": "invalid mrr" },
      { "row_id": 21, "reason": "duplicate username" }
    ]
  }
}