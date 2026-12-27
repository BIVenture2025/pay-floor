# Build record: Pay Floor

Built on 27 December 2026.

## Rules and where they come from
| Rule used | Source |
|---|---|
| RM1,700 to RM2,000 from June 2027; firms with sales under RM50 million exempt for now | Budget 2027 speech, 9 October 2026, as reported by NST, The Edge and Bernama. No gazette order found on 27 December 2026 |
| EPF, employer: 13% up to RM5,000, 12% above; 2% for foreign workers | malaysia.gov.my page updated 13 March 2026; PwC tax summary |
| SOCSO, employer: 1.75%, also for foreign workers since July 2024; EIS 0.2%; pay limit RM6,000 | PERKESO pages |
| HRD levy 1% of Malaysian employees' wages | HRD Corp |
| Overtime: monthly pay / 26 / 8 x 1.5 on a normal day | Employment Act 1955 |

## Decisions
| Decision | Why |
|---|---|
| The payroll is made up; the wages page is real | Pay of real people cannot be published. The real page shows what happened last time |
| Every rise is worked out per person, then added | Bands would hide who ends up on the same pay |
| A kept gap fades to nothing at a pay limit | Real rises after February 2025 also faded, and a sharp cut would let juniors overtake seniors |
| Full years are compared (February to January) | The wage table includes bonuses, so single months jump |
| The wage table is read from the website at every refresh, with a saved copy behind it | The table is revised for up to 15 months; the footer says which one was used |

## Faults found while building, and how
| Fault | Found by |
|---|---|
| Refresh waited without a message | Power BI had an untitled question open: how to read the new website |
| The cost chart was green, as if a cost were good news | Looking at the page |
| A chart had one bar and a scroll bar | Looking at the page; replaced by today, floor only and your choice |
| The footer said a RM2,200 floor was announced, because it followed the slider | Moving the sliders by hand in the published report's workspace |
| "Adds RM0.0M" when nothing is kept | Reading the headlines at 45 slider settings |

## Limits
- One invented factory. Your bill depends on how many people sit under RM2,000 and how much overtime they work.
- Contribution tables have steps; percentages are used, so a real payslip differs by some sen.
- Nobody leaves, is hired or works fewer hours, and no price or tax effect is counted.
- The RM2,500 starting pay for semi-skilled jobs is left out: who it covers is not defined yet.
- The comparison of real wages covers two years and shows no cause.
