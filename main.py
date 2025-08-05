import os
import requests
import json
from flask import Flask, request, jsonify
from flask_cors import CORS
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

# Spoonacular API configuration
SPOONACULAR_API_KEY = os.getenv('SPOONACULAR_API_KEY')
SPOONACULAR_BASE_URL = 'https://api.spoonacular.com/recipes'

# API configuration
OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')

@app.route('/api/search-recipes', methods=['POST'])
def search_recipes():
    """Search for recipes based on provided ingredients - returns all available information"""
    try:
        data = request.get_json()
        ingredients = data.get('ingredients', [])
        
        if not ingredients:
            return jsonify({'error': 'No ingredients provided'}), 400
        
        # Convert ingredients list to comma-separated string
        ingredients_str = ','.join(ingredients)
        
        # Make API request to Spoonacular
        params = {
            'apiKey': SPOONACULAR_API_KEY,
            'ingredients': ingredients_str,
            'number': 10,  # Number of recipes to return
            'ranking': 2,  # Maximize used ingredients
            'ignorePantry': True  # Ignore common pantry items
        }
        
        response = requests.get(f'{SPOONACULAR_BASE_URL}/findByIngredients', params=params)
        response.raise_for_status()
        
        recipes = response.json()
        
        # Get detailed information for each recipe
        detailed_recipes = []
        for recipe in recipes[:5]:  # Limit to 5 recipes for detailed info
            recipe_id = recipe['id']
            detailed_response = requests.get(
                f'{SPOONACULAR_BASE_URL}/{recipe_id}/information',
                params={'apiKey': SPOONACULAR_API_KEY}
            )
            if detailed_response.status_code == 200:
                detailed_recipe = detailed_response.json()
                
                # Get nutrition information
                nutrition_response = requests.get(
                    f'{SPOONACULAR_BASE_URL}/{recipe_id}/nutritionWidget.json',
                    params={'apiKey': SPOONACULAR_API_KEY}
                )
                
                nutrition_data = {}
                if nutrition_response.status_code == 200:
                    nutrition_data = nutrition_response.json()
                
                detailed_recipes.append({
                    'id': recipe_id,
                    'title': recipe['title'],
                    'image': recipe['image'],
                    'used_ingredients': recipe['usedIngredientCount'],
                    'missed_ingredients': recipe['missedIngredientCount'],
                    'missed_ingredients_list': [ing['name'] for ing in recipe.get('missedIngredients', [])],
                    'used_ingredients_list': [ing['name'] for ing in recipe.get('usedIngredients', [])],
                    
                    # Detailed recipe information
                    'instructions': detailed_recipe.get('instructions', 'No instructions available'),
                    'ready_in_minutes': detailed_recipe.get('readyInMinutes', 'Unknown'),
                    'servings': detailed_recipe.get('servings', 'Unknown'),
                    'source_url': detailed_recipe.get('sourceUrl', ''),
                    'summary': detailed_recipe.get('summary', ''),
                    'cuisines': detailed_recipe.get('cuisines', []),
                    'diets': detailed_recipe.get('diets', []),
                    'dish_types': detailed_recipe.get('dishTypes', []),
                    'extended_ingredients': detailed_recipe.get('extendedIngredients', []),
                    'analyzed_instructions': detailed_recipe.get('analyzedInstructions', []),
                    
                    # Dietary information
                    'vegetarian': detailed_recipe.get('vegetarian', False),
                    'vegan': detailed_recipe.get('vegan', False),
                    'gluten_free': detailed_recipe.get('glutenFree', False),
                    'dairy_free': detailed_recipe.get('dairyFree', False),
                    'very_healthy': detailed_recipe.get('veryHealthy', False),
                    'cheap': detailed_recipe.get('cheap', False),
                    'very_popular': detailed_recipe.get('veryPopular', False),
                    'sustainable': detailed_recipe.get('sustainable', False),
                    'low_fodmap': detailed_recipe.get('lowFodmap', False),
                    'weight_watcher_smart_points': detailed_recipe.get('weightWatcherSmartPoints', 0),
                    'health_score': detailed_recipe.get('healthScore', 0),
                    'price_per_serving': detailed_recipe.get('pricePerServing', 0),
                    
                    # Nutrition information
                    'nutrition': nutrition_data
                })
        
        return jsonify({
            'success': True,
            'recipes': detailed_recipes,
            'total_found': len(recipes)
        })
        
    except requests.exceptions.RequestException as e:
        return jsonify({'error': f'API request failed: {str(e)}'}), 500
    except Exception as e:
        return jsonify({'error': f'An error occurred: {str(e)}'}), 500

@app.route('/api/search-recipes-strict', methods=['POST'])
def search_recipes_strict():
    """Search for recipes using ONLY the provided ingredients (no additional ingredients)"""
    try:
        data = request.get_json()
        ingredients = data.get('ingredients', [])
        max_missing = data.get('max_missing', 0)  # Allow some missing ingredients
        
        if not ingredients:
            return jsonify({'error': 'No ingredients provided'}), 400
        
        # Convert ingredients list to comma-separated string
        ingredients_str = ','.join(ingredients)
        
        # Make API request to Spoonacular with ranking=1 (minimize missing ingredients)
        params = {
            'apiKey': SPOONACULAR_API_KEY,
            'ingredients': ingredients_str,
            'number': 20,  # Get more recipes to filter
            'ranking': 1,  # Minimize missing ingredients
            'ignorePantry': True  # Ignore common pantry items
        }
        
        response = requests.get(f'{SPOONACULAR_BASE_URL}/findByIngredients', params=params)
        response.raise_for_status()
        
        recipes = response.json()
        
        # Filter recipes to only include those with minimal missing ingredients
        filtered_recipes = []
        for recipe in recipes:
            missing_count = recipe.get('missedIngredientCount', 0)
            if missing_count <= max_missing:
                filtered_recipes.append(recipe)
        
        # Get detailed information for filtered recipes
        detailed_recipes = []
        for recipe in filtered_recipes[:5]:  # Limit to 5 recipes for detailed info
            recipe_id = recipe['id']
            detailed_response = requests.get(
                f'{SPOONACULAR_BASE_URL}/{recipe_id}/information',
                params={'apiKey': SPOONACULAR_API_KEY}
            )
            if detailed_response.status_code == 200:
                detailed_recipe = detailed_response.json()
                
                # Get nutrition information
                nutrition_response = requests.get(
                    f'{SPOONACULAR_BASE_URL}/{recipe_id}/nutritionWidget.json',
                    params={'apiKey': SPOONACULAR_API_KEY}
                )
                
                nutrition_data = {}
                if nutrition_response.status_code == 200:
                    nutrition_data = nutrition_response.json()
                
                detailed_recipes.append({
                    'id': recipe_id,
                    'title': recipe['title'],
                    'image': recipe['image'],
                    'used_ingredients': recipe['usedIngredientCount'],
                    'missed_ingredients': recipe['missedIngredientCount'],
                    'missed_ingredients_list': [ing['name'] for ing in recipe.get('missedIngredients', [])],
                    'used_ingredients_list': [ing['name'] for ing in recipe.get('usedIngredients', [])],
                    
                    # Detailed recipe information
                    'instructions': detailed_recipe.get('instructions', 'No instructions available'),
                    'ready_in_minutes': detailed_recipe.get('readyInMinutes', 'Unknown'),
                    'servings': detailed_recipe.get('servings', 'Unknown'),
                    'source_url': detailed_recipe.get('sourceUrl', ''),
                    'summary': detailed_recipe.get('summary', ''),
                    'cuisines': detailed_recipe.get('cuisines', []),
                    'diets': detailed_recipe.get('diets', []),
                    'dish_types': detailed_recipe.get('dishTypes', []),
                    'extended_ingredients': detailed_recipe.get('extendedIngredients', []),
                    'analyzed_instructions': detailed_recipe.get('analyzedInstructions', []),
                    
                    # Dietary information
                    'vegetarian': detailed_recipe.get('vegetarian', False),
                    'vegan': detailed_recipe.get('vegan', False),
                    'gluten_free': detailed_recipe.get('glutenFree', False),
                    'dairy_free': detailed_recipe.get('dairyFree', False),
                    'very_healthy': detailed_recipe.get('veryHealthy', False),
                    'cheap': detailed_recipe.get('cheap', False),
                    'very_popular': detailed_recipe.get('veryPopular', False),
                    'sustainable': detailed_recipe.get('sustainable', False),
                    'low_fodmap': detailed_recipe.get('lowFodmap', False),
                    'weight_watcher_smart_points': detailed_recipe.get('weightWatcherSmartPoints', 0),
                    'health_score': detailed_recipe.get('healthScore', 0),
                    'price_per_serving': detailed_recipe.get('pricePerServing', 0),
                    
                    # Nutrition information
                    'nutrition': nutrition_data
                })
        
        return jsonify({
            'success': True,
            'recipes': detailed_recipes,
            'total_found': len(filtered_recipes),
            'filtered_from': len(recipes)
        })
        
    except requests.exceptions.RequestException as e:
        return jsonify({'error': f'API request failed: {str(e)}'}), 500
    except Exception as e:
        return jsonify({'error': f'An error occurred: {str(e)}'}), 500

@app.route('/api/search-recipes-only-ingredients', methods=['POST'])
def search_recipes_only_ingredients():
    """Search for recipes that use ONLY the provided ingredients (no additional ingredients allowed)"""
    try:
        data = request.get_json()
        ingredients = data.get('ingredients', [])
        
        if not ingredients:
            return jsonify({'error': 'No ingredients provided'}), 400
        
        # Convert ingredients list to comma-separated string
        ingredients_str = ','.join(ingredients)
        
        # Make API request to Spoonacular
        params = {
            'apiKey': SPOONACULAR_API_KEY,
            'ingredients': ingredients_str,
            'number': 50,  # Get more recipes to filter
            'ranking': 1,  # Minimize missing ingredients
            'ignorePantry': True  # Ignore common pantry items
        }
        
        response = requests.get(f'{SPOONACULAR_BASE_URL}/findByIngredients', params=params)
        response.raise_for_status()
        
        recipes = response.json()
        
        # Filter recipes to only include those with NO missing ingredients
        perfect_matches = []
        for recipe in recipes:
            missing_count = recipe.get('missedIngredientCount', 0)
            if missing_count == 0:  # Only recipes that use exactly the provided ingredients
                perfect_matches.append(recipe)
        
        # Get detailed information for perfect matches
        detailed_recipes = []
        for recipe in perfect_matches[:5]:  # Limit to 5 recipes for detailed info
            recipe_id = recipe['id']
            detailed_response = requests.get(
                f'{SPOONACULAR_BASE_URL}/{recipe_id}/information',
                params={'apiKey': SPOONACULAR_API_KEY}
            )
            if detailed_response.status_code == 200:
                detailed_recipe = detailed_response.json()
                
                # Get nutrition information
                nutrition_response = requests.get(
                    f'{SPOONACULAR_BASE_URL}/{recipe_id}/nutritionWidget.json',
                    params={'apiKey': SPOONACULAR_API_KEY}
                )
                
                nutrition_data = {}
                if nutrition_response.status_code == 200:
                    nutrition_data = nutrition_response.json()
                
                detailed_recipes.append({
                    'id': recipe_id,
                    'title': recipe['title'],
                    'image': recipe['image'],
                    'used_ingredients': recipe['usedIngredientCount'],
                    'missed_ingredients': recipe['missedIngredientCount'],
                    'missed_ingredients_list': [ing['name'] for ing in recipe.get('missedIngredients', [])],
                    'used_ingredients_list': [ing['name'] for ing in recipe.get('usedIngredients', [])],
                    
                    # Detailed recipe information
                    'instructions': detailed_recipe.get('instructions', 'No instructions available'),
                    'ready_in_minutes': detailed_recipe.get('readyInMinutes', 'Unknown'),
                    'servings': detailed_recipe.get('servings', 'Unknown'),
                    'source_url': detailed_recipe.get('sourceUrl', ''),
                    'summary': detailed_recipe.get('summary', ''),
                    'cuisines': detailed_recipe.get('cuisines', []),
                    'diets': detailed_recipe.get('diets', []),
                    'dish_types': detailed_recipe.get('dishTypes', []),
                    'extended_ingredients': detailed_recipe.get('extendedIngredients', []),
                    'analyzed_instructions': detailed_recipe.get('analyzedInstructions', []),
                    
                    # Dietary information
                    'vegetarian': detailed_recipe.get('vegetarian', False),
                    'vegan': detailed_recipe.get('vegan', False),
                    'gluten_free': detailed_recipe.get('glutenFree', False),
                    'dairy_free': detailed_recipe.get('dairyFree', False),
                    'very_healthy': detailed_recipe.get('veryHealthy', False),
                    'cheap': detailed_recipe.get('cheap', False),
                    'very_popular': detailed_recipe.get('veryPopular', False),
                    'sustainable': detailed_recipe.get('sustainable', False),
                    'low_fodmap': detailed_recipe.get('lowFodmap', False),
                    'weight_watcher_smart_points': detailed_recipe.get('weightWatcherSmartPoints', 0),
                    'health_score': detailed_recipe.get('healthScore', 0),
                    'price_per_serving': detailed_recipe.get('pricePerServing', 0),
                    
                    # Nutrition information
                    'nutrition': nutrition_data
                })
        
        return jsonify({
            'success': True,
            'recipes': detailed_recipes,
            'total_found': len(perfect_matches),
            'filtered_from': len(recipes),
            'message': f'Found {len(perfect_matches)} recipes using only your ingredients'
        })
        
    except requests.exceptions.RequestException as e:
        return jsonify({'error': f'API request failed: {str(e)}'}), 500
    except Exception as e:
        return jsonify({'error': f'An error occurred: {str(e)}'}), 500

@app.route('/api/recipe-details/<int:recipe_id>', methods=['GET'])
def get_recipe_details_with_nutrition(recipe_id):
    """Get complete recipe details including nutrition facts"""
    try:
        # Get basic recipe information
        recipe_params = {'apiKey': SPOONACULAR_API_KEY}
        recipe_response = requests.get(f'{SPOONACULAR_BASE_URL}/{recipe_id}/information', params=recipe_params)
        recipe_response.raise_for_status()
        recipe = recipe_response.json()
        
        # Get nutrition widget data
        nutrition_response = requests.get(f'{SPOONACULAR_BASE_URL}/{recipe_id}/nutritionWidget.json', params=recipe_params)
        nutrition_data = {}
        if nutrition_response.status_code == 200:
            nutrition_data = nutrition_response.json()
        
        # Get nutrition label data (more detailed)
        nutrition_label_response = requests.get(f'{SPOONACULAR_BASE_URL}/{recipe_id}/nutritionLabel', params=recipe_params)
        nutrition_label = ""
        if nutrition_label_response.status_code == 200:
            nutrition_label = nutrition_label_response.text
        
        # Get ingredient breakdown
        ingredient_breakdown_response = requests.get(f'{SPOONACULAR_BASE_URL}/{recipe_id}/ingredientWidget.json', params=recipe_params)
        ingredient_breakdown = {}
        if ingredient_breakdown_response.status_code == 200:
            ingredient_breakdown = ingredient_breakdown_response.json()
        
        return jsonify({
            'success': True,
            'recipe': {
                'id': recipe['id'],
                'title': recipe['title'],
                'image': recipe['image'],
                'instructions': recipe.get('instructions', 'No instructions available'),
                'ready_in_minutes': recipe.get('readyInMinutes', 'Unknown'),
                'servings': recipe.get('servings', 'Unknown'),
                'source_url': recipe.get('sourceUrl', ''),
                'summary': recipe.get('summary', ''),
                'cuisines': recipe.get('cuisines', []),
                'diets': recipe.get('diets', []),
                'dish_types': recipe.get('dishTypes', []),
                'extended_ingredients': recipe.get('extendedIngredients', []),
                'analyzed_instructions': recipe.get('analyzedInstructions', []),
                
                # Dietary information
                'vegetarian': recipe.get('vegetarian', False),
                'vegan': recipe.get('vegan', False),
                'gluten_free': recipe.get('glutenFree', False),
                'dairy_free': recipe.get('dairyFree', False),
                'very_healthy': recipe.get('veryHealthy', False),
                'cheap': recipe.get('cheap', False),
                'very_popular': recipe.get('veryPopular', False),
                'sustainable': recipe.get('sustainable', False),
                'low_fodmap': recipe.get('lowFodmap', False),
                'weight_watcher_smart_points': recipe.get('weightWatcherSmartPoints', 0),
                'health_score': recipe.get('healthScore', 0),
                'price_per_serving': recipe.get('pricePerServing', 0),
                
                # Nutrition information
                'nutrition_widget': nutrition_data,
                'nutrition_label': nutrition_label,
                'ingredient_breakdown': ingredient_breakdown
            }
        })
        
    except requests.exceptions.RequestException as e:
        return jsonify({'error': f'API request failed: {str(e)}'}), 500
    except Exception as e:
        return jsonify({'error': f'An error occurred: {str(e)}'}), 500

@app.route('/api/recipe-nutrition/<int:recipe_id>', methods=['GET'])
def get_recipe_nutrition(recipe_id):
    """Get detailed nutrition facts for a specific recipe"""
    try:
        params = {'apiKey': SPOONACULAR_API_KEY}
        
        # Get nutrition widget (JSON format)
        nutrition_widget_response = requests.get(f'{SPOONACULAR_BASE_URL}/{recipe_id}/nutritionWidget.json', params=params)
        nutrition_widget = {}
        if nutrition_widget_response.status_code == 200:
            nutrition_widget = nutrition_widget_response.json()
        
        # Get nutrition label (HTML format)
        nutrition_label_response = requests.get(f'{SPOONACULAR_BASE_URL}/{recipe_id}/nutritionLabel', params=params)
        nutrition_label = ""
        if nutrition_label_response.status_code == 200:
            nutrition_label = nutrition_label_response.text
        
        # Get ingredient breakdown
        ingredient_breakdown_response = requests.get(f'{SPOONACULAR_BASE_URL}/{recipe_id}/ingredientWidget.json', params=params)
        ingredient_breakdown = {}
        if ingredient_breakdown_response.status_code == 200:
            ingredient_breakdown = ingredient_breakdown_response.json()
        
        return jsonify({
            'success': True,
            'nutrition': {
                'widget': nutrition_widget,
                'label': nutrition_label,
                'ingredient_breakdown': ingredient_breakdown
            }
        })
        
    except requests.exceptions.RequestException as e:
        return jsonify({'error': f'API request failed: {str(e)}'}), 500
    except Exception as e:
        return jsonify({'error': f'An error occurred: {str(e)}'}), 500

@app.route('/api/ingredient-suggestions', methods=['GET'])
def get_ingredient_suggestions():
    """Get ingredient suggestions for autocomplete"""
    try:
        query = request.args.get('query', '')
        if not query or len(query) < 2:
            return jsonify({'suggestions': []})
        
        params = {
            'apiKey': SPOONACULAR_API_KEY,
            'query': query,
            'number': 10,
            'metaInformation': False
        }
        
        response = requests.get(f'{SPOONACULAR_BASE_URL}/complexSearch', params=params)
        response.raise_for_status()
        
        data = response.json()
        suggestions = [result['title'] for result in data.get('results', [])]
        
        return jsonify({'suggestions': suggestions})
        
    except Exception as e:
        return jsonify({'error': f'An error occurred: {str(e)}'}), 500

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'message': 'Recipe API server is running',
        'api_key_configured': bool(SPOONACULAR_API_KEY)
    })

@app.route('/api/recipes/<int:recipe_id>', methods=['GET'])
def get_recipe_by_id(recipe_id):
    """Get detailed information for a specific recipe by ID"""
    try:
        params = {
            'apiKey': SPOONACULAR_API_KEY
        }
        
        response = requests.get(f'{SPOONACULAR_BASE_URL}/{recipe_id}/information', params=params)
        response.raise_for_status()
        
        recipe = response.json()
        
        return jsonify({
            'success': True,
            'recipe': {
                'id': recipe['id'],
                'title': recipe['title'],
                'image': recipe['image'],
                'instructions': recipe.get('instructions', 'No instructions available'),
                'ready_in_minutes': recipe.get('readyInMinutes', 'Unknown'),
                'servings': recipe.get('servings', 'Unknown'),
                'source_url': recipe.get('sourceUrl', ''),
                'summary': recipe.get('summary', ''),
                'cuisines': recipe.get('cuisines', []),
                'diets': recipe.get('diets', []),
                'extended_ingredients': recipe.get('extendedIngredients', [])
            }
        })
        
    except requests.exceptions.RequestException as e:
        return jsonify({'error': f'API request failed: {str(e)}'}), 500
    except Exception as e:
        return jsonify({'error': f'An error occurred: {str(e)}'}), 500

@app.route('/api/search-recipes-advanced', methods=['POST'])
def search_recipes_advanced():
    """Advanced recipe search with filters"""
    try:
        data = request.get_json()
        query = data.get('query', '')
        cuisine = data.get('cuisine', '')
        diet = data.get('diet', '')
        max_ready_time = data.get('maxReadyTime', '')
        
        params = {
            'apiKey': SPOONACULAR_API_KEY,
            'query': query,
            'number': 10
        }
        
        if cuisine:
            params['cuisine'] = cuisine
        if diet:
            params['diet'] = diet
        if max_ready_time:
            params['maxReadyTime'] = max_ready_time
        
        response = requests.get(f'{SPOONACULAR_BASE_URL}/complexSearch', params=params)
        response.raise_for_status()
        
        data = response.json()
        recipes = data.get('results', [])
        
        return jsonify({
            'success': True,
            'recipes': recipes,
            'total_results': data.get('totalResults', 0)
        })
        
    except Exception as e:
        return jsonify({'error': f'An error occurred: {str(e)}'}), 500

@app.route('/api/search-recipes-hybrid', methods=['POST'])
def search_recipes_hybrid():
    """Search for recipes using both Spoonacular and ChatGPT"""
    try:
        data = request.get_json()
        ingredients = data.get('ingredients', [])
        use_chatgpt = data.get('use_chatgpt', True)
        max_recipes = data.get('max_recipes', 5)
        
        if not ingredients:
            return jsonify({'error': 'No ingredients provided'}), 400
        
        all_recipes = []
        
        # 1. Get recipes from Spoonacular
        if SPOONACULAR_API_KEY:
            spoonacular_recipes = get_spoonacular_recipes(ingredients, max_recipes // 2)
            all_recipes.extend(spoonacular_recipes)
        
        # 2. Generate recipes with ChatGPT
        if use_chatgpt and OPENAI_API_KEY:
            chatgpt_recipes = generate_chatgpt_recipes(ingredients, max_recipes // 2)
            all_recipes.extend(chatgpt_recipes)
        
        return jsonify({
            'success': True,
            'recipes': all_recipes,
            'total_found': len(all_recipes),
            'sources': {
                'spoonacular': len([r for r in all_recipes if r.get('source') == 'spoonacular']),
                'chatgpt': len([r for r in all_recipes if r.get('source') == 'chatgpt'])
            }
        })
        
    except Exception as e:
        return jsonify({'error': f'An error occurred: {str(e)}'}), 500

def get_spoonacular_recipes(ingredients, max_recipes):
    """Get recipes from Spoonacular API"""
    try:
        ingredients_str = ','.join(ingredients)
        params = {
            'apiKey': SPOONACULAR_API_KEY,
            'ingredients': ingredients_str,
            'number': max_recipes * 2,  # Get more to filter
            'ranking': 1,  # Minimize missing ingredients
            'ignorePantry': True
        }
        
        response = requests.get(f'{SPOONACULAR_BASE_URL}/findByIngredients', params=params)
        response.raise_for_status()
        recipes = response.json()
        
        # Get detailed info for top recipes
        detailed_recipes = []
        for recipe in recipes[:max_recipes]:
            recipe_id = recipe['id']
            detailed_response = requests.get(
                f'{SPOONACULAR_BASE_URL}/{recipe_id}/information',
                params={'apiKey': SPOONACULAR_API_KEY}
            )
            if detailed_response.status_code == 200:
                detailed_recipe = detailed_response.json()
                
                # Get nutrition info
                nutrition_response = requests.get(
                    f'{SPOONACULAR_BASE_URL}/{recipe_id}/nutritionWidget.json',
                    params={'apiKey': SPOONACULAR_API_KEY}
                )
                nutrition_data = {}
                if nutrition_response.status_code == 200:
                    nutrition_data = nutrition_response.json()
                
                detailed_recipes.append({
                    'id': f"spoonacular_{recipe_id}",
                    'title': recipe['title'],
                    'image': recipe['image'],
                    'used_ingredients': recipe['usedIngredientCount'],
                    'missed_ingredients': recipe['missedIngredientCount'],
                    'instructions': detailed_recipe.get('instructions', 'No instructions available'),
                    'ready_in_minutes': detailed_recipe.get('readyInMinutes', 'Unknown'),
                    'servings': detailed_recipe.get('servings', 'Unknown'),
                    'source_url': detailed_recipe.get('sourceUrl', ''),
                    'summary': detailed_recipe.get('summary', ''),
                    'cuisines': detailed_recipe.get('cuisines', []),
                    'diets': detailed_recipe.get('diets', []),
                    'extended_ingredients': detailed_recipe.get('extendedIngredients', []),
                    'vegetarian': detailed_recipe.get('vegetarian', False),
                    'vegan': detailed_recipe.get('vegan', False),
                    'gluten_free': detailed_recipe.get('glutenFree', False),
                    'dairy_free': detailed_recipe.get('dairyFree', False),
                    'health_score': detailed_recipe.get('healthScore', 0),
                    'nutrition': nutrition_data,
                    'source': 'spoonacular'
                })
        
        return detailed_recipes
        
    except Exception as e:
        print(f"Error getting Spoonacular recipes: {e}")
        return []

def generate_chatgpt_recipes(ingredients, max_recipes):
    """Generate recipes using ChatGPT"""
    try:
        ingredients_str = ', '.join(ingredients)
        
        prompt = f"""
        Create {max_recipes} unique and delicious recipes using these ingredients: {ingredients_str}.
        
        For each recipe, provide:
        1. A creative recipe name
        2. Complete cooking instructions
        3. Estimated cooking time
        4. Number of servings
        5. Additional ingredients needed (if any)
        6. Dietary tags (vegetarian, vegan, gluten-free, etc.)
        7. Brief description
        
        Format the response as a JSON array with this structure:
        [
          {{
            "title": "Recipe Name",
            "instructions": "Step-by-step cooking instructions...",
            "ready_in_minutes": 30,
            "servings": 4,
            "additional_ingredients": ["salt", "pepper"],
            "dietary_tags": ["vegetarian"],
            "description": "Brief description of the dish",
            "difficulty": "easy/medium/hard"
          }}
        ]
        
        Make sure the recipes are creative, practical, and delicious. Use the provided ingredients as the main components.
        """
        
        headers = {
            'Authorization': f'Bearer {OPENAI_API_KEY}',
            'Content-Type': 'application/json'
        }
        
        data = {
            'model': 'gpt-3.5-turbo',
            'messages': [
                {
                    'role': 'system',
                    'content': 'You are a professional chef and recipe creator. Create practical, delicious recipes using the provided ingredients.'
                },
                {
                    'role': 'user',
                    'content': prompt
                }
            ],
            'temperature': 0.7,
            'max_tokens': 2000
        }
        
        response = requests.post('https://api.openai.com/v1/chat/completions', headers=headers, json=data)
        response.raise_for_status()
        
        result = response.json()
        content = result['choices'][0]['message']['content']
        
        # Parse the JSON response
        try:
            chatgpt_recipes = json.loads(content)
        except json.JSONDecodeError:
            # If JSON parsing fails, try to extract JSON from the response
            import re
            json_match = re.search(r'\[.*\]', content, re.DOTALL)
            if json_match:
                chatgpt_recipes = json.loads(json_match.group())
            else:
                return []
        
        # Convert to our format
        formatted_recipes = []
        for i, recipe in enumerate(chatgpt_recipes):
            formatted_recipes.append({
                'id': f"chatgpt_{i}",
                'title': recipe.get('title', f'Custom Recipe {i+1}'),
                'image': 'https://via.placeholder.com/400x300?text=AI+Generated+Recipe',
                'instructions': recipe.get('instructions', 'Instructions not available'),
                'ready_in_minutes': recipe.get('ready_in_minutes', 'Unknown'),
                'servings': recipe.get('servings', 'Unknown'),
                'additional_ingredients': recipe.get('additional_ingredients', []),
                'dietary_tags': recipe.get('dietary_tags', []),
                'description': recipe.get('description', ''),
                'difficulty': recipe.get('difficulty', 'medium'),
                'vegetarian': 'vegetarian' in recipe.get('dietary_tags', []),
                'vegan': 'vegan' in recipe.get('dietary_tags', []),
                'gluten_free': 'gluten-free' in recipe.get('dietary_tags', []),
                'dairy_free': 'dairy-free' in recipe.get('dietary_tags', []),
                'source': 'chatgpt',
                'nutrition': {
                    'calories': 'Estimated',
                    'protein': 'Estimated',
                    'carbs': 'Estimated',
                    'fat': 'Estimated'
                }
            })
        
        return formatted_recipes
        
    except Exception as e:
        print(f"Error generating ChatGPT recipes: {e}")
        return []

@app.route('/api/generate-custom-recipe', methods=['POST'])
def generate_custom_recipe():
    """Generate a single custom recipe using ChatGPT"""
    try:
        data = request.get_json()
        ingredients = data.get('ingredients', [])
        cuisine_style = data.get('cuisine_style', '')
        dietary_restrictions = data.get('dietary_restrictions', [])
        
        if not ingredients:
            return jsonify({'error': 'No ingredients provided'}), 400
        
        if not OPENAI_API_KEY:
            return jsonify({'error': 'OpenAI API key not configured'}), 500
        
        ingredients_str = ', '.join(ingredients)
        cuisine_text = f" in {cuisine_style} style" if cuisine_style else ""
        dietary_text = f" that is {', '.join(dietary_restrictions)}" if dietary_restrictions else ""
        
        prompt = f"""
        Create a unique and delicious recipe using these ingredients: {ingredients_str}{cuisine_text}{dietary_text}.
        
        Provide a complete recipe with:
        1. Creative recipe name
        2. Detailed step-by-step cooking instructions
        3. Estimated cooking time
        4. Number of servings
        5. Additional ingredients needed (if any)
        6. Dietary information
        7. Brief description
        8. Cooking tips
        
        Format as JSON:
        {{
            "title": "Recipe Name",
            "instructions": "Detailed instructions...",
            "ready_in_minutes": 30,
            "servings": 4,
            "additional_ingredients": ["salt", "pepper"],
            "dietary_tags": ["vegetarian"],
            "description": "Description",
            "cooking_tips": "Helpful tips",
            "difficulty": "easy/medium/hard"
        }}
        """
        
        headers = {
            'Authorization': f'Bearer {OPENAI_API_KEY}',
            'Content-Type': 'application/json'
        }
        
        data = {
            'model': 'gpt-3.5-turbo',
            'messages': [
                {
                    'role': 'system',
                    'content': 'You are a professional chef. Create practical, delicious recipes.'
                },
                {
                    'role': 'user',
                    'content': prompt
                }
            ],
            'temperature': 0.8,
            'max_tokens': 1500
        }
        
        response = requests.post('https://api.openai.com/v1/chat/completions', headers=headers, json=data)
        response.raise_for_status()
        
        result = response.json()
        content = result['choices'][0]['message']['content']
        
        # Parse JSON response
        try:
            recipe_data = json.loads(content)
        except json.JSONDecodeError:
            import re
            json_match = re.search(r'\{.*\}', content, re.DOTALL)
            if json_match:
                recipe_data = json.loads(json_match.group())
            else:
                return jsonify({'error': 'Failed to parse recipe response'}), 500
        
        formatted_recipe = {
            'id': f"chatgpt_custom_{hash(content) % 10000}",
            'title': recipe_data.get('title', 'Custom Recipe'),
            'image': 'https://via.placeholder.com/400x300?text=AI+Generated+Recipe',
            'instructions': recipe_data.get('instructions', 'Instructions not available'),
            'ready_in_minutes': recipe_data.get('ready_in_minutes', 'Unknown'),
            'servings': recipe_data.get('servings', 'Unknown'),
            'additional_ingredients': recipe_data.get('additional_ingredients', []),
            'dietary_tags': recipe_data.get('dietary_tags', []),
            'description': recipe_data.get('description', ''),
            'cooking_tips': recipe_data.get('cooking_tips', ''),
            'difficulty': recipe_data.get('difficulty', 'medium'),
            'vegetarian': 'vegetarian' in recipe_data.get('dietary_tags', []),
            'vegan': 'vegan' in recipe_data.get('dietary_tags', []),
            'gluten_free': 'gluten-free' in recipe_data.get('dietary_tags', []),
            'dairy_free': 'dairy-free' in recipe_data.get('dietary_tags', []),
            'source': 'chatgpt',
            'nutrition': {
                'calories': 'Estimated',
                'protein': 'Estimated',
                'carbs': 'Estimated',
                'fat': 'Estimated'
            }
        }
        
        return jsonify({
            'success': True,
            'recipe': formatted_recipe
        })
        
    except Exception as e:
        return jsonify({'error': f'An error occurred: {str(e)}'}), 500

if __name__ == '__main__':
    if not SPOONACULAR_API_KEY:
        print("Warning: SPOONACULAR_API_KEY not found in environment variables!")
        print("Please add your Spoonacular API key to the .env file")
    
    if not OPENAI_API_KEY:
        print("Warning: OPENAI_API_KEY not found in environment variables!")
        print("Please add your OpenAI API key to the .env file")
    
    print("🚀 Recipe API Server starting...")
    print("📡 Available endpoints:")
    print("   POST /api/search-recipes - Search recipes by ingredients (with all info)")
    print("   POST /api/search-recipes-strict - Search with minimal missing ingredients")
    print("   POST /api/search-recipes-only-ingredients - Search using ONLY your ingredients")
    print("   GET  /api/recipe-details/{id} - Get complete recipe details with nutrition")
    print("   GET  /api/recipe-nutrition/{id} - Get detailed nutrition facts")
    print("   GET  /api/ingredient-suggestions?query=chicken - Get ingredient suggestions")
    print("   GET  /api/health - Health check")
    print("   GET  /api/recipes/{id} - Get basic recipe details")
    print("   POST /api/search-recipes-advanced - Advanced recipe search")
    print("   POST /api/search-recipes-hybrid - Search with hybrid Spoonacular + ChatGPT")
    print("   POST /api/generate-custom-recipe - Generate a single custom recipe")
    print("🌐 Server will be available at: http://localhost:4000")
    
    app.run(debug=True, host='0.0.0.0', port=4000) 