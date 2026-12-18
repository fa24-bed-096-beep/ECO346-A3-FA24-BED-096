# ECO346-A3-FA24-BED-096

Assignment 3 (Fall 2026), Data Visualization Techniques for Economists (ECO346, Section B).\
**Student:** FA24-BED-096\
**Focus country index (k):** 96, **Italy (`ITA`)**

## Repository structure

* `code/a3.py`: Python script (reads every file from the course repository, makes all numbers and figures)
* `figures/`: SVG maps
  * `q1_map_equal_earth.svg`
  * `q2_mercator_vs_equal_earth.svg`
  * `q3_change_map.svg`
  * `bonus_dorling.svg`
* `README.md`: numbers and written answers

---

## Question 1: From a raw World Bank file to a world map

### 1.1 Economies and 2023 coverage

* Metadata join: 17,490 of 17,556 country-year rows matched (the unmatched rows are the aggregates, which have no Region)
* Economies remaining after removing aggregates: **217**
* Economies with a 2023 value: **174**

### 1.2 Join on three keys (177 map units)

| Join key | Map units with a value |
| --- | ---: |
| `ISO_A3` | 141 |
| `ISO_A3_EH` | 143 |
| `ADM0_A3` | 142 |

### 1.3 Anti-joins, recode and explanation

* Best key: `ISO_A3_EH`
* Recoded unit: **Kosovo** (key `-99` on the map, `XKX` in the World Bank data)
* Final map units with a value: **144 / 177**
* World Bank 2023 codes with no map unit (after the recode): ABW, AND, ATG, BMU, COM, CPV, CUW, CYM, DMA, FRO, GRD, HKG, KIR, KNA, LCA, MAC, MDV, MHL, MLT, MUS, NRU, PLW, SMR, STP, SXM, SYC, TON, TUV, VCT, WSM

**Explanation (max 80 words):**\
`ISO_A3` misses two large countries, France and Norway, because Natural Earth stores `-99` in `ISO_A3` for them, while `ISO_A3_EH` holds their proper codes. Many map units still have no value because the 110m map layer has no polygons for many small island states, dependencies and territories, and some units, such as Cuba, Taiwan or Iran, have no 2023 value in the World Bank series.

### 1.4 Focus country

* Country: Italy (`ITA`), Europe & Central Asia, high income
* 2023 personal remittances received: **0.59% of GDP** (0.5855)
* Has a map unit after the join: **Yes**

### 1.5 World map (2023, Equal Earth)

Projection: Equal Earth (EPSG:8857), Antarctica left out, sequential palette, gray = no data.

![Personal remittances received (% of GDP), 2023](figures/q1_map_equal_earth.svg)

---

## Question 2: Projections change what a map says

### 2.1 Continent share of total area (%), Antarctica excluded

| Continent | Web Mercator (EPSG:3857) | Equal Earth (EPSG:8857) |
| --- | ---: | ---: |
| Africa | 10.2 | 22.2 |
| Asia | 14.4 | 23.1 |
| Europe | 31.1 | 17.1 |
| North America | 34.6 | 18.1 |
| Oceania | 3.3 | 6.3 |
| Seven seas (open ocean) | 0.0 | 0.0 |
| South America | 6.4 | 13.2 |

### 2.2 Web Mercator beside Equal Earth

![Web Mercator vs Equal Earth](figures/q2_mercator_vs_equal_earth.svg)

### 2.3 Which projection for a choropleth (max 100 words)

A choropleth should use Equal Earth (EPSG:8857) rather than Web Mercator (EPSG:3857). Web Mercator inflates high-latitude areas, making Europe 31.1% of mapped area versus 17.1% in Equal Earth, while shrinking Africa from 22.2% to 10.2%. Because choropleths encode values across polygon area, area distortion visually overweights temperate countries and underweights tropical ones. Equal Earth preserves relative areas, so color fills represent economies in fairer proportion.

---

## Question 3: Mapping change (2013 to 2023)

### 3.1 Numbers (percentage points of GDP, 2023 minus 2013)

* Countries on the map with a change: **141** (167 economies in total)
* Countries on the map showing a fall: **57** (72 among all 167 economies)
* Largest rise: **Nicaragua**, +16.34 pp
* Largest fall: **Armenia**, -13.32 pp
* Focus country (Italy): **+0.15 pp**

### 3.2 Diverging map

Diverging palette, midpoint zero, symmetric limits.

![Change in remittances received, 2013 to 2023](figures/q3_change_map.svg)

### 3.3 Why the midpoint is zero (max 80 words)

Zero must be the midpoint so increases and decreases have distinct hues and near-zero changes remain visually neutral rather than misread as gains or losses. If the two sides of the scale have unequal lengths, zero shifts off-center and color intensity stops matching magnitude: a compressed side exaggerates small changes while a stretched side mutes large ones, distorting cross-country comparisons.

---

## Bonus: Dorling cartogram (2023)

Circles are sized by 2023 population (`wdi_multi.csv`), colored by remittances (% of GDP), and packed so they do not overlap.

![Dorling cartogram](figures/bonus_dorling.svg)

**What it shows (max 80 words):**\
Sizing circles by 2023 population highlights large economies whose remittance shares look visually modest on a standard map, while shrinking small or sparsely populated countries that sit near the top of percentage-of-GDP rankings. It exposes the gap between macroeconomic dependence and demographic scale.
