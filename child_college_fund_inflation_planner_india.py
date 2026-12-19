"""Child college fund planner using education-inflation assumptions."""
from dataclasses import dataclass

@dataclass
class Goal:
    current_cost: float
    years_until_college: int
    education_inflation: float
    expected_return: float
    current_savings: float = 0.0
    def validate(self):
        if self.current_cost <= 0 or self.years_until_college <= 0:
            raise ValueError("cost and years must be positive")
        if not -5 <= self.education_inflation <= 25: raise ValueError("inflation unrealistic")

def future_cost(goal):
    return goal.current_cost * (1 + goal.education_inflation / 100) ** goal.years_until_college

def future_value_of_savings(goal):
    return goal.current_savings * (1 + goal.expected_return / 100) ** goal.years_until_college

def sip_needed(target, annual_return, years):
    months = years * 12; r = (1 + annual_return / 100) ** (1 / 12) - 1
    if target <= 0: return 0.0
    if r == 0: return target / months
    return target * r / ((1 + r) ** months - 1)

def plan(goal):
    goal.validate(); cost = future_cost(goal); saved = future_value_of_savings(goal)
    gap = max(0.0, cost - saved)
    return {"future_cost": cost, "savings_growth": saved, "gap": gap,
            "sip": sip_needed(gap, goal.expected_return, goal.years_until_college),
            "lump_sum_now": gap / (1 + goal.expected_return / 100) ** goal.years_until_college}

def sensitivity(goal, inflations=(6, 8, 10, 12)):
    rows = []
    for inflation in inflations:
        variant = Goal(goal.current_cost, goal.years_until_college, inflation,
                       goal.expected_return, goal.current_savings)
        rows.append((inflation, plan(variant)))
    return rows

def step_up_sip_value(monthly, annual_return, years, step_up_percent):
    r = (1 + annual_return / 100) ** (1 / 12) - 1; value = 0.0; invested = 0.0
    for month in range(years * 12):
        payment = monthly * (1 + step_up_percent / 100) ** (month // 12)
        value = value * (1 + r) + payment; invested += payment
    return invested, value

def inr(x): return f"Rs {x:,.0f}"

def demo():
    goal = Goal(1_000_000, 12, 9, 11, 200_000); result = plan(goal)
    print("=== Child College Fund Planner ===")
    print(f"Today's cost {inr(goal.current_cost)} becomes {inr(result['future_cost'])} in 12 years")
    print(f"Current savings may grow to {inr(result['savings_growth'])}; gap {inr(result['gap'])}")
    print(f"Monthly SIP needed: {inr(result['sip'])} (or lump sum now {inr(result['lump_sum_now'])})")
    invested, value = step_up_sip_value(result["sip"] * 0.8, 11, 12, 10)
    print(f"Starting 20% lower with 10% yearly step-up: invested {inr(invested)}, value {inr(value)}")
    print("Sensitivity:")
    for inflation, row in sensitivity(goal):
        print(f"  inflation {inflation}% -> cost {inr(row['future_cost'])}, SIP {inr(row['sip'])}/month")

if __name__ == "__main__":
    demo()


# ---------------------------------------------------------------------------
# Practical checklist and reporting helpers
# ---------------------------------------------------------------------------
CHECKLIST = [
    "Review the goal every year as fees change",
    "Shift to safer assets 2 years before admission",
    "Keep education goal separate from retirement money",
    "Consider hostel and exam costs, not tuition alone",
    "Step up SIP with every salary hike",
]

def print_checklist():
    """Print the practical checklist for this tool."""
    print("\nPractical checklist:")
    for index, item in enumerate(CHECKLIST, start=1):
        print(f"  {index}. {item}")

def checklist_progress(done_indexes):
    """Return completion percentage for checklist items marked done."""
    if not CHECKLIST:
        return 100.0
    done = {i for i in done_indexes if 1 <= i <= len(CHECKLIST)}
    return len(done) / len(CHECKLIST) * 100

def validate_positive(label, value):
    """Shared validation helper for future extensions of this tool."""
    if value is None or value <= 0:
        raise ValueError(f"{label} must be positive")
    return value

if __name__ == "__main__":
    print_checklist()
    print(f"Checklist progress (first 2 done): {checklist_progress([1, 2]):.0f}%")
