"""Words of the Guide page. Assumptions are written from settings.py, so they cannot drift from the calculation."""
import settings as S
GUIDE_PAGES = [("Bill", "What does the new floor cost a year?", "Set the floor, the share of the pay gap to keep and the pay limit. Every figure is recalculated."),
               ("People", "Who gets a rise, and who ends up on the same pay?", "Pick a department on the left. Compare the pay bands today and after."),
               ("Last time", "What happened to real pay after the last minimum wage rise?", "Compare the two bars at each pay level. Read from official data at every refresh."),
               ("Choices", "Which of three answers fits the budget?", "Compare cost, people and the step between operator and senior operator.")]
WORDS = [("Floor", "The minimum monthly basic pay. Allowances and overtime do not count towards it"), ("Pay gap", "What people above the floor earn more than people on it"),
         ("Kept gap", "The part of the rise that people above the floor also get. It fades out at the pay limit"), ("Pay limit", "Basic pay at which the kept gap has faded to nothing"),
         ("Contributions", "The employer's share of EPF, SOCSO, EIS and the HRD levy"), ("Middle pay", "Half of the people earn more, half earn less"),
         ("Pay level", "At the 20% level, 20% of employees earn less and 80% earn more")]
ASSUMPTIONS = [("Payroll", f"{sum(j[1] for j in S.JOBS):,} made-up people", "Invented factory, not a real company"),
    ("New floor", f"RM{S.NEW_FLOOR:,} from June 2027", "Announced 9 October 2026, not yet gazetted"),
    ("Who is covered", "Sales of RM50 million or more", "Smaller firms are exempt for now"),
    ("EPF, employer", "13%, 12% above RM5,000; foreign 2%", "EPF rates, 2026"),
    ("SOCSO, EIS, HRD", "1.75%, 0.2%, 1%; foreign SOCSO only", "PERKESO, HRD Corp"),
    ("Overtime", f"{S.OT_RATE} times, pay / 26 / 8", "Employment Act 1955, normal day"),
    ("Bonus and sales", f"{S.BONUS_MONTHS} month, RM{S.SALES_RM // 10**6} million", "Examples"),
    ("Left out", "RM2,500 semi-skilled pay, tax, hiring", "Not defined yet, or not known")]
