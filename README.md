# Pay Floor: what a RM2,000 minimum wage costs a factory

*Weekend Project 2 of 10: one factory floor, one question a week, one more tool each time.*

A five-page Power BI report for a made-up factory of 1,200 people. Malaysia's minimum wage was announced to rise from RM1,700 to RM2,000 a
month in June 2027. The report prices that rise person by person, shows who ends up on the same pay, and compares three ways to answer it.
One page reads real wages from the Department of Statistics Malaysia at every refresh.

**[Open the live report](https://app.powerbi.com/view?r=eyJrIjoiODZiY2RjZWUtZjI0NS00N2FkLTg0MDgtMjdhNmRkNjBiNTY5IiwidCI6IjQ5MDk0YTAyLTRjNzktNGEyYy1iZDdmLThlZTBmMjgzN2Y0MSJ9)**, no sign-in needed.

**Rebuild guide:** https://biventure2025.github.io/pay-floor/docs/guide.html

![Bill page](docs/img/bill.jpg)

## What the example shows

| Choice | Extra cost a year | Of payroll | People on the lowest pay | Senior operator over operator |
|---|---|---|---|---|
| Today | | | 101 | RM380 |
| Lift only people under RM2,000 | RM2.1M | 4.2% | 595 | RM160 |
| Keep half of the pay gap, fading out at RM2,600 | RM2.6M | 5.1% | 490 | RM233 |
| Same rise for everyone up to RM2,600 | RM4.9M | 9.7% | 101 | RM380 |

- **The pay rise is 70% of the bill.** Overtime, bonus and the employer's contributions rise with basic pay. RM1 more a month costs about RM17 a year, not RM12.
- **The hidden effect is on the ladder.** With the floor alone, about half of the factory ends up on the same basic pay.
- **What happened last time (real data).** In the 12 months after the February 2025 rise, pay at the 10% level went up 12% and at the 20% level 9%.
  From the 30% level up, rises were no bigger than the year before. This compares two years. It does not prove the minimum wage caused it.

![Last time page](docs/img/last_time.jpg)

## Open it in five minutes

Download this repository, open `report/P49_PayFloor.pbip` in Power BI Desktop and press **Refresh**. Power BI asks once how to read
`storage.dosm.gov.my`: choose **Anonymous**, then **Connect**. If the site does not answer, the report uses a saved copy and says so in the footer.

## Use your own payroll

Replace `data/worker.csv` with your own file, same columns, and run the build again (guide, step 6). Keep the result on your own computer: it holds people's pay.

## How it is built

| Folder | What is in it |
|---|---|
| `data/` | The made-up payroll and a saved copy of the official wage table |
| `engine/settings.py` | Every choice in one place: floor, rates, bonus, jobs and pay ranges |
| `engine/build_data.py` | Makes the payroll; the same file every run |
| `engine/facts.py` | Counts 263 figures again in plain Python |
| `engine/build_report.py`, `measures.py`, `pages.py` | Write the Power BI model and report |
| `report/` | The finished Power BI project: 80 measures, 12 DAX functions, 5 pages |
| `checks/` | The expected figures, the query that reads them from the model, and the tool that compares |
| `kit/` | The theme generator and helpers the page builder uses |
| `docs/` | Rebuild guide and build record |

## Known limits

The factory and its payroll are invented. The RM2,000 rate and the exemption for firms with sales under RM50 million were announced in Budget 2027
and were not yet gazetted on 27 December 2026. The report does not cover the separate RM2,500 starting pay for semi-skilled jobs, because it
is not defined yet. Contribution tables are stepped; the report uses their percentages. Nobody leaves, is hired or works fewer hours. The official wage table covers
Malaysian employees only, leaves out overtime and includes bonuses. This is a planning example, not legal or payroll advice.
The full list is in [docs/BUILD_RECORD.md](docs/BUILD_RECORD.md).

## Licence and contact

Code: MIT. Wage data: *Formal Sector Wages: Percentiles*, Department of Statistics Malaysia, https://open.dosm.gov.my/data-catalogue/formal_wages_percentile, CC BY 4.0.

Built by Yeong Wai Son, Kuala Lumpur · waisonyeong@gmail.com · [Portfolio](https://biventure2025.github.io)
