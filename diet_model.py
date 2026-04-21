import pandas as pd

# Load datasets
bmi_data = pd.read_csv(r"data\bmi_diet.csv")
diet_data = pd.read_csv(r"data\diet_plan.csv")

def get_category(bmi):
    for _, row in bmi_data.iterrows():
        if row["BMI_Min"] <= bmi <= row["BMI_Max"]:
            return row["Category"]
    return None

def get_diet_plan(bmi):
    category = get_category(bmi)

    plan = diet_data[diet_data["Category"] == category].to_dict(orient="records")

    if plan:
        return category, plan[0]
    else:
        return category, None