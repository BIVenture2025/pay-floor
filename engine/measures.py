"""The report's measures and DAX functions, each with a description."""
FM = {"rm": '"""RM""#,0"', "pct1": "0.0%", "pct0": "0%", "pctS": "+0%;-0%;0%", "int": "#,0", "one": "#,0.0", "two": "0.00"}
COLOURS = [("Quiet", "ink"), ("Bar", "ink_3"), ("Muted", "ink_2"), ("Accent", "anchor")]
FUNCTIONS = [
    ("Local.Setting", "( settingName : STRING )", "LOOKUPVALUE ( Setting[Value], Setting[Setting], settingName )", "One value from the settings table. @param settingName the name as stored."),
    ("Local.Rise", "( basicPay : DOUBLE, floorPay : DOUBLE, keptShare : DOUBLE )", """VAR OldFloor = [Old Floor]
VAR UpTo = [Reach Chosen]
VAR FadeShare = MAX ( 0, MIN ( 1, DIVIDE ( UpTo - basicPay, UpTo - OldFloor ) ) )
VAR GapRise = keptShare * ( floorPay - OldFloor ) * FadeShare
RETURN
	ROUND ( MAX ( 0, MAX ( floorPay - basicPay, GapRise ) ), 0 )""", "Rise of one person's monthly basic pay: up to the new floor, or the share of the gap that is kept, whichever is more. The kept share fades to nothing at the pay limit. @param basicPay monthly basic pay now. @param floorPay the new floor. @param keptShare share of the gap to keep, 0 to 1."),
    ("Local.ChoiceRise", "( choiceName : STRING, basicPay : DOUBLE, floorPay : DOUBLE )", """SWITCH (
	choiceName,
	"Floor only", Local.Rise ( basicPay, floorPay, 0 ),
	"Keep part of the gap", Local.Rise ( basicPay, floorPay, [Gap Kept Chosen] ),
	"Same rise for everyone up to the limit", MAX ( Local.Rise ( basicPay, floorPay, 0 ), IF ( basicPay <= [Reach Chosen], floorPay - [Old Floor], 0 ) )
)""", "Rise of one person's monthly basic pay under one of the three choices. @param choiceName the choice as stored. @param basicPay monthly basic pay now. @param floorPay the new floor."),
    ("Local.YearCost", "( choiceName : STRING, floorPay : DOUBLE )", "SUMX ( Worker, Local.ChoiceRise ( choiceName, Worker[Basic Pay], floorPay ) * Worker[Year Cost per Ringgit] )", "Extra cost a year of one choice at one floor, for the people in the filter. @param choiceName the choice as stored. @param floorPay the new floor."),
    ("Local.MiddlePay", "( jobName : STRING, choiceName : STRING )", "CALCULATE ( MEDIANX ( Worker, Worker[Basic Pay] + Local.ChoiceRise ( choiceName, Worker[Basic Pay], [Floor Chosen] ) ), Worker[Job] = jobName )", "Middle basic pay of one job after a choice; an empty choice gives today's pay. @param jobName the job as stored. @param choiceName the choice as stored, or empty text."),
    ("Local.LevelPay", "( yearsBack : INT64 )", """VAR RiseDate = [Last Rise Date]
VAR FirstMonth = EDATE ( RiseDate, [Months a Year] * yearsBack )
VAR NextStart = EDATE ( RiseDate, [Months a Year] * ( yearsBack + 1 ) )
RETURN
	CALCULATE ( AVERAGE ( 'Wage Level'[Pay] ), 'Wage Level'[Month] >= FirstMonth, 'Wage Level'[Month] < NextStart )""", "Average pay over 12 months, counted from the last minimum wage rise. @param yearsBack 0 for the year after the rise, -1 and -2 for the years before it."),
    ("Local.AtLevel", "( levelName : STRING, isAfter : BOOLEAN )", "VAR LevelNumber = Local.Setting ( levelName )\nRETURN\n\tCALCULATE ( IF ( isAfter, [Rise After], [Rise Before] ), ALL ( 'Pay Level' ), 'Pay Level'[Level] = LevelNumber )", "Pay rise at one pay level. @param levelName the level as stored in the settings. @param isAfter TRUE for the year after the minimum wage rise."),
    ("Local.PayAt", "( levelName : STRING )", "VAR LevelNumber = Local.Setting ( levelName )\nRETURN\n\tCALCULATE ( AVERAGE ( 'Wage Level'[Pay] ), 'Pay Level'[Level] = LevelNumber )", "Monthly pay at one pay level. @param levelName the level as stored in the settings."),
    ("Local.StepUp", "( upperJob : STRING, lowerJob : STRING, choiceName : STRING )", "Local.MiddlePay ( upperJob, choiceName ) - Local.MiddlePay ( lowerJob, choiceName )", "Middle basic pay of one job minus that of the job below it. @param upperJob the higher job. @param lowerJob the lower job. @param choiceName the choice as stored, or empty text for today."),
    ("Local.YearBeforeText", "( levelName : STRING )", "FORMAT ( Local.AtLevel ( levelName, FALSE () ), \"+0%;-0%;0%\" ) & \" the year before\"", "Rise the year before, in words. @param levelName the level as stored in the settings."),
    ("Local.Million", "( amountRm : DOUBLE )", "\"RM\" & FORMAT ( amountRm / 1000000, IF ( amountRm >= 100000000, \"#,0\", \"#,0.0\" ) ) & \"M\"", "An amount in millions of ringgit, as text. @param amountRm the amount in ringgit."),
    ("Local.Ringgit", "( amountRm : DOUBLE )", "\"RM\" & FORMAT ( amountRm, \"#,0\" )", "An amount in ringgit, as text. @param amountRm the amount in ringgit."),
]
M = []
def m(name, dax, fmt, folder, doc): M.append((name, dax, fmt, folder, doc))
# ---- inputs
m("Old Floor", "Local.Setting ( \"Minimum wage today, RM\" )", "rm", "Inputs", "The minimum wage today, a month.")
m("Floor Chosen", "SELECTEDVALUE ( 'New Floor'[New Floor], Local.Setting ( \"New minimum wage, RM\" ) )", "rm", "Inputs", "The new floor set by the slider, a month.")
m("Gap Kept Chosen", "DIVIDE ( SELECTEDVALUE ( 'Gap Kept'[Gap Kept], Local.Setting ( \"Pay gap kept, %\" ) ), 100 )", "pct0", "Inputs", "Share of the pay gap to keep for people above the old floor.")
m("Reach Chosen", "SELECTEDVALUE ( 'Pay Limit'[Pay Limit], Local.Setting ( \"Pay limit, RM\" ) )", "rm", "Inputs", "Pay at which the kept gap has faded to nothing.")
# ---- the bill
m("Months a Year", "Local.Setting ( \"Months a year\" )", "0", "Inputs", "Months of pay in a year.")
m("Year Cost", "Local.YearCost ( SELECTEDVALUE ( Choice[Choice] ), [Floor Chosen] )", "rm", "Bill", "Extra cost a year of the choice on the row, for the people in the filter.")
m("Floor Only Cost", "Local.YearCost ( \"Floor only\", [Floor Chosen] )", "rm", "Bill", "Extra cost a year when only people under the new floor get a rise.")
m("Chosen Cost", "Local.YearCost ( \"Keep part of the gap\", [Floor Chosen] )", "rm", "Bill", "Extra cost a year when part of the pay gap is kept.")
m("Gap Cost", "[Chosen Cost] - [Floor Only Cost]", "rm", "Bill", "What keeping part of the pay gap adds a year.")
m("Same Rise Cost", "Local.YearCost ( \"Same rise for everyone up to the limit\", [Floor Chosen] )", "rm", "Bill", "Extra cost a year when everyone up to the pay limit gets the same rise.")
m("Payroll Now", "SUM ( Worker[Year Cost Now] )", "rm", "Bill", "Cost of all people a year today: pay, allowances, overtime, bonus and the employer's contributions.")
m("Share of Payroll", "DIVIDE ( [Year Cost], [Payroll Now] )", "pct1", "Bill", "Extra cost of the choice on the row as a share of payroll today.")
m("Floor Only Share", "DIVIDE ( [Floor Only Cost], [Payroll Now] )", "pct1", "Bill", "Extra cost of the floor alone as a share of payroll today.")
m("Chosen Share", "DIVIDE ( [Chosen Cost], [Payroll Now] )", "pct1", "Bill", "Extra cost of your choice as a share of payroll today.")
m("Pay Up To Floor", "[Months a Year] * SUMX ( Worker, Local.ChoiceRise ( \"Floor only\", Worker[Basic Pay], [Floor Chosen] ) )", "rm", "Bill", "Basic pay a year needed to lift everyone to the new floor.")
m("Pay Chosen", "[Months a Year] * SUMX ( Worker, Local.ChoiceRise ( \"Keep part of the gap\", Worker[Basic Pay], [Floor Chosen] ) )", "rm", "Bill", "Extra basic pay a year under your choice.")
m("Bill Part Cost", """SWITCH (
	SELECTEDVALUE ( 'Bill Part'[Role] ),
	"Floor", [Pay Up To Floor],
	"Gap", [Pay Chosen] - [Pay Up To Floor],
	"Overtime", SUMX ( Worker, Local.ChoiceRise ( "Keep part of the gap", Worker[Basic Pay], [Floor Chosen] ) * Worker[Overtime per Ringgit] ),
	"Bonus", SUMX ( Worker, Local.ChoiceRise ( "Keep part of the gap", Worker[Basic Pay], [Floor Chosen] ) * Worker[Bonus per Ringgit] ),
	"Contributions", SUMX ( Worker, Local.ChoiceRise ( "Keep part of the gap", Worker[Basic Pay], [Floor Chosen] ) * Worker[Contributions per Ringgit] )
)""", "rm", "Bill", "Each part of the extra cost under your choice.")
m("Cost of One Ringgit", "DIVIDE ( [Chosen Cost] * [Months a Year], [Pay Chosen] )", '"""RM""0.00"', "Bill", "What RM1 more of monthly basic pay costs the employer in a year, on average.")
m("Cost In 2027", "[Chosen Cost] * DIVIDE ( Local.Setting ( \"Months in 2027\" ), [Months a Year] )", "rm", "Bill", "Your choice from June to December 2027.")
m("Share of Sales", "DIVIDE ( [Chosen Cost], Local.Setting ( \"Sales a year, RM\" ) )", "0.00%", "Bill", "Price rise that would cover your choice, with sales unchanged.")
m("Overtime Now", "SUM ( Worker[Overtime Now] )", "rm", "Bill", "Overtime pay a year today, before contributions.")
m("Share of Overtime", "DIVIDE ( [Chosen Cost], [Overtime Now] )", "pct0", "Bill", "Your choice as a share of the overtime paid today.")
# ---- people
m("People", "COUNTROWS ( Worker )", "int", "People", "People on the payroll.")
m("Under New Floor", "COUNTROWS ( FILTER ( Worker, Worker[Basic Pay] < [Floor Chosen] ) ) + 0", "int", "People", "People whose basic pay is under the new floor.")
m("People With Rise", "VAR ChoiceName = SELECTEDVALUE ( Choice[Choice], \"Keep part of the gap\" )\nRETURN\n\tCOUNTROWS ( FILTER ( Worker, Local.ChoiceRise ( ChoiceName, Worker[Basic Pay], [Floor Chosen] ) > 0 ) ) + 0", "int", "People", "People who get a rise under the choice on the row; your choice when there is none.")
m("On Lowest Pay", "VAR ChoiceName = SELECTEDVALUE ( Choice[Choice], \"Keep part of the gap\" )\nRETURN\n\tCOUNTROWS ( FILTER ( Worker, Worker[Basic Pay] + Local.ChoiceRise ( ChoiceName, Worker[Basic Pay], [Floor Chosen] ) <= [Floor Chosen] ) ) + 0", "int", "People", "People paid exactly the new floor afterwards, under the choice on the row; your choice when there is none.")
m("On Lowest Pay Floor Only", "CALCULATE ( [On Lowest Pay], Choice[Choice] = \"Floor only\" )", "int", "People", "People paid exactly the new floor when only the floor moves.")
m("On Lowest Pay Now", "COUNTROWS ( FILTER ( Worker, Worker[Basic Pay] <= [Old Floor] ) ) + 0", "int", "People", "People paid exactly the minimum wage today.")
m("Band People Now", "VAR BandLow = SELECTEDVALUE ( 'Pay Band'[From RM] )\nVAR BandHigh = SELECTEDVALUE ( 'Pay Band'[To RM] )\nRETURN\n\tCOUNTROWS ( FILTER ( Worker, Worker[Basic Pay] >= BandLow && Worker[Basic Pay] < BandHigh ) ) + 0", "int", "People", "People in the pay band today.")
m("Band People After", "VAR BandLow = SELECTEDVALUE ( 'Pay Band'[From RM] )\nVAR BandHigh = SELECTEDVALUE ( 'Pay Band'[To RM] )\nRETURN\n\tCOUNTROWS ( FILTER ( Worker, VAR NewPay = Worker[Basic Pay] + Local.ChoiceRise ( \"Keep part of the gap\", Worker[Basic Pay], [Floor Chosen] ) RETURN NewPay >= BandLow && NewPay < BandHigh ) ) + 0", "int", "People", "People in the pay band under your choice.")
UP = "SELECTEDVALUE ( 'Pay Step'[Upper Job] ), SELECTEDVALUE ( 'Pay Step'[Lower Job] )"
m("Pay Step Up", f"Local.StepUp ( {UP}, SELECTEDVALUE ( 'Ladder View'[Choice Key] ) )", "rm", "People", "Middle basic pay of the higher job minus that of the lower job: today, with the floor alone or under your choice.")
m("Senior Step Now", "Local.StepUp ( \"Senior operator\", \"Operator\", \"\" )", "rm", "People", "What a senior operator earns above an operator today, middle basic pay.")
m("Senior Step Chosen", "Local.StepUp ( \"Senior operator\", \"Operator\", \"Keep part of the gap\" )", "rm", "People", "What a senior operator earns above an operator under your choice.")
m("Senior Step Choice", "Local.StepUp ( \"Senior operator\", \"Operator\", SELECTEDVALUE ( Choice[Choice] ) )", "rm", "People", "What a senior operator earns above an operator under the choice on the row.")
m("Lowest Pay By View", """VAR KeyChosen = SELECTEDVALUE ( 'Ladder View'[Choice Key] )
VAR LowestPay = IF ( KeyChosen = "Today", [Old Floor], [Floor Chosen] )
RETURN
	COUNTROWS ( FILTER ( Worker, Worker[Basic Pay] + Local.ChoiceRise ( KeyChosen, Worker[Basic Pay], [Floor Chosen] ) <= LowestPay ) ) + 0""", "int", "People", "People on the lowest pay: today, with the floor alone and under your choice.")
# ---- curve
m("Floor Only At Step", "Local.YearCost ( \"Floor only\", SELECTEDVALUE ( 'Floor Step'[Floor Step] ) )", "rm", "Curve", "Cost of the floor alone at each level of the floor.")
m("Chosen At Step", "Local.YearCost ( \"Keep part of the gap\", SELECTEDVALUE ( 'Floor Step'[Floor Step] ) )", "rm", "Curve", "Cost of your choice at each level of the floor.")
m("Same Rise At Step", "Local.YearCost ( \"Same rise for everyone up to the limit\", SELECTEDVALUE ( 'Floor Step'[Floor Step] ) )", "rm", "Curve", "Cost of the same rise for everyone up to the limit, at each level of the floor.")
m("Gap Cost At Step", "SUMX ( Worker, ( Local.Rise ( Worker[Basic Pay], [Floor Chosen], SELECTEDVALUE ( 'Gap Step'[Gap Step] ) / 100 ) - Local.Rise ( Worker[Basic Pay], [Floor Chosen], 0 ) ) * Worker[Year Cost per Ringgit] )", "rm", "Curve", "What each kept share of the pay gap adds a year.")
# ---- last time (real wages)
m("Last Rise Date", "MAX ( 'Minimum Wage'[From Date] )", "d mmmm yyyy", "Last time", "Date of the last minimum wage rise.")
m("Last Rise Amount", "VAR RiseDate = [Last Rise Date]\nRETURN\n\tMAX ( 'Minimum Wage'[Monthly Rate] ) - CALCULATE ( MAX ( 'Minimum Wage'[Monthly Rate] ), 'Minimum Wage'[From Date] < RiseDate )", "rm", "Last time", "Size of the last minimum wage rise.")
for lv, key in ((10, "Lowest level shown"), (20, "Second level shown"), (30, "Third level shown")):
    m(f"Pay At {lv}", f'Local.PayAt ( "{key}" )', "rm", "Last time", f"Monthly pay at the {lv}% level, Malaysian employees.")
m("Minimum Wage In Force", "VAR MonthPicked = MAX ( 'Wage Level'[Month] )\nRETURN\n\tCALCULATE ( MAX ( 'Minimum Wage'[Monthly Rate] ), 'Minimum Wage'[From Date] <= MonthPicked )", "rm", "Last time", "Minimum wage in force in the month.")
m("Rise Before", "DIVIDE ( Local.LevelPay ( -1 ), Local.LevelPay ( -2 ) ) - 1 // allowed: years counted from the rise", "pctS", "Last time", "Pay rise in the year before the last minimum wage rise: average of 12 months against the 12 months before.")
m("Rise After", "DIVIDE ( Local.LevelPay ( 0 ), Local.LevelPay ( -1 ) ) - 1", "pctS", "Last time", "Pay rise in the year after the last minimum wage rise: average of 12 months against the 12 months before.")
m("Highest Level Lifted", "MAXX ( FILTER ( ALL ( 'Pay Level' ), [Rise After] > [Rise Before] ), 'Pay Level'[Level] )", "0", "Last time", "Highest pay level that rose faster than in the year before.")
m("Rise At Bottom", "Local.AtLevel ( \"Lowest level shown\", TRUE () )", "pctS", "Last time", "Rise at the lowest pay level shown.")
m("Rise At Second", "Local.AtLevel ( \"Second level shown\", TRUE () )", "pctS", "Last time", "Rise at the second pay level.")
m("Rise At Middle", "Local.AtLevel ( \"Middle level\", TRUE () )", "pctS", "Last time", "Rise at the middle of the pay ladder.")
m("Latest Wage Month", "CALCULATE ( MAX ( 'Wage Level'[Month] ), ALL ( 'Wage Level' ) )", "mmmm yyyy", "Last time", "Newest month in the official wage table.")
m("Share Under New Floor", """VAR FloorPay = [Floor Chosen]
VAR LatestMonth = [Latest Wage Month]
VAR Latest = CALCULATETABLE ( SELECTCOLUMNS ( 'Wage Level', "Level", 'Wage Level'[Level], "Pay", 'Wage Level'[Pay] ), FILTER ( ALL ( 'Wage Level'[Month] ), 'Wage Level'[Month] = LatestMonth ) )
VAR LowerRow = TOPN ( 1, FILTER ( Latest, [Pay] < FloorPay ), [Level], DESC )
VAR UpperRow = TOPN ( 1, FILTER ( Latest, [Pay] >= FloorPay ), [Level], ASC )
VAR LowerLevel = MAXX ( LowerRow, [Level] )
VAR LowerPay = MAXX ( LowerRow, [Pay] )
RETURN
	IF ( NOT ISEMPTY ( LowerRow ) && NOT ISEMPTY ( UpperRow ), ( LowerLevel + ( MAXX ( UpperRow, [Level] ) - LowerLevel ) * DIVIDE ( FloorPay - LowerPay, MAXX ( UpperRow, [Pay] ) - LowerPay ) ) / 100 )""", "pct0", "Last time", "Share of Malaysian employees paid under the new floor in the newest month, read between two pay levels.")
# ---- words
RMF = "Local.Ringgit ( [Floor Chosen] )"
m("Footer", "\"Payroll: a made-up factory of \" & FORMAT ( CALCULATE ( [People], ALL ( Worker ) ), \"#,0\" ) & \" people. The \" & Local.Ringgit ( Local.Setting ( \"New minimum wage, RM\" ) ) & \" floor from June 2027 was announced in Budget 2027 and is not yet gazetted (27 December 2026)\"", "", "Words", "What is made up and what is announced.")
m("Footer Wages", "\"Data: Formal Sector Wages, Department of Statistics Malaysia, CC BY 4.0, to \" & FORMAT ( [Latest Wage Month], \"mmmm yyyy\" ) & \" (\" & MAX ( 'Wage Level'[Source] ) & \"). Malaysian employees only; overtime is left out, bonuses are in\"", "", "Words", "Source, newest month and coverage of the wage table.")
m("Text Choice", "\"Keep \" & FORMAT ( [Gap Kept Chosen], \"0%\" ) & \" of the gap, fading out at \" & Local.Ringgit ( [Reach Chosen] )", "", "Words", "Your choice in words.")
m("Headline Bill", "IF ( [Floor Chosen] <= [Old Floor], \"At today's floor of \" & Local.Ringgit ( [Old Floor] ) & \" nothing changes. Move the first slider\", \"A floor of \" & " + RMF + " & \" costs \" & Local.Million ( [Floor Only Cost] ) & \" a year. \" & IF ( [Gap Cost] < Local.Setting ( \"Smallest amount named, RM\" ), \"Your choice adds nothing for people above it\", \"Keeping \" & FORMAT ( [Gap Kept Chosen], \"0%\" ) & \" of the pay gap adds \" & Local.Million ( [Gap Cost] ) ) )", "", "Headlines", "Headline of the Bill page; follows the sliders.")
m("Ref Floor Only", "FORMAT ( [Floor Only Share], \"0.0%\" ) & \" of payroll today\"", "", "Card notes", "Floor alone against payroll.")
m("Ref Gap", "[Text Choice]", "", "Card notes", "Your choice in words.")
m("Ref Chosen", "FORMAT ( [Chosen Share], \"0.0%\" ) & \" of payroll today\"", "", "Card notes", "Your choice against payroll.")
m("Ref One Ringgit", "\"A year, against RM\" & FORMAT ( [Months a Year], \"0\" ) & \" in pay alone\"", "", "Card notes", "Twelve months of RM1.")
m("Sub Bill", "\"RM thousand a year. \" & [Text Choice]", "", "Titles", "Unit and choice of the bill.")
m("Headline People", "VAR AfterCount = [On Lowest Pay]\nRETURN\n\tFORMAT ( [On Lowest Pay Now], \"#,0\" ) & \" people are on the lowest pay today. With the floor alone it becomes \" & FORMAT ( [On Lowest Pay Floor Only], \"#,0\" ) & \" of \" & FORMAT ( [People], \"#,0\" ) & \", with your choice \" & FORMAT ( AfterCount, \"#,0\" )", "", "Headlines", "Headline of the People page; follows the sliders and the department.")
m("Ref Under Floor", "FORMAT ( DIVIDE ( [Under New Floor], [People] ), \"0%\" ) & \" of \" & FORMAT ( [People], \"#,0\" ) & \" people\"", "", "Card notes", "Share of people under the new floor.")
m("Ref With Rise", "FORMAT ( [People With Rise] - [Under New Floor], \"#,0\" ) & \" of them are above the new floor\"", "", "Card notes", "People above the floor who also get a rise.")
m("Ref Lowest", "FORMAT ( [On Lowest Pay Now], \"#,0\" ) & \" today\"", "", "Card notes", "People on the minimum wage today.")
m("Ref Senior", "Local.Ringgit ( [Senior Step Now] ) & \" today\"", "", "Card notes", "Step from operator to senior operator today.")
m("Sub Bands", "\"People by monthly basic pay. \" & [Text Choice]", "", "Titles", "What the pay band chart counts.")
m("Headline Last", "\"Last time, only pay up to the \" & [Highest Level Lifted] & \"% level rose faster than usual. Higher up, rises were no bigger than the year before\"", "", "Headlines", "Headline of the Last time page.")
m("Ref Bottom", "Local.YearBeforeText ( \"Lowest level shown\" )", "", "Card notes", "Rise at the lowest level the year before.")
m("Ref Second", "Local.YearBeforeText ( \"Second level shown\" )", "", "Card notes", "Rise at the second level the year before.")
m("Ref Middle", "Local.YearBeforeText ( \"Middle level\" )", "", "Card notes", "Rise at the middle the year before.")
m("Ref Share Under", "\"Of Malaysian employees, \" & FORMAT ( [Latest Wage Month], \"mmmm yyyy\" ) & \", estimate\"", "", "Card notes", "Month of the estimate.")
m("Sub Last", "\"12 months before and after \" & FORMAT ( [Last Rise Date], \"d mmmm yyyy\" ) & \", when the minimum wage rose by \" & Local.Ringgit ( [Last Rise Amount] )", "", "Titles", "Periods compared.")
m("Headline Choices", "IF ( [Floor Chosen] <= [Old Floor], \"At today's floor of \" & Local.Ringgit ( [Old Floor] ) & \" nothing changes. Move the first slider\", \"The same rise for everyone up to \" & Local.Ringgit ( [Reach Chosen] ) & \" costs \" & Local.Million ( [Same Rise Cost] ) & \" a year. The floor alone costs \" & Local.Million ( [Floor Only Cost] ) & \", your choice \" & Local.Million ( [Chosen Cost] ) )", "", "Headlines", "Headline of the Choices page; follows the sliders.")
m("Ref 2027", "FORMAT ( Local.Setting ( \"Months in 2027\" ), \"0\" ) & \" months, June to December\"", "", "Card notes", "Months counted in 2027.")
m("Ref Sales", "\"If sales stay at \" & Local.Million ( Local.Setting ( \"Sales a year, RM\" ) )", "", "Card notes", "Sales behind the price rise.")
m("Ref Overtime", "\"Of the \" & Local.Million ( [Overtime Now] ) & \" paid in overtime today\"", "", "Card notes", "Overtime pay today.")
m("Sub Gap Steps", "\"RM thousand a year on top of the floor, by share of the gap kept, fading out at \" & Local.Ringgit ( [Reach Chosen] )", "", "Titles", "Unit and pay limit of the kept gap chart.")
m("Sub Curve", "\"RM million a year, by level of the floor. \" & [Text Choice]", "", "Titles", "Unit and choice of the curve.")
MEASURES = M
