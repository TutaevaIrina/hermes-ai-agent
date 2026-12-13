import duckdb
import pandas as pd
import numpy as np
import matplotlib as mpl
import seaborn as sns
import matplotlib.pyplot as plt

sns.set_theme(style="whitegrid")

PARQUET = "/opt/data/cache/scratch/radzaehlung.parquet"
OUT_PNG = "/opt/data/ab4_radzaehlung/ab4_ana04_heatmap.png"

con = duckdb.connect()

# Alle Jahre (2015-2023), alle Zählstellen, beide Richtungen
sql = f"""
with basis as (
  select
    extract(isodow from zp) as wochentag,
    extract(hour   from zp) as stunde,
    case
      when extract(hour from zp) between 0 and 5  then 'Nacht'
      when extract(hour from zp) between 7 and 18 then 'Tag'
      when extract(hour from zp) between 19 and 23 then 'Abend'
      else null
    end as zeitraum,
    anzahl
  from '{PARQUET}'
  where anzahl is not null
)
select
  wochentag,
  zeitraum,
  sum(anzahl) as summe
from basis
where zeitraum is not null
group by wochentag, zeitraum
order by wochentag, zeitraum
"""
df = con.sql(sql).df()

tag_names = {1: "Mo", 2: "Di", 3: "Mi", 4: "Do", 5: "Fr", 6: "Sa", 7: "So"}
df["tag"] = df["wochentag"].map(tag_names)

total = df["summe"].sum()
df["anteil"] = df["summe"] / total * 100.0

# Pivot: X = Tag, Y = Zeitraum (Reihenfolge wie im Arbeitsblatt: Nacht, Abend, Tag)
pivot = df.pivot_table(index="zeitraum", columns="tag", values="anteil", aggfunc="first")
pivot = pivot[["Mo", "Di", "Mi", "Do", "Fr", "Sa", "So"]]
pivot = pivot.loc[["Nacht", "Abend", "Tag"]]

# Kontrolle: Summen je Tag und je Zeitraum
col_sums = pivot.sum(axis=0)
row_sums = pivot.sum(axis=1)
print("=== Anteile in % (alle Jahre 2015-2023, alle Zählstellen) ===")
print(pivot.round(2).to_string())
print("\nSumme je Wochentag (Spalten):")
print(col_sums.round(2).to_string())
print("\nSumme je Zeitraum (Zeilen):")
print(row_sums.round(2).to_string())
print(f"\nGesamtsumme: {pivot.values.sum():.2f} %  (6-Uhr-Stunde gehört zu keinem Zeitraum)")

# Zusätzlich: Anteil der jeweiligen Tagessumme (jeder Wochentag = 100 %)
piv_raw = df.pivot_table(index="zeitraum", columns="tag", values="summe", aggfunc="first")
piv_raw = piv_raw[["Mo", "Di", "Mi", "Do", "Fr", "Sa", "So"]].loc[["Nacht", "Abend", "Tag"]]
pct_col = piv_raw.div(piv_raw.sum(axis=0), axis=1) * 100.0
print("\n=== Kontrolle: Verteilung auf die Zeiträume je Wochentag (Spalte = 100 %) ===")
print(pct_col.round(2).to_string())

# ---------- Heatmap ----------
fig, ax = plt.subplots(figsize=(10, 4.2))
sns.heatmap(
    pivot,
    annot=True,
    fmt=".1f",
    cmap="crest",
    linewidths=1.5,
    linecolor="white",
    cbar_kws={"label": "Anteil in %"},
    annot_kws={"size": 12},
    ax=ax,
)
# Prozentzeichen in die Annotations
for text in ax.texts:
    text.set_text(f"{text.get_text()}%")

ax.set_title("Prozentuale Verteilung der Raddurchfahrten\nje Wochentag und Zeitraum (alle Jahre, alle Zählstellen)", pad=12)
ax.set_xlabel("Tag")
ax.set_ylabel("Zeitraum")
ax.set_yticklabels(["Nacht (0–6 Uhr)", "Abend (19–23 Uhr)", "Tag (7–18 Uhr)"], rotation=0)
plt.setp(ax.get_xticklabels(), rotation=0)
plt.tight_layout()
fig.savefig(OUT_PNG, dpi=150)
print(f"\nGespeichert: {OUT_PNG}")
