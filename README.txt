GROCERIO GROCERY - FLASK DEMO

Project structure:
Grocerio-Grocery/
  app.py
  requirements.txt
  templates/
    base.html
    home.html
    products.html
    category.html
    product_detail.html
    cart.html
    checkout.html
    order_success.html

No SQL, SQLite, database, JavaScript, or external CSS file is used.
Product data is stored in Python lists/dictionaries. Cart and last order are held in Flask's signed session cookie.
This is a learning/demo project: orders are not permanently stored and may be lost when the session expires or browser data is cleared.

Run on Windows PowerShell:
1. Open this folder in VS Code.
2. Create/activate a virtual environment (optional):
   py -m venv venv
   .\venv\Scripts\activate
3. Install Flask:
   py -m pip install -r requirements.txt
4. Run:
   py app.py
5. Open:
   http://127.0.0.1:5000

For local practice, the development secret key is already set. Before deployment, set GROCERIO_SECRET_KEY to a long random secret and do not use debug=True.
Product photos use remote Unsplash image URLs, so an internet connection is required for photos to load.
