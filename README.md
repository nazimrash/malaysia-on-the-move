# Malaysia on the Move

**Which services get busier on weekends?** Across 12 Malaysian public transport services, average daily trips fell by nearly a third on weekends. Three rail services moved in the opposite direction.

[Download the interactive dashboard](https://github.com/nazimrash/malaysia-on-the-move/raw/refs/heads/main/index.html) · [Tableau workbook](https://github.com/nazimrash/malaysia-on-the-move/raw/refs/heads/main/Malaysia-on-the-Move.twbx) · [Daily data](ridership.csv)

![Browser dashboard showing 421.87 million trips from January through November 2026, monthly trends, weekday patterns and service rankings](preview.png)

## Explore the data

Download **index.html** and open it in a browser. It works offline. Click **KTM Intercity** in the ranking, then compare it with **MRT Kajang**. Change the year to see whether the weekend pattern persists. The ranking stays visible for context as the other charts update.

The companion **Tableau** workbook includes three worksheets and a dashboard. The monthly view has service, period and schedule controls. For a common selection across charts, use the filter menu and choose *Apply to Worksheets → All Using This Data Source*. The package includes a Tableau Hyper extract checked against all 12,036 source rows. Rendering in Tableau Desktop is unverified. The screenshot above shows the browser edition.

## What changed?

Each period covers January through November. The extra day in 2024 makes daily averages especially useful.

| Year | Recorded trips | Trips per day | Weekday average | Weekend average |
|---|---:|---:|---:|---:|
| 2024 | 381,538,583 | 1,138,921 | 1,246,095 | 868,165 |
| 2025 | 410,887,597 | 1,230,202 | 1,356,631 | 916,765 |
| 2026 | 421,868,129 | 1,263,078 | 1,391,568 | 944,532 |

- **Growth slowed.** Daily trips grew 8.0% in 2025 and 2.7% in 2026.
- **The lead changed hands.** LRT Kelana Jaya narrowly led in 2024. By 2026, MRT Kajang averaged 264,914 daily trips, about 19,258 more than Kelana Jaya.
- **Weekend demand varies by service.** In 2026, KTM Intercity (+38.4%), KTMB ETS (+20.8%) and Komuter Utara (+12.1%) all exceeded their weekday averages. Intercity had the biggest percentage increase and the smallest daily average in the sample.

A planner could investigate weekend capacity on these three services first. Train frequencies, available seats and crowding data would be needed before recommending timetable changes.

## Method and coverage

[Official data and attribution](SOURCE.md) · Prasarana Malaysia and Ministry of Transport · CC BY 4.0

The selection includes the 12 series with positive counts on every study date. Rapid Bus Kuantan has extended zero counts and LRT Shah Alam has incomplete coverage. This sample measures recorded trips across selected services. It cannot establish individual passenger counts, journey purpose or national ridership totals. Saturday and Sunday define weekends throughout, without adjusting for public holidays.

Each CSV row represents one service on one date. Mode separates rail and bus. Period, Month, Day and Schedule identify year, ordered month, ordered weekday and weekday/weekend group. Trips is the recorded count. Average daily trips equals SUM(Trips) / COUNTD(Date) within the selected group. The weekend gap equals weekend daily average divided by weekday daily average, minus one.

## Reproduce

Use Python 3.10+ with pandas and tableauhyperapi. Run from the project folder.

```sh
python3 -m pip install pandas tableauhyperapi
python3 prepare.py
python3 build.py
```

The first script checks date coverage, integer counts and totals before reshaping the official CSV. Supply a downloaded source CSV as its first argument to use a local copy. The live source may be revised. To rebuild from the included snapshot, run only the last command after installing both packages. It creates the packaged workbook and the self-contained browser dashboard.

**Nazim Abdul Rasheed** · [GitHub](https://github.com/nazimrash)
