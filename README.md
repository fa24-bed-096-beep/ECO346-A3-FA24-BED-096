# ECO346-A3-FA24-BED-096

Assignment 3 (Fall 2026) — Data Visualization Techniques for Economists (ECO346, Section B).\
**Student:** FA24-BED-096\
**Focus Country Index ($k$):** 96 — **Italy (`ITA`)**

## Repository Structure

* `code/` — Python scripts for data cleaning, joins, calculations, and mapping
* `figures/` — Exported SVG maps and charts
  * `fig1_5_remittances_2023_equal_earth.svg`
  * `fig2_2_mercator_vs_equal_earth.svg`
  * `fig3_2_change_2013_2023.svg`
  * `fig_bonus_dorling_2023.svg`
* `README.md` — Written answers, summary numbers, and area-share table

---

## Part 1: From a Raw World Bank File to a World Map

### 1.1 Economies and 2023 Coverage

* **Metadata join unmatched codes:** None (`set()`)
* **Economies remaining after removing aggregates:** 217
* **Economies with a 2023 value:** 174

### 1.2 Key Join Comparison (177 Map Units)

| Join Key | Map Units Matched |
| --- | ---: |
| `ISO_A3` | 141 / 177 |
| `ISO_A3_EH` | 143 / 177 |
| `ADM0_A3` | 142 / 177 |

### 1.3 Anti-Joins, Recode Check, and Explanation

* **Best key:** `ISO_A3_EH`
* **Final matched map units (2023):** 143 / 177
* **World Bank 2023 codes not matched on map:** `ABW`, `AND`, `ATG`, `BMU`, `COM`, `CPV`, `CUW`, `CYM`, `DMA`, `FRO`, `GRD`, `HKG`, `KIR`, `KNA`, `LCA`, `MAC`, `MDV`, `MHL`, `MLT`, `MUS`, `NRU`, `PLW`, `SMR`, `STP`, `SXM`, `SYC`, `TON`, `TUV`, `VCT`, `WSM`, `XKX` (e.g., `XKX` is 17.51% of GDP in World Bank data but has no polygon in `world_ne110.gpkg`).

**Explanation (≤ 80 words):**\
`ISO_A3` misses two large countries because Natural Earth codes certain disputed or special-status territories as `-99` in `ISO_A3` while `ISO_A3_EH` resolves them to standard codes. Many map units still lack data because the World Bank series omits non-reporting or sanctioned economies, and numerous small island states, dependencies, or territories (such as `XKX` in `world_ne110.gpkg`) are absent from the 177-unit map layer.

### 1.4 Focus Country (`k = 96`)

* **Country:** Italy (`ITA`)
* **Region / Income Group:** Europe & Central Asia (`ECS`) / High income (`HIC`)
* **2023 Personal Remittances (% of GDP):** `0.585512` (0.59%)
* **Mapped on `ISO_A3_EH`:** Yes

### 1.5 World Map (2023, Equal Earth)

Projection: `EPSG:8857`, Antarctica excluded, sequential palette, no-data areas shown in gray.

![Personal Remittances Received (% of GDP), 2023 — Equal Earth](figures/fig1_5_remittances_2023_equal_earth.svg)

---

## Part 2: Projections Change What a Map Says

### 2.1 Continent Area Shares (%) — Excluding Antarctica

| Continent | Web Mercator (EPSG:3857) | Equal Earth (EPSG:8857) |
| --- | ---: | ---: |
| Africa | 10.2 | 22.2 |
| Asia | 14.4 | 23.1 |
| Europe | 31.1 | 17.1 |
| North America | 34.6 | 18.1 |
| Oceania | 3.3 | 6.3 |
| Seven seas (open ocean) | 0.0 | 0.0 |
| South America | 6.4 | 13.2 |

### 2.2 Side-by-Side Comparison

![Web Mercator vs Equal Earth Comparison](figures/fig2_2_mercator_vs_equal_earth.svg)

### 2.3 Projection Choice (≤ 100 words)

A choropleth should use Equal Earth (EPSG:8857) rather than Web Mercator (EPSG:3857). Web Mercator inflates high-latitude areas, making Europe 31.1% of mapped area versus 17.1% in Equal Earth, while shrinking Africa from 22.2% to 10.2%. Because choropleths encode values across polygon area, area distortion visually overweights temperate countries and underweights tropical ones. Equal Earth preserves relative areas, so color fills represent economies in fairer proportion.

---

## Part 3: Mapping Change (2013 to 2023)

### 3.1 Summary Statistics (Percentage Points of GDP, 2023 minus 2013)

* **Map units with a change:** 140
* **Economies showing a fall (< 0):** 72
* **Largest rise:** `NIC` (+16.34 pp)
* **Largest fall:** `ARM` (-13.32 pp)
* **Focus country (`ITA`):** +0.1467 pp (+0.15 pp)

### 3.2 Diverging Map

Diverging palette centered at zero with symmetric limits.

![Change in Personal Remittances (% of GDP), 2013 to 2023](figures/fig3_2_change_2013_2023.svg)

### 3.3 Diverging Scale Rationale (≤ 80 words)

Zero must be the midpoint so increases and decreases have distinct hues and near-zero changes remain visually neutral rather than misread as gains or losses. If the two sides of the scale have unequal lengths, zero shifts off-center and color intensity stops matching magnitude: a compressed side exaggerates small changes while a stretched side mutes large ones, distorting cross-country comparisons.

---

## Bonus: Dorling-Style Cartogram (2023)

169 circles plotted using 2023 population from `wdi_multi.csv`.

![Dorling-Style Cartogram of 2023 Remittances](figures/fig_bonus_dorling_2023.svg)

**Explanation (≤ 80 words):**\
Sizing circles by 2023 population highlights large economies whose remittance shares look visually modest on a standard map, while shrinking small or sparsely populated countries that sit near the top of percentage-of-GDP rankings. It exposes the gap between macroeconomic dependence and demographic scale.