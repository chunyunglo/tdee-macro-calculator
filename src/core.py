SEX_CONSTANT = {'male': 5, 'female': -161}
ACTIVITY = {'sedentary': 1.2, 'light': 1.375, 'moderate': 1.55, 'active': 1.725, 'veryactive': 1.9}
ACTIVITY_NAMES = {'sedentary': 'sedentary', 'light': 'light', 'moderate': 'moderate', 'active': 'active', 'veryactive': 'veryActive'}
GOALS = {'lose': 0.8, 'maintain': 1.0, 'gain': 1.1}
DIETS = {'balanced': (25, 45, 30), 'highprotein': (35, 35, 30), 'lowcarb': (30, 20, 50), 'keto': (20, 5, 75)}
DIET_NAMES = {'balanced': 'balanced', 'highprotein': 'highProtein', 'lowcarb': 'lowCarb', 'keto': 'keto'}


def _num(data, key, lo, hi):
    v = data.get(key)
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        raise ValueError(f'"{key}" must be a number between {lo} and {hi}')
    if v != v or v < lo or v > hi:
        raise ValueError(f'"{key}" must be a number between {lo} and {hi}')
    return float(v)


def _choice(data, key, allowed, default=None):
    v = data.get(key, default)
    if v is None:
        v = default
    if not isinstance(v, str) or v.strip().lower() not in allowed:
        raise ValueError(f'"{key}" must be one of: ' + ', '.join(allowed))
    return v.strip().lower()


def run(data: dict) -> list[dict]:
    if not isinstance(data, dict):
        raise ValueError('input must be an object')
    sex = _choice(data, 'sex', list(SEX_CONSTANT))
    age = _num(data, 'ageYears', 15, 100)
    weight = _num(data, 'weightKg', 30, 300)
    height = _num(data, 'heightCm', 100, 250)
    activity = _choice(data, 'activityLevel', list(ACTIVITY), 'moderate')
    goal = _choice(data, 'goal', list(GOALS), 'maintain')
    diet = _choice(data, 'dietType', list(DIETS), 'balanced')
    meals = data.get('mealsPerDay', 3)
    if meals is None:
        meals = 3
    if isinstance(meals, bool) or not isinstance(meals, (int, float)) or int(meals) != meals or meals < 1 or meals > 8:
        raise ValueError('"mealsPerDay" must be a whole number from 1 to 8')
    meals = int(meals)

    bmr = 10 * weight + 6.25 * height - 5 * age + SEX_CONSTANT[sex]
    tdee = bmr * ACTIVITY[activity]
    target = int(round(tdee * GOALS[goal]))
    p_pct, c_pct, f_pct = DIETS[diet]
    protein = target * p_pct / 100 / 4
    carbs = target * c_pct / 100 / 4
    fat = target * f_pct / 100 / 9
    bmi = weight / ((height / 100) ** 2)

    warning = None
    floor = 1500 if sex == 'male' else 1200
    if target < floor:
        warning = f'Target calories are below {floor} kcal/day, a commonly cited minimum without medical supervision.'

    return [{
        'status': 'ok',
        'sex': sex,
        'ageYears': age,
        'weightKg': weight,
        'heightCm': height,
        'activityLevel': ACTIVITY_NAMES[activity],
        'goal': goal,
        'dietType': DIET_NAMES[diet],
        'formula': 'Mifflin-St Jeor',
        'bmr': int(round(bmr)),
        'tdee': int(round(tdee)),
        'targetCalories': target,
        'proteinGrams': round(protein, 1),
        'carbsGrams': round(carbs, 1),
        'fatGrams': round(fat, 1),
        'bmi': round(bmi, 1),
        'mealsPerDay': meals,
        'caloriesPerMeal': int(round(target / meals)),
        'proteinPerMealGrams': round(protein / meals, 1),
        'carbsPerMealGrams': round(carbs / meals, 1),
        'fatPerMealGrams': round(fat / meals, 1),
        'warning': warning,
    }]
