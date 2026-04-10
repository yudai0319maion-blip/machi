from flask import Flask, render_template, request, redirect, url_for, jsonify, send_from_directory
from database import get_db, init_db
from collections import defaultdict

app = Flask(__name__)

@app.route('/manifest.json')
def manifest():
    return send_from_directory('static', 'manifest.json', mimetype='application/manifest+json')


@app.route('/service-worker.js')
def service_worker():
    return send_from_directory('static', 'service-worker.js', mimetype='application/javascript')


@app.route('/')
def index():
    db = get_db()
    recipes = db.execute('SELECT * FROM recipes ORDER BY category, name').fetchall()
    db.close()
    return render_template('index.html', recipes=recipes)


@app.route('/generate', methods=['POST'])
def generate():
    people_count = int(request.form.get('people_count', 1))
    recipe_ids = request.form.getlist('recipe_ids')
    times_list = request.form.getlist('times')

    if not recipe_ids:
        return redirect(url_for('index'))

    db = get_db()

    # 食材を集計
    totals = defaultdict(lambda: defaultdict(float))  # {ingredient_name: {unit: amount}}
    selected_menus = []

    for recipe_id, times in zip(recipe_ids, times_list):
        times = int(times) if times else 1
        recipe = db.execute('SELECT * FROM recipes WHERE id = ?', (recipe_id,)).fetchone()
        if not recipe:
            continue

        ingredients = db.execute(
            'SELECT * FROM ingredients WHERE recipe_id = ?', (recipe_id,)
        ).fetchall()

        # 倍率: (人数 / 基準人数) × 回数
        ratio = (people_count / recipe['servings']) * times

        for ing in ingredients:
            totals[ing['name']][ing['unit']] += ing['amount'] * ratio

        selected_menus.append({'recipe': recipe, 'times': times})

    # 集計結果をフラットなリストに
    items = []
    for name, units in totals.items():
        for unit, amount in units.items():
            items.append({'name': name, 'amount': amount, 'unit': unit})

    items.sort(key=lambda x: x['name'])

    db.close()
    return render_template('result.html',
                           people_count=people_count,
                           selected_menus=selected_menus,
                           items=items)


# ===== レシピ管理 =====

@app.route('/recipes')
def recipes():
    db = get_db()
    recipes = db.execute('SELECT * FROM recipes ORDER BY category, name').fetchall()
    db.close()
    return render_template('recipes.html', recipes=recipes)


@app.route('/recipes/new', methods=['GET', 'POST'])
def new_recipe():
    if request.method == 'POST':
        name = request.form['name'].strip()
        category = request.form.get('category', '').strip()
        servings = int(request.form.get('servings', 1))

        ing_names = request.form.getlist('ing_name')
        ing_amounts = request.form.getlist('ing_amount')
        ing_units = request.form.getlist('ing_unit')

        db = get_db()
        cur = db.execute(
            'INSERT INTO recipes (name, category, servings) VALUES (?, ?, ?)',
            (name, category, servings)
        )
        recipe_id = cur.lastrowid

        for n, a in zip(ing_names, ing_amounts):
            if n.strip():
                db.execute(
                    'INSERT INTO ingredients (recipe_id, name, amount, unit) VALUES (?, ?, ?, ?)',
                    (recipe_id, n.strip(), int(a) if a else 1, '')
                )

        db.commit()
        db.close()
        return redirect(url_for('recipes'))

    return render_template('recipe_form.html', recipe=None, ingredients=[])


@app.route('/recipes/<int:recipe_id>/edit', methods=['GET', 'POST'])
def edit_recipe(recipe_id):
    db = get_db()

    if request.method == 'POST':
        name = request.form['name'].strip()
        category = request.form.get('category', '').strip()
        servings = int(request.form.get('servings', 1))

        db.execute(
            'UPDATE recipes SET name=?, category=?, servings=? WHERE id=?',
            (name, category, servings, recipe_id)
        )
        db.execute('DELETE FROM ingredients WHERE recipe_id=?', (recipe_id,))

        ing_names = request.form.getlist('ing_name')
        ing_amounts = request.form.getlist('ing_amount')
        ing_units = request.form.getlist('ing_unit')

        for n, a in zip(ing_names, ing_amounts):
            if n.strip():
                db.execute(
                    'INSERT INTO ingredients (recipe_id, name, amount, unit) VALUES (?, ?, ?, ?)',
                    (recipe_id, n.strip(), int(a) if a else 1, '')
                )

        db.commit()
        db.close()
        return redirect(url_for('recipes'))

    recipe = db.execute('SELECT * FROM recipes WHERE id=?', (recipe_id,)).fetchone()
    ingredients = db.execute('SELECT * FROM ingredients WHERE recipe_id=?', (recipe_id,)).fetchall()
    db.close()
    return render_template('recipe_form.html', recipe=recipe, ingredients=ingredients)


@app.route('/recipes/<int:recipe_id>/delete', methods=['POST'])
def delete_recipe(recipe_id):
    db = get_db()
    db.execute('DELETE FROM recipes WHERE id=?', (recipe_id,))
    db.commit()
    db.close()
    return redirect(url_for('recipes'))




if __name__ == '__main__':
    init_db()
    app.run(debug=True, host='0.0.0.0', port=8080)
