import requests
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Your API key
API_KEY = os.getenv('SPOONACULAR_API_KEY')
BASE_URL = 'https://api.spoonacular.com/recipes'

def search_by_ingredients(ingredients_list):
    """
    Search for recipes based on ingredients you have
    """
    endpoint = f"{BASE_URL}/findByIngredients"
    
    # Convert list to comma-separated string
    ingredients_str = ','.join(ingredients_list)
    
    params = {
        'apiKey': API_KEY,
        'ingredients': ingredients_str,
        'number': 5,  # Number of recipes to return
        'ranking': 2,  # Maximize used ingredients
        'ignorePantry': True  # Ignore common pantry items
    }
    
    response = requests.get(endpoint, params=params)
    
    if response.status_code == 200:
        recipes = response.json()
        print(f"Found {len(recipes)} recipes!")
        
        for recipe in recipes:
            print(f"\nRecipe: {recipe['title']}")
            print(f"Used ingredients: {recipe['usedIngredientCount']}")
            print(f"Missing ingredients: {recipe['missedIngredientCount']}")
            print(f"Image: {recipe['image']}")
            
        return recipes
    else:
        print(f"Error: {response.status_code}")
        print(response.text)
        return None

def get_recipe_details(recipe_id):
    """
    Get detailed information about a specific recipe
    """
    endpoint = f"{BASE_URL}/{recipe_id}/information"
    
    params = {
        'apiKey': API_KEY
    }
    
    response = requests.get(endpoint, params=params)
    
    if response.status_code == 200:
        recipe = response.json()
        print(f"\n=== {recipe['title']} ===")
        print(f"Ready in: {recipe.get('readyInMinutes', 'Unknown')} minutes")
        print(f"Servings: {recipe.get('servings', 'Unknown')}")
        print(f"Instructions: {recipe.get('instructions', 'No instructions')[:200]}...")
        print(f"Source: {recipe.get('sourceUrl', 'No source')}")
        
        return recipe
    else:
        print(f"Error: {response.status_code}")
        return None

def search_recipes_complex(query, **filters):
    """
    Complex recipe search with various filters
    """
    endpoint = f"{BASE_URL}/complexSearch"
    
    params = {
        'apiKey': API_KEY,
        'query': query,
        'number': 5
    }
    
    # Add optional filters
    if 'cuisine' in filters:
        params['cuisine'] = filters['cuisine']
    if 'diet' in filters:
        params['diet'] = filters['diet']
    if 'maxReadyTime' in filters:
        params['maxReadyTime'] = filters['maxReadyTime']
    
    response = requests.get(endpoint, params=params)
    
    if response.status_code == 200:
        data = response.json()
        recipes = data.get('results', [])
        
        print(f"Found {len(recipes)} recipes for '{query}'")
        for recipe in recipes:
            print(f"- {recipe['title']}")
            
        return recipes
    else:
        print(f"Error: {response.status_code}")
        return None

def get_ingredient_info(ingredient_name):
    """
    Get information about a specific ingredient
    """
    endpoint = f"{BASE_URL}/complexSearch"
    
    params = {
        'apiKey': API_KEY,
        'query': ingredient_name,
        'number': 1,
        'addRecipeInformation': False
    }
    
    response = requests.get(endpoint, params=params)
    
    if response.status_code == 200:
        data = response.json()
        if data.get('results'):
            ingredient = data['results'][0]
            print(f"Ingredient: {ingredient['title']}")
            print(f"Image: {ingredient['image']}")
            return ingredient
    else:
        print(f"Error: {response.status_code}")
        return None

# Example usage
if __name__ == "__main__":
    if not API_KEY:
        print("Please set your SPOONACULAR_API_KEY in the .env file")
        exit(1)
    
    print("=== Spoonacular API Examples ===\n")
    
    # Example 1: Search by ingredients
    print("1. Searching for recipes with chicken and onions...")
    search_by_ingredients(['chicken', 'onions'])
    
    # Example 2: Complex search
    print("\n2. Searching for Italian pasta recipes...")
    search_recipes_complex('pasta', cuisine='italian', maxReadyTime=30)
    
    # Example 3: Get recipe details (using a recipe ID from search results)
    print("\n3. Getting detailed recipe information...")
    # Note: You'd typically get this ID from a search result
    # get_recipe_details(716429)  # Example recipe ID
    
    # Example 4: Get ingredient info
    print("\n4. Getting information about an ingredient...")
    get_ingredient_info('chicken breast') 