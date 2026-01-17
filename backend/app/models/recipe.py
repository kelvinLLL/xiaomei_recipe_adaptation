from typing import List, Optional, Union, Dict, Any
from enum import Enum
from pydantic import BaseModel, Field

class ActionType(str, Enum):
    CHOP = "chop"
    SAUTE = "saute"
    COOK = "cook"
    STEAM = "steam"
    MIX = "mix"
    BLEND = "blend"
    KNEAD = "knead"
    EMULSIFY = "emulsify"
    REST = "rest"
    WEIGH = "weigh"
    BASE = "base" # Generic action

class Unit(str, Enum):
    GRAM = "g"
    ML = "ml"
    TBS = "tbsp"
    TSP = "tsp"
    PIECE = "pc"
    CUP = "cup"
    NONE = ""

class IngredientRole(str, Enum):
    MAIN = "main"
    SEASONING = "seasoning"
    LIQUID = "liquid"
    GARNISH = "garnish"
    UNKNOWN = "unknown"

class Ingredient(BaseModel):
    name: str
    quantity: Optional[float] = None
    unit: str = Field(default="")
    notes: Optional[str] = None
    role: IngredientRole = IngredientRole.UNKNOWN
    is_optional: bool = False

class ThermomixParams(BaseModel):
    temp_c: Optional[int] = Field(None, description="Temperature in Celsius. 0-120, or special values like 121 (Varoma)")
    time_s: Optional[int] = Field(None, description="Time in seconds")
    speed: Optional[Union[float, str]] = Field(None, description="Speed 0-10, or 'spoon'")
    reverse: bool = Field(False, description="True for reverse blade rotation")
    lid: bool = Field(True, description="Lid on/off")
    measuring_cup: bool = Field(True, description="Measuring cup on/off")
    butterfly: bool = Field(False, description="Butterfly whisk attachment")

class Step(BaseModel):
    step_index: int
    action: ActionType
    description: str
    ingredients: List[str] = Field(default_factory=list, description="Names of ingredients used in this step")
    tm_params: Optional[ThermomixParams] = None
    time_estimate_s: Optional[int] = None
    risk_flags: List[str] = Field(default_factory=list)
    tips: Optional[str] = None

class RecipeMeta(BaseModel):
    title: str
    servings: Optional[int] = None
    source: Optional[str] = None
    language: str = "zh"

class Recipe(BaseModel):
    meta: RecipeMeta
    ingredients: List[Ingredient]
    steps: List[Step]
    total_time_s: Optional[int] = None
    difficulty: Optional[str] = None
