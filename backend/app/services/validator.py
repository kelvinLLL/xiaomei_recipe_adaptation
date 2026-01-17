from app.models.recipe import Recipe, ThermomixParams
from typing import List, Dict

class ValidationResult:
    def __init__(self, valid: bool, errors: List[str]):
        self.valid = valid
        self.errors = errors

def validate_temperature(params: ThermomixParams) -> List[str]:
    errors = []
    if params.temp_c is not None:
        if params.temp_c < 37 and params.temp_c != 0:
             # Typically 37 is min useful temp, but 0/None is fine for cold.
             pass
        if params.temp_c > 160: # Max temp usually 120 or 160 for some modes
            errors.append(f"Temperature {params.temp_c}C exceeds safe limit (160C).")
    return errors

def validate_speed(params: ThermomixParams) -> List[str]:
    errors = []
    if params.speed is not None:
        if isinstance(params.speed, (int, float)):
            if params.speed < 0 or params.speed > 10:
                errors.append(f"Speed {params.speed} is out of range (0-10).")
    return errors

def validate_recipe(recipe: Recipe) -> ValidationResult:
    all_errors = []
    
    for step in recipe.steps:
        if step.tm_params:
            step_errors = []
            step_errors.extend(validate_temperature(step.tm_params))
            step_errors.extend(validate_speed(step.tm_params))
            
            if step_errors:
                all_errors.append(f"Step {step.step_index} ({step.action.value}): " + "; ".join(step_errors))
                
    return ValidationResult(valid=len(all_errors) == 0, errors=all_errors)

def assess_risks(recipe: Recipe) -> Recipe:
    """
    Analyzes recipe for potential risks and populates step.risk_flags.
    """
    # Check for risk ingredients
    risk_ingredients = []
    for ing in recipe.ingredients:
        name_lower = ing.name.lower()
        if any(x in name_lower for x in ["sugar", "milk", "cream", "honey", "糖", "奶", "炼乳"]):
            risk_ingredients.append(ing.name)
            
    for step in recipe.steps:
        if not step.tm_params:
            continue
            
        params = step.tm_params
        
        # 1. Scorch Risk (High Heat + Sugar/Dairy + Low Speed)
        if params.temp_c and params.temp_c >= 100:
            if risk_ingredients:
                # Speed check: if slow or spoon
                is_slow = False
                if isinstance(params.speed, str) and params.speed in ["spoon", "soft"]: is_slow = True
                elif isinstance(params.speed, (int, float)) and params.speed < 2: is_slow = True
                
                if is_slow:
                     step.risk_flags.append("SCORCH_RISK: High heat with sugar/dairy. Suggest speed >= 2 or lower temp.")

        # 2. Overflow/Splatter Risk (High Heat + High Speed)
        if params.temp_c and params.temp_c >= 95:
             if isinstance(params.speed, (int, float)) and params.speed > 6:
                 step.risk_flags.append("SPLATTER_RISK: High speed with hot liquid. Danger of burn.")

    return recipe
