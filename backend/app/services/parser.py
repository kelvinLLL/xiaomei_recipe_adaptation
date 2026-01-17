import os
import json
from openai import AsyncOpenAI
from dotenv import load_dotenv
from app.models.recipe import Recipe

# Load environment variables
load_dotenv()

client = AsyncOpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# Prepare validation schema for structured outputs (or just use json mode prompt)
# Since we want to use the Pydantic model structure, we can dump the schema.
RECIPE_SCHEMA = Recipe.model_json_schema()

async def parse_text_to_recipe(text: str) -> Recipe:
    """
    Parses recipe text into a structured Recipe object using OpenAI.
    """
    
    system_prompt = f"""
    You are an expert chef and data engineer. Convert the provided cooking recipe text into a structured JSON format matching the schema below.
    
    CRITICAL RULES:
    1. Extract all ingredients with quantity and units. normalize units (g, ml, tbsp, tsp, pc).
    2. If quantity is vague (e.g. "适量", "少许", "to taste"), set "quantity": null and put the specific text in "unit" or "notes". DO NOT put text in "quantity".
    3. Extract steps sequence. For each step, determine the primary ActionType (chop, saute, cook, steam, mix, blend, knead, emulsify, etc.).
    4. If the text mentions specific time, temperature, or speed, put them in the description, but DO NOT try to guess Thermomix parameters (tm_params) yet unless explicitly stated in the input.
    5. Language: Simplified Chinese (unless input is different).
    
    JSON Schema:
    {json.dumps(RECIPE_SCHEMA, indent=2)}
    """
    
    try:
        response = await client.chat.completions.create(
            model="gpt-4o", # Or gpt-3.5-turbo if 4o unavailable, assuming user has access
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": text}
            ],
            response_format={ "type": "json_object" },
            temperature=0.1
        )
        
        content = response.choices[0].message.content
        if not content:
            raise ValueError("Empty response from LLM")
            
        data = json.loads(content)
        return Recipe(**data)
        
    except Exception as e:
        print(f"LLM Parse Error: {e}")
        # Fallback or re-raise
        raise e
