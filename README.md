# 🍳 Fridge Recipe Finder

A web application that helps you find delicious recipes based on the ingredients you have in your fridge. Simply input your available ingredients and get personalized recipe suggestions!

## Features

- **Ingredient-based Recipe Search**: Enter the ingredients you have and find recipes that use them
- **Beautiful UI**: Modern, responsive design with a user-friendly interface
- **Recipe Details**: View cooking time, servings, instructions, and missing ingredients
- **Real-time Search**: Get instant recipe suggestions from the Spoonacular API
- **Mobile Responsive**: Works perfectly on desktop, tablet, and mobile devices

## Setup Instructions

### 1. Get a Spoonacular API Key

1. Go to [Spoonacular Food API](https://spoonacular.com/food-api)
2. Sign up for a free account
3. Get your API key from your dashboard
4. The free tier allows 150 requests per day

### 2. Set Up Environment Variables

1. Rename `env_template.txt` to `.env`
2. Replace `your_api_key_here` with your actual Spoonacular API key:

```
SPOONACULAR_API_KEY=your_actual_api_key_here
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the Application

```bash
python main.py
```

The app will be available at `http://localhost:5000`

## How to Use

1. **Open the app** in your web browser
2. **Add ingredients** by typing them in the input field and clicking "Add" or pressing Enter
3. **Click "Find Recipes"** to search for recipes using your ingredients
4. **Browse results** - you'll see recipe cards with:
   - Recipe title and image
   - Cooking time and servings
   - Number of ingredients used vs. missing
   - Brief instructions
   - Link to full recipe (if available)

## API Endpoints

- `GET /` - Main page with ingredient input form
- `POST /search_recipes` - Search for recipes based on ingredients
- `GET /get_ingredient_suggestions` - Get ingredient suggestions for autocomplete

## Project Structure

```
recipe_app/
├── main.py              # Flask application
├── requirements.txt     # Python dependencies
├── .env                 # Environment variables (create from env_template.txt)
├── .gitignore          # Git ignore file
├── README.md           # This file
└── templates/
    └── index.html      # Main HTML template
```

## Technologies Used

- **Backend**: Flask (Python)
- **Frontend**: HTML, CSS, JavaScript
- **API**: Spoonacular Food API
- **Styling**: Custom CSS with modern design

## Troubleshooting

### Common Issues

1. **"API request failed" error**: Check that your Spoonacular API key is correct and you haven't exceeded your daily limit
2. **No recipes found**: Try adding more ingredients or different ones
3. **App won't start**: Make sure all dependencies are installed and the `.env` file is properly configured

### API Limits

- Free Spoonacular accounts have 150 requests per day
- Each recipe search counts as 1 request
- Each detailed recipe lookup counts as 1 additional request

## Contributing

Feel free to fork this project and add new features like:
- Recipe favorites
- Ingredient categories
- Dietary restrictions
- Recipe ratings and reviews
- Shopping list generation

## License

This project is open source and available under the MIT License. 