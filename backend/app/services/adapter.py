import json
import os
from app.models.recipe import Recipe, Step, ActionType, ThermomixParams

RULES_PATH = os.path.join(os.path.dirname(__file__), "../data/rules/actions.json")

def load_rules():
    if not os.path.exists(RULES_PATH):
        return {}
    with open(RULES_PATH, "r") as f:
        return json.load(f)

async def adapt_recipe(recipe: Recipe) -> Recipe:
    rules = load_rules()
    
    # 1. Try RAG (Similarity Search)
    from app.services import storage
    similar_recipes = storage.find_similar_recipes(recipe.meta.title)
    reference_recipe = None
    if similar_recipes:
        reference_recipe = similar_recipes[0]
        recipe.meta.source = f"Similar Recipe: {reference_recipe.meta.title}"

    for i, step in enumerate(recipe.steps):
        action_str = step.action.value
        
        # 2. Try to match with Reference Recipe Step
        matched = False
        if reference_recipe and i < len(reference_recipe.steps):
            ref_step = reference_recipe.steps[i]
            # Heuristic match: Same action?
            if ref_step.action == step.action:
                if ref_step.tm_params:
                    step.tm_params = ref_step.tm_params.model_copy()
                    matched = True
        
        if matched:
            continue
            
        # 3. Fallback to Rules
        if action_str in rules:
            rule_params = rules[action_str].get("default", {})
            
            step.tm_params = ThermomixParams(
                temp_c=rule_params.get("temp_c"),
                time_s=rule_params.get("time_s"),
                speed=rule_params.get("speed"),
                reverse=rule_params.get("reverse", False),
                lid=rule_params.get("lid", True), 
                measuring_cup=rule_params.get("measuring_cup", True),
                butterfly=rule_params.get("butterfly", False)
            )
            
    # 4. Assess Risks
    from app.services import validator
    recipe = validator.assess_risks(recipe)

    return recipe
