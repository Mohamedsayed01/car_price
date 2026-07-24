# 🚗 CARVO — Egyptian Car Price Predictor

<p align="center">
  <img src="caricon.png" alt="Carvo Logo" width="120"/>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.x-blue?logo=python&logoColor=white">
  <img src="https://img.shields.io/badge/Flask-Web%20App-black?logo=flask">
  <img src="https://img.shields.io/badge/XGBoost-ML%20Model-orange">
  <img src="https://img.shields.io/badge/SQLite-Database-lightgrey?logo=sqlite">
  <img src="https://img.shields.io/badge/License-MIT-green">
</p>

<p align="center">
  <b>Know your car's true value.</b><br>
  Instant, accurate price prediction for the Egyptian car market — powered by machine learning and trained on real local data.
</p>

---

## 📖 About

**Carvo** is a full-stack web application built with **Flask** that predicts the fair market price of used cars
in Egypt. It uses a trained **XGBoost** regression model to turn a few simple inputs — brand, model, year,
mileage, city, and more — into an instant, data-driven price estimate.

Beyond the prediction engine, Carvo ships with a complete user system: secure registration and login, a
personal prediction history, and a profile dashboard — so every estimate you make is saved and easy to revisit.

---

## 🖼️ Screenshots

<p align="center">
  <img src="home.png" alt="Carvo Home Page" width="800"/>
  <br><i>Home page</i>
</p>

<p align="center">
  <img src="predict-result.png" alt="Carvo Prediction Result" width="800"/>
  <br><i>Prediction result page</i>
</p>

---

## ✨ Features

- 🔐 **Full user authentication** — register, log in, and update account details, with passwords securely hashed via `werkzeug`.
- 🤖 **Machine learning model (XGBoost)** for accurate car price predictions.
- 🏷️ **Dynamic brand/model selection** — car models update automatically based on the selected brand via an internal API.
- 🧠 **Smart feature engineering**, including:
  - Car age (`car_age`)
  - Average kilometers driven per year (`km_per_year`)
  - Automatic flags for luxury, Chinese, and electric brands
- 📊 **Per-user prediction history**, stored in a SQLite database.
- 👤 **Profile dashboard** to view/edit account details and browse past predictions.
- 🌐 **JSON API endpoints** (`/api/predict`, `/api/models/<brand>`) for AJAX-driven, asynchronous requests.

---

## 🛠️ Tech Stack

| Category | Technology |
|---|---|
| Backend | Python, Flask |
| Machine Learning | XGBoost, scikit-learn, pandas, NumPy |
| Database | SQLite3 |
| Security | Werkzeug (password hashing) |
| Frontend | HTML, CSS, JavaScript (Jinja2 templates) |

---

## 📂 Project Structure

```
car_price/
├── model/                  # Trained XGBoost model + encoders
│   └── xgb_egypt_model.pkl
├── static/                 # CSS / JS / image assets
├── templates/               # HTML pages (Jinja2)
│   ├── home.html
│   ├── about.html
│   ├── login.html
│   ├── register.html
│   ├── predict.html
│   ├── result.html
│   └── profile.html
├── app.py                  # App entry point & all routes
├── users.db                 # Users & predictions database
└── caricon.png              # Project icon
```

---

## ⚙️ Prediction Model Inputs

The model bases its prediction on the following features:

| Feature | Description |
|---|---|
| `brand` / `model` | Car brand and model |
| `body_type` | Body/chassis type |
| `city` | City |
| `year` | Manufacturing year |
| `km_driven` | Total kilometers driven |
| `transmission` | Automatic / Manual |
| `owner` | Number of previous owners |
| `fuel` | Fuel type |

---

## 🚀 Getting Started

### Prerequisites
- Python 3.x
- pip

### Installation

```bash
# 1. Clone the repository
git clone https://github.com/Mohamedsayed01/car_price.git
cd car_price

# 2. (Optional but recommended) create a virtual environment
python -m venv venv
source venv/bin/activate   # On Windows: venv\Scripts\activate

# 3. Install dependencies
pip install flask pandas numpy xgboost scikit-learn werkzeug

# 4. Run the app
python app.py
```

Then open your browser at:
```
http://127.0.0.1:5000
```

> ⚠️ Make sure `model/xgb_egypt_model.pkl` exists before running the app — it's required for predictions to work.

---

## 🖥️ Usage

1. Create a new account on the **Register** page.
2. Log in with your credentials.
3. On the **Predict** page, enter your car's details (brand, model, year, mileage, etc.).
4. Get an instant price estimate on the **Result** page.
5. Review all your past predictions from the **Profile** page.

---

## 🗺️ Roadmap

- [ ] Public API endpoint (no login required) for demo/testing purposes.
- [ ] Improve model accuracy with more data and features.
- [ ] Export price estimates as a PDF report.
- [ ] Deploy the project (Render / Railway / Heroku).

---

## 🤝 Contributing

Contributions are welcome! To contribute:

1. Fork the project
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

---

## 📄 License

This project is licensed under the **MIT License** — feel free to use and build on it, with attribution.

---

## 👤 Author

**Mohamed Sayed**
🔗 [GitHub](https://github.com/Mohamedsayed01)

---

<p align="center">Made with ❤️ in Egypt 🇪🇬</p>
