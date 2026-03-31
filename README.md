# 🌍 GTD Explorer - Interactive Terrorism Data Dashboard

A Streamlit dashboard for exploring 50 years of global terrorism data from the [Global Terrorism Database (GTD)](https://www.start.umd.edu/data-tools/GTD). Built as part of a Data Visualization course at FU Berlin.

It's an open exploration tool. You pick a country, a time range, a group, and see what the data shows.

---

## Screenshots

### Disclaimer - Screen 

![Disclaimer](screenshots/disclaimer.png)

### Country Data

| Incidents | Graphs |
|---|---|
|<img src="screenshots/countryview1.png" width="500"/> | <img src="screenshots/countryview2.png" width="500"/>

### Group Data

| Incidents | Graphs |
|---|---|
|<img src="screenshots/groups1.png" width="500"/> | <img src="screenshots/groups2.png" width="500"/>

## Alternate display options

| Heatmap | Individual Incidents |
|---|---|
|<img src="screenshots/heatmap.png" width="500"/> | <img src="screenshots/individual.png" width="500"/>

---

## Features

**Two main views:**
- **Country View** — zoom into any country, see incidents on the map, and get a breakdown of attack types, active groups, and how things changed over time
- **Group Activity View** — pick up to 5 groups and compare where they operated and when

**Map display options:**
- Clustered markers (scaled by casualties)
- Heatmap (density-based)
- Individual dots with hover details

**Charts per country:**
- Incidents, deaths, and injured on a combined dual-axis timeline
- Attack type breakdown
- Most active groups

**Data transparency:**
- Mandatory disclaimer before the data loads — covering what the dataset is, what it's missing, and what it shouldn't be used for
- Persistent reminder in the sidebar

---

## Dataset

**Global Terrorism Database (GTD), 2021 release**  
By the START consortium, University of Maryland.

| | |
|---|---|
| Coverage | 1970–2020 (1993 excluded) |
| Incidents | 209,706 |
| Variables | 135 per incident |

**The dataset is not included here** — it's around 105 MB and has a non-commercial license. You can download it at [start.umd.edu](https://www.start.umd.edu/data-tools/GTD). Once downloaded, rename it to `globalterrorismdbfull.csv` and drop it in the root folder.

Things worth knowing about the data:
- 1993 is missing entirely (85% data loss that year)
- Bigger, more covered incidents are more likely to appear — there's an inherent media bias
- Data quality is uneven across regions and gets better in later years
- Casualty numbers are left blank when they couldn't be verified

---

## Stack

- [Streamlit](https://streamlit.io/) — app framework
- [Plotly](https://plotly.com/python/) — maps and charts
- [pandas](https://pandas.pydata.org/) — data handling

---

## Running it locally

```bash
git clone https://github.com/Dennues/GTD_Dashboard.git
cd GTD_Dashboard
pip install -r requirements.txt
# add globalterrorismdbfull.csv to the root folder
streamlit run app.py
```

---

## How it was built

The project followed a user-centered process over several weeks.

It started with understanding the dataset and figuring out who would actually use this dashboard. I decided to tailor the dashboard to a broad audience and chose the following groups: researchers studying the causes or patterns of terrorism, government agencies, journalists, security sector professionals, and students. The main challenge was that the GTD is enormous and messy, so the design had to somehow communicate the uncertainty rather than hide it.

Early sketches explored different layouts, but a map-first approach made the most sense given the geographic nature of the data. Two perspectives emerged: one focused on countries, one on groups.

After building a working prototype, a think-aloud study with a few users surfaced some issues concerning the design choices and missing features (see [Think Aloud Study Insights](ThinkAloudStudy/ThinkAloudInsights.pdf)). Those were fixed in the final iteration along with some visual cleanup (dark map, better zoom, unified colors) leading to the presented final version.