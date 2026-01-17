import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), ".."))

from app.services import storage
from app.models.recipe import Recipe, RecipeMeta, Ingredient, Step, ActionType

def test_storage():
    print("Testing Storage...")
    
    # Create dummy recipe
    r = Recipe(
        meta=RecipeMeta(title="Test Recipe"),
        ingredients=[Ingredient(name="Water")],
        steps=[Step(step_index=1, action=ActionType.BASE, description="Boil water")]
    )
    
    # Save
    rid = storage.save_recipe_to_disk(r)
    print(f"Saved recipe ID: {rid}")
    
    # List
    lst = storage.list_recipes_from_disk()
    print(f"List Found {len(lst)} recipes.")
    found = False
    for item in lst:
        if item["id"] == rid:
            found = True
            print(f"Found saved recipe: {item['title']}")
            break
            
    if not found:
        print("ERROR: Did not find saved recipe in list.")
        return

    # Get
    loaded = storage.get_recipe_from_disk(rid)
    if loaded and loaded.meta.title == "Test Recipe":
        print("Successfully loaded recipe.")
    else:
        print("ERROR: Failed to load recipe correct content.")

if __name__ == "__main__":
    test_storage()
