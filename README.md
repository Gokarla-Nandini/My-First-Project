# 🐓 fieldnote / OS — Poultry Farm Management System

A calm, easy-to-use web application for managing the daily operations of a poultry farm. Keep birds, feed, health records, egg production, staff, sales and expenses in one place, with a live overview of how the farm is doing.

Built as a B.Tech Software Engineering project.

---

## ✨ Features

- **Secure login** with a clean split-screen sign-in page
- **Overview dashboard** showing:
  - Total bird population
  - Good eggs recorded
  - Total revenue and total expenses
  - Net financial position with revenue vs. expense bars
  - Recent sales
- **Seven management modules**, each with add, edit, delete and search:
  | Module | What it tracks |
  |---|---|
  | 🐓 Bird Management | Batches, breed, quantity, purchase date, status |
  | 🌽 Feed Inventory | Feed type, quantity (kg), unit cost, date |
  | 💉 Health & Vaccination | Vaccines and medicines per batch, status, date |
  | 🥚 Egg Production | Daily good and damaged eggs per batch |
  | 🧑‍🌾 Team & Employees | Staff name, role, phone, monthly salary |
  | 🧾 Sales & Revenue | Products sold, quantity, unit amount |
  | 💰 Expenses | Category, description, amount, date |
- **Export to CSV** for every module
- **Responsive design** that works on desktop and mobile

---

## 🛠️ Tech Stack

- **Backend:** Python, Flask
- **Database:** SQLite
- **Frontend:** HTML, CSS, JavaScript (Jinja2 templates)
- **Fonts:** Playfair Display, DM Sans (Google Fonts)

---

## 📁 Project Structure

```
fieldnote/
├── app.py              # Flask app: routes, database, login
├── requirements.txt    # Python dependencies
├── static/
│   ├── style.css       # All styling
│   └── img/hero.jpg    # Hero image
└── templates/
    ├── base.html       # Common page layout
    ├── login.html      # Login page
    ├── app.html        # Sidebar and top bar
    ├── overview.html   # Dashboard
    ├── list.html       # Table view for each module
    └── form.html       # Add / edit form
```

---

## 🚀 Getting Started

### Prerequisites
- Python 3.9 or newer
- pip

### Installation

```bash
# 1. Clone the repository
git clone https://github.com/YOUR-USERNAME/YOUR-REPO.git
cd YOUR-REPO

# 2. (Optional) create a virtual environment
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run the app
python app.py
```

Open **http://127.0.0.1:5000** in your browser. The database (`farm.db`) is created automatically with sample data on first run.

### Demo login

| Username | Password |
|---|---|
| `admin` | `Farm@123` |

> ⚠️ Change the login details and `app.secret_key` in `app.py` before using this for anything real.

---

## 🌐 Deployment

GitHub Pages cannot run Flask apps. To get a live link, deploy to a Python host such as **Render** or **PythonAnywhere**:

1. Push this project to GitHub
2. Create a new Web Service on [Render](https://render.com) and connect the repository
3. Build command: `pip install -r requirements.txt gunicorn`
4. Start command: `gunicorn app:app`

Note: on free hosting plans the SQLite file may reset when the app redeploys. Use a hosted database such as PostgreSQL if you need permanent records.

---

## 🔮 Future Improvements

- Charts for egg production and monthly profit
- Multiple users with different roles
- Low-stock alerts for feed
- Vaccination reminders
- PDF reports

---

## 📄 License

This project is for educational purposes. Feel free to use and modify it.

## 👩‍💻 Author

**Gokarla Nandini**
B.Tech Computer Science (Artificial Intelligence)
