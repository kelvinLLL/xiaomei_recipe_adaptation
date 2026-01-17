from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional
from app.models.recipe import Recipe
from app.services import parser, adapter, substitution
from app.services.substitution import SubstitutionSuggestion

router = APIRouter()

class ParseRequest(BaseModel):
    text: str

class AdaptRequest(BaseModel):
    recipe: Recipe
    preferences: Optional[dict] = None

class SuggestionRequest(BaseModel):
    recipe: Recipe
    constraints: List[str] # e.g. ["no_alcohol", "low_fat"]

class ApplicationRequest(BaseModel):
    recipe: Recipe
    suggestion: SubstitutionSuggestion

@router.post("/parse_recipe", response_model=Recipe)
async def parse_recipe(request: ParseRequest):
    """
    Parse raw text into a structured Recipe object.
    """
    try:
        recipe = await parser.parse_text_to_recipe(request.text)
        return recipe
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/adapt_to_thermomix", response_model=Recipe)
async def adapt_to_thermomix(request: AdaptRequest):
    """
    Adapt a basic Recipe to include Thermomix parameters.
    """
    try:
        adapted_recipe = await adapter.adapt_recipe(request.recipe)
        return adapted_recipe
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/suggest_substitutions", response_model=List[SubstitutionSuggestion])
async def suggest_substitutions(request: SuggestionRequest):
    return substitution.suggest_substitutions(request.recipe, request.constraints)

@router.post("/apply_substitution", response_model=Recipe)
async def apply_substitution(request: ApplicationRequest):
    return substitution.apply_substitution(request.recipe, request.suggestion)

# --- Persistence ---
from app.services import storage

@router.post("/save_recipe")
async def save_recipe(recipe: Recipe):
    try:
        recipe_id = storage.save_recipe_to_disk(recipe)
        return {"id": recipe_id, "status": "success"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/recipes")
async def list_recipes():
    return storage.list_recipes_from_disk()

@router.get("/recipes/{recipe_id}", response_model=Recipe)
async def get_recipe(recipe_id: str):
    recipe = storage.get_recipe_from_disk(recipe_id)
    if not recipe:
        raise HTTPException(status_code=404, detail="Recipe not found")
    return recipe
