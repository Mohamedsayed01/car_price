from flask import Flask, render_template, request, redirect, session, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3, pickle, os, secrets
import pandas as pd
import numpy as np

app = Flask(__name__)
app.secret_key = secrets.token_hex(32)

# ── Load XGBoost Model ───────────────────────────────────────
model_path = os.path.join(os.path.dirname(__file__), 'model', 'xgb_egypt_model.pkl')
with open(model_path, 'rb') as f:
    model_data = pickle.load(f)

xgb_model      = model_data['model']
le             = model_data['label_encoders']
features       = model_data['features']
BRANDS         = sorted(model_data['brands'])
BODIES         = model_data['bodies']
BRAND_TO_MODELS = model_data['brand_to_models']

def predict_price(brand, model_name, body, city, year, km, transmission, owner_str):
    row = {
        'brand_enc':     le['brand'].transform([brand])[0],
        'model_enc':     le['model'].transform([model_name])[0],
        'body_type_enc': le['body_type'].transform([body])[0],
        'city_enc':      le['city'].transform([city])[0],
        'car_age':       2025 - int(year),
        'km_driven':     int(km),
        'km_per_year':   min(int(km) / max(2025 - int(year), 1), 60000),
        'is_auto':       1 if transmission == 'Automatic' else 0,
        'owner_num':     {'First Owner':0,'Second Owner':1,'Third Owner':2}[owner_str],
        'is_luxury':     1 if brand in ['Mercedes','BMW','Audi','Porsche','Range Rover','Land Rover','Tesla'] else 0,
        'is_chinese':    1 if brand in ['MG','Chery','JAC','Jetour','Geely','BYD'] else 0,
        'is_electric':   1 if brand in ['Tesla','BYD','Polestar'] else 0,
    }
    X_new = pd.DataFrame([row])[features]
    return int(xgb_model.predict(X_new)[0])

# ── DB ───────────────────────────────────────────────────────
DB_PATH = os.path.join(os.path.dirname(__file__), 'users.db')

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_db() as conn:
        conn.executescript('''
            CREATE TABLE IF NOT EXISTS users (
                id         INTEGER  PRIMARY KEY AUTOINCREMENT,
                full_name  TEXT     NOT NULL,
                email      TEXT     UNIQUE NOT NULL,
                username   TEXT     UNIQUE NOT NULL,
                password   TEXT     NOT NULL,
                created    DATETIME DEFAULT CURRENT_TIMESTAMP
            );
            CREATE TABLE IF NOT EXISTS predictions (
                id           INTEGER  PRIMARY KEY AUTOINCREMENT,
                user_id      INTEGER  NOT NULL REFERENCES users(id),
                brand        TEXT, model TEXT, body_type TEXT,
                year         INTEGER, km_driven INTEGER,
                fuel         TEXT, transmission TEXT, owner TEXT, city TEXT,
                price        INTEGER,
                created      DATETIME DEFAULT CURRENT_TIMESTAMP
            );
        ''')
        conn.commit()

init_db()

def current_user():
    username = session.get('user')
    if not username: return None
    with get_db() as conn:
        return conn.execute('SELECT * FROM users WHERE username=?', (username,)).fetchone()

# ── Routes ───────────────────────────────────────────────────
@app.route('/')
def home():
    return render_template('home.html')

@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/api/models/<brand>')
def api_models(brand):
    models = sorted(BRAND_TO_MODELS.get(brand, []))
    return jsonify(models)

@app.route('/register', methods=['GET','POST'])
def register():
    if request.method == 'POST':
        full_name = request.form['full_name'].strip()
        email     = request.form['email'].strip().lower()
        username  = request.form['username'].strip()
        password  = request.form['password']
        if len(full_name) < 2:
            return render_template('register.html', msg='Please enter your full name.')
        if '@' not in email or '.' not in email:
            return render_template('register.html', msg='Please enter a valid email.')
        if len(username) < 3:
            return render_template('register.html', msg='Username must be at least 3 characters.')
        if len(password) < 6:
            return render_template('register.html', msg='Password must be at least 6 characters.')
        try:
            with get_db() as conn:
                conn.execute('INSERT INTO users (full_name,email,username,password) VALUES (?,?,?,?)',
                             (full_name, email, username, generate_password_hash(password)))
                conn.commit()
            return redirect('/login')
        except sqlite3.IntegrityError as e:
            msg = 'Email already registered.' if 'email' in str(e) else 'Username already taken.'
            return render_template('register.html', msg=msg)
    return render_template('register.html')

@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        username = request.form['username'].strip()
        password = request.form['password']
        with get_db() as conn:
            user = conn.execute('SELECT * FROM users WHERE username=?', (username,)).fetchone()
        if user and check_password_hash(user['password'], password):
            session['user'] = username
            return redirect('/predict')
        return render_template('login.html', msg='Invalid username or password.')
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.pop('user', None)
    return redirect('/')

@app.route('/api/predict', methods=['POST'])
def api_predict():
    if not session.get('user'):
        return jsonify({'error': 'Unauthorized'}), 401
    try:
        data = request.get_json()
        brand        = data['brand']
        model_name   = data['model']
        body         = data['body_type']
        city         = data['city']
        year         = int(data['year'])
        km           = int(data['km_driven'])
        transmission = data['transmission']
        owner        = data['owner']
        fuel         = data.get('fuel', 'Petrol')

        price = predict_price(brand, model_name, body, city, year, km, transmission, owner)

        user = current_user()
        if user:
            with get_db() as conn:
                conn.execute(
                    'INSERT INTO predictions (user_id,brand,model,body_type,year,km_driven,fuel,transmission,owner,city,price) VALUES (?,?,?,?,?,?,?,?,?,?,?)',
                    (user['id'], brand, model_name, body, year, km, fuel, transmission, owner, city, price)
                )
                conn.commit()

        return jsonify({'price': price, 'brand': brand, 'model': model_name,
                        'year': year, 'km_driven': km, 'fuel': fuel,
                        'transmission': transmission, 'owner': owner, 'city': city})
    except Exception as e:
        return jsonify({'error': str(e)}), 400

@app.route('/predict', methods=['GET','POST'])
def predict():
    if not session.get('user'):
        return redirect('/login')

    if request.method == 'POST':
        brand        = request.form['brand']
        model_name   = request.form['model']
        body         = request.form['body_type']
        city         = request.form['city']
        year         = int(request.form['year'])
        km           = int(request.form['km_driven'])
        transmission = request.form['transmission']
        owner        = request.form['owner']
        fuel         = request.form.get('fuel', 'Petrol')

        price = predict_price(brand, model_name, body, city, year, km, transmission, owner)

        user = current_user()
        if user:
            with get_db() as conn:
                conn.execute('''INSERT INTO predictions
                    (user_id,brand,model,body_type,year,km_driven,fuel,transmission,owner,city,price)
                    VALUES (?,?,?,?,?,?,?,?,?,?,?)''',
                    (user['id'], brand, model_name, body, year, km, fuel, transmission, owner, city, price))
                conn.commit()

        session['last_result'] = {
            'price': price, 'brand': brand, 'model': model_name,
            'body': body, 'year': year, 'km_driven': km,
            'fuel': fuel, 'transmission': transmission,
            'owner': owner, 'city': city
        }
        return redirect('/result')

    return render_template('predict.html', brands=BRANDS, bodies=BODIES)

@app.route('/result')
def result():
    if not session.get('user'):
        return redirect('/login')
    data = session.get('last_result')
    if not data:
        return redirect('/predict')
    return render_template('result.html', **data)

@app.route('/profile')
def profile():
    if not session.get('user'):
        return redirect('/login')
    user = current_user()
    with get_db() as conn:
        preds = conn.execute(
            'SELECT * FROM predictions WHERE user_id=? ORDER BY created DESC', (user['id'],)
        ).fetchall()
    edit_mode  = request.args.get('edit') == '1'
    update_msg = request.args.get('msg', '')
    update_ok  = request.args.get('ok') == '1'
    return render_template('profile.html', user=user, predictions=preds,
                           edit_mode=edit_mode, update_msg=update_msg, update_ok=update_ok)

@app.route('/profile/update', methods=['POST'])
def profile_update():
    if not session.get('user'):
        return redirect('/login')
    user = current_user()
    full_name    = request.form.get('full_name','').strip()
    email        = request.form.get('email','').strip().lower()
    new_password = request.form.get('new_password','').strip()
    if len(full_name) < 2:
        return redirect('/profile?edit=1&msg=Full+name+is+too+short.&ok=0')
    if '@' not in email or '.' not in email:
        return redirect('/profile?edit=1&msg=Invalid+email+address.&ok=0')
    try:
        with get_db() as conn:
            if new_password:
                if len(new_password) < 6:
                    return redirect('/profile?edit=1&msg=Password+must+be+at+least+6+characters.&ok=0')
                conn.execute('UPDATE users SET full_name=?,email=?,password=? WHERE id=?',
                             (full_name, email, generate_password_hash(new_password), user['id']))
            else:
                conn.execute('UPDATE users SET full_name=?,email=? WHERE id=?',
                             (full_name, email, user['id']))
            conn.commit()
        return redirect('/profile?msg=Profile+updated+successfully.&ok=1')
    except Exception:
        return redirect('/profile?edit=1&msg=Email+already+in+use.&ok=0')

if __name__ == '__main__':
    app.run(debug=True)
