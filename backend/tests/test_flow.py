import asyncio
import sys
import os

# Add backend to path
sys.path.append(os.path.join(os.path.dirname(__file__), "../"))

from app.services import parser, adapter

async def main():
    print("Testing Parse and Adapt Flow...")
    
    # 1. Parse
    text = "Tomato Scrambled Eggs"
    print(f"Input Text: {text}")
    recipe = await parser.parse_text_to_recipe(text)
    print(f"Parsed Recipe: {recipe.meta.title}")
    
    # 2. Adapt
    adapted_recipe = await adapter.adapt_recipe(recipe)
    print("\nAdapted Steps:")
    for step in adapted_recipe.steps:
        print(f"Step {step.step_index} [{step.action.value}]: {step.description}")
        if step.tm_params:
            print(f"  -> TM Params: Temp={step.tm_params.temp_c}, Speed={step.tm_params.speed}, Time={step.tm_params.time_s}")
        else:
            print("  -> No TM params")

if __name__ == "__main__":
    asyncio.run(main())
