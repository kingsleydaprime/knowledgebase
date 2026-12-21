---
id: 5c922cc9-5642-4166-ab17-a26c0e137c60
---

# Data Visualization

**Data visualization is showing data as charts so that people can understand it quickly and correctly.**

## What data visualization is
<!-- bite: e5e86820-69e3-45b3-a0be-17fb8c478f15 -->

What makes a chart good? It's the right chart for the question, and it doesn't mislead anyone. You see both done well and done badly every day: in the charts on news sites, in bank apps and in school result summaries.

## Choosing the right chart
<!-- bite: 2944a89e-f648-4467-bd08-262eca318652 -->

The most common mistake is picking a chart type by habit rather than by what you're trying to show. Match the chart to the **question**:

| You want to show… | Use |
|---|---|
| **Comparison** across categories | bar chart (horizontal if many/long labels) |
| **Trend** over time | line chart |
| **Distribution** of one variable | histogram, box plot, violin plot |
| **Relationship** between two numerics | scatter plot |
| **Correlation** across many variables | heatmap |
| **Composition** (parts of a whole) | stacked bar — **rarely** a pie chart |
| **Drop-off through stages** | funnel chart |

Some hard-won specifics: **pie charts are usually a bad choice** (humans compare angles poorly — a bar chart almost always reads better); **dual y-axes mislead** (they let you imply a relationship by arbitrary scaling); and for distributions, a **box or violin plot** shows spread and outliers a bar-of-averages hides.

## The libraries and tools
<!-- bite: 3f69cfc4-7908-4622-98cb-2dbf6bc754f8 -->

- **Matplotlib** — the Python foundation; total control, verbose. Everything else sits on it.
- **Seaborn** — statistical plotting on top of Matplotlib; beautiful defaults, one-liners for common EDA charts. The everyday EDA tool.
- **Plotly / Bokeh / Altair** — interactive charts (hover, zoom), good for dashboards and notebooks.
- **ggplot2** (R) — the "grammar of graphics" reference implementation; many data scientists prefer R specifically for it.
- **BI tools** — **Tableau**, **Power BI**, Looker: drag-and-drop dashboards for business stakeholders, no code. Even **Excel** (pivot tables, charts) is a real reporting tool for analysts. These are how findings reach non-technical decision-makers.

```python
import seaborn as sns
sns.histplot(df["income"])                  # distribution
sns.scatterplot(data=df, x="age", y="spend") # relationship
sns.heatmap(df.corr(), annot=True)           # correlation matrix
```

## The grammar of graphics
<!-- bite: b4cb61ea-a7b4-4da8-85c0-ba9618617de8 -->

The idea (from Leland Wilkinson, realized in ggplot2 and Altair) that any chart decomposes into layers: **data** → **mappings** of variables to visual channels (x, y, color, size, shape) → **geometry** (points, bars, lines) → scales and facets. Thinking this way — "which variable maps to which channel?" — is more powerful than memorizing chart types, and it's why faceting (small multiples: the same chart repeated per subgroup) is often clearer than cramming everything into one busy plot.

## Communicating honestly
<!-- bite: 07383a15-1b47-40b1-adf5-99fc0ca29af9 -->

Visualization is uniquely easy to mislead with — sometimes accidentally, sometimes not. The integrity rules:

- **Don't truncate the y-axis** to exaggerate a difference (start bar charts at zero). A tiny change made to look huge is the most common deceptive chart.
- **Avoid chartjunk** — 3D effects, heavy gridlines, decoration. Maximize the "data-ink ratio" (Tufte): every mark should carry information.
- **Label directly, minimize legends**, and let the title state the *takeaway* ("Conversion rose 3% after launch"), not just the variables ("Conversion over time").
- **Use color intentionally** — for meaning, not decoration; keep palettes **colorblind-safe** (~8% of men are red-green colorblind), and use sequential/diverging palettes appropriately (never a rainbow for ordered data).
- **Show uncertainty** — error bars / confidence bands, so a [[data-science/03-inferential-statistics|noisy estimate]] isn't read as exact.

The goal is the same as the whole role: help someone reach a *correct* conclusion quickly. A chart that's pretty but misleading is worse than no chart.

## Related
<!-- bite: 74455df5-3b1d-4c7d-a546-5754eb211ee7 -->
- [[data-science/04-exploratory-data-analysis|Exploratory Data Analysis]] — visualization as an exploration tool
- [[data-science/01-the-data-scientist-role|The Data Scientist Role]] — communication as half the job
- [[data-science/02-descriptive-statistics|Descriptive Statistics]] — Anscombe's quartet, why you must plot, not just summarize

## About this lesson
<!-- bite: 25a878af-aa85-46eb-85f6-5a48159c8d3e -->

**Level:** reference. **Covers:** from the roadmap.sh `data-analyst`/`ai-data-scientist` roadmaps. Two jobs: **exploring** data (charts for yourself, during [[data-science/04-exploratory-data-analysis|EDA]]) and **communicating** findings (charts for others, the [[data-science/01-the-data-scientist-role|deliverable]]). Getting these right is a large part of a data scientist's actual impact.
