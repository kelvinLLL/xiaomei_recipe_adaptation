import json
import os
import uuid
from typing import List, Optional
from app.models.recipe import Recipe

DATA_DIR = os.path.join(os.path.dirname(__file__), "../data/recipes")

if not os.path.exists(DATA_DIR):
    os.makedirs(DATA_DIR)

def save_recipe_to_disk(recipe: Recipe) -> str:
    """
    Saves a recipe to a JSON file. Returns the ID (filename).
    """
    # Generate ID if not present (assuming we might add an ID field later, 
    # but for now we'll use title + hash or uuid as filename)
    recipe_id = str(uuid.uuid4())
    filename = f"{recipe_id}.json"
    filepath = os.path.join(DATA_DIR, filename)
    
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(recipe.model_dump_json(indent=2))
        
    return recipe_id

def list_recipes_from_disk() -> List[dict]:
    """
    Returns high-level info for all saved recipes.
    """
    results = []
    if not os.path.exists(DATA_DIR):
        return []
        
    for filename in os.listdir(DATA_DIR):
        if filename.endswith(".json"):
            try:
                with open(os.path.join(DATA_DIR, filename), "r", encoding="utf-8") as f:
                    data = json.load(f)
                    # Just return meta info for list
                    results.append({
                        "id": filename.replace(".json", ""),
                        "title": data.get("meta", {}).get("title", "Untitled"),
                        "steps_count": len(data.get("steps", []))
                    })
            except Exception as e:
                print(f"Error reading {filename}: {e}")
                
    return results

def get_recipe_from_disk(recipe_id: str) -> Optional[Recipe]:
    filepath = os.path.join(DATA_DIR, f"{recipe_id}.json")
    if not os.path.exists(filepath):
        return None
        
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)
            return Recipe(**data)
    except Exception:
        return None

def find_similar_recipes(query_text: str) -> List[Recipe]:
    """
    Placeholder for RAG.
    Currently just searches if query appears in title.
    """
    matches = []
    if not os.path.exists(DATA_DIR):
        return []
        
    for filename in os.listdir(DATA_DIR):
         if filename.endswith(".json"):
            try:
                filepath = os.path.join(DATA_DIR, filename)
                with open(filepath, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    title = data.get("meta", {}).get("title", "")
                    # Simple substring match
                    if query_text in title or title in query_text:
                        matches.append(Recipe(**data))
            except Exception:
                pass
    return matches
