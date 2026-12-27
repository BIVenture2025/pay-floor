"""Every choice in one place. The factory and its payroll are made up; wages, contribution rates and minimum wages are real."""
SEED = 49
OLD_FLOOR, NEW_FLOOR = 1700, 2000            # RM a month; RM2,000 announced for June 2027, not yet gazetted (27 December 2026)
GAP_KEPT, REACH = 0.5, 2600                  # default choice: keep half of the pay gap, fading to nothing at RM2,600
BONUS_MONTHS = 1                             # example: one month of basic pay a year
SALES_RM = 250_000_000                       # example: yearly sales, above the RM50 million line
HOURS_MONTH = 26 * 8                         # Employment Act: monthly pay / 26 days / 8 hours
OT_RATE = 1.5                                # Employment Act: normal working day
MONTHS_2027 = 7                              # June to December 2027
RATES = [("Malaysian", .13, .0175, .002, .01), ("Foreign", .02, .0175, 0, 0)]     # EPF (pay up to RM5,000), SOCSO, EIS, HRD levy: employer's share
FLOORS = [("2022-05-01", 1500), ("2025-02-01", 1700)]                             # minimum wage orders that fall inside the wage data
LAST_RISE = "2025-02-01"
DEPARTMENTS = ["Assembly", "Machining", "Packing", "Warehouse", "Quality", "Maintenance", "Office"]
# job, people, lowest and highest basic pay, shape (above 1 leans to the low end), allowance range, overtime hours, departments with weights
JOBS = [("Operator", 660, 1700, 2150, 1.9, (80, 200), (12, 44), {"Assembly": 46, "Machining": 18, "Packing": 24, "Warehouse": 12}),
        ("Senior operator", 160, 1900, 2450, 1.3, (100, 250), (10, 36), {"Assembly": 44, "Machining": 24, "Packing": 18, "Warehouse": 14}),
        ("Line leader", 70, 2200, 2900, 1.2, (150, 300), (8, 28), {"Assembly": 45, "Machining": 22, "Packing": 20, "Warehouse": 13}),
        ("Technician", 110, 2200, 3500, 1.3, (150, 350), (8, 30), {"Quality": 45, "Maintenance": 55}),
        ("Clerk", 90, 2000, 3600, 1.4, (100, 250), (0, 6), {"Office": 80, "Warehouse": 20}),
        ("Supervisor", 40, 3200, 4600, 1.1, (250, 500), (0, 12), {"Assembly": 35, "Machining": 20, "Packing": 15, "Warehouse": 10, "Quality": 10, "Maintenance": 10}),
        ("Engineer or executive", 55, 3600, 7500, 1.4, (300, 600), (0, 0), {"Quality": 25, "Maintenance": 25, "Office": 50}),
        ("Manager", 15, 8500, 16000, 1.2, (500, 1200), (0, 0), {"Office": 60, "Quality": 15, "Maintenance": 25})]
FOREIGN_OPERATORS = 180                      # 15% of the workforce, all operators
