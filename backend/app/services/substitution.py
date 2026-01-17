import json
import os
from typing import List, Optional
from app.models.recipe import Recipe, Ingredient
from pydantic import BaseModel

class SubstitutionSuggestion(BaseModel):
    original_ingredient: str
    replacement_ingredient: str
    match_score: float
    impact_summary: str
    rule_id: Optional[str] = None

DATA_DIR = os.path.join(os.path.dirname(__file__), "../data")

def load_ingredients_db():
    path = os.path.join(DATA_DIR, "ingredients.json")
    if not os.path.exists(path): return []
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def load_rules_db():
    path = os.path.join(DATA_DIR, "rules/substitution_rules.json")
    if not os.path.exists(path): return []
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

INGREDIENTS_DB = load_ingredients_db()
RULES_DB = load_rules_db()

def find_ingredient_info(name: str):
    # Simple fuzzy search or alias match
    for item in INGREDIENTS_DB:
        if name in item["aliases"] or name == item["name"]:
            return item
    return None

def suggest_substitutions(recipe: Recipe, constraints: List[str]) -> List[SubstitutionSuggestion]:
    suggestions = []
    
    for ing in recipe.ingredients:
        # 1. Check constraints against Rules
        # (e.g. if constraint "no_alcohol" and ingredient is alcohol)
        ing_info = find_ingredient_info(ing.name)
        
        # Logic for constraints
        if "no_alcohol" in constraints:
            if ing_info and "removes-odor" in ing_info.get("roles", []) and ("wine" in ing.name or "酒" in ing.name):
                # Suggest replacement
                suggestions.append(SubstitutionSuggestion(
                    original_ingredient=ing.name,
                    replacement_ingredient="Ginger Water (姜水)",
                    match_score=0.9,
                    impact_summary="Removes odor without alcohol.",
                    rule_id="rule_no_alcohol"
                ))
                
        # 2. General Substitutions (if no specific constraint, but maybe unavailable?)
        # For now, we focus on constraint-driven or "Healthier"
        
        # Example: Pork to Chicken
        if "low_fat" in constraints or "no_pork" in constraints:
             if ing_info and "pork" in ing_info["name"]:
                 suggestions.append(SubstitutionSuggestion(
                    original_ingredient=ing.name,
                    replacement_ingredient="Chicken Breast",
                    match_score=0.85,
                    impact_summary="Leaner protein, cooks faster.",
                    rule_id="rule_pork_to_chicken"
                ))

    return suggestions

def apply_substitution(recipe: Recipe, suggestion: SubstitutionSuggestion) -> Recipe:
    # Deep copy recipe roughly
    new_recipe = recipe.model_copy(deep=True) 
    
    # 1. Replace Ingredient
    for ing in new_recipe.ingredients:
        if ing.name == suggestion.original_ingredient:
            ing.name = suggestion.replacement_ingredient
            # NOTE: Quantity conversion might be needed here (1:1 assumed for MVP)
            break
            
    # 2. Apply Rule Impacts (Step modifications)
    # Find rule
    rule = next((r for r in RULES_DB if r["id"] == suggestion.rule_id), None)
    if rule:
        for mod in rule.get("step_modifications", []):
            if mod["action"] == "modify_param":
                # Apply validation/modification to all steps or specific ones?
                # MVP: Apply to steps that use this ingredient (if we tracked inputs) or ALL comparable steps (e.g. COOK/SAUTE)
                
                for step in new_recipe.steps:
                    # Heuristic: if step mentions the ingredient or is a main cooking step
                    if step.tm_params:
                        if "factor" in mod:
                             if step.tm_params.time_s:
                                step.tm_params.time_s = int(step.tm_params.time_s * mod["factor"])
                        if "value" in mod:
                             # e.g. reverse = True
                             if mod["param"] == "reverse":
                                 step.tm_params.reverse = mod["value"]
                                 
    return new_recipe
