# 🍔 FoodRush — Online Food Ordering Web App

A beginner-to-intermediate **full-stack web application** built with **Python (Flask)**, **SQLite**, **Bootstrap 5**, and **Jinja2 templates**. Users can browse a food menu, manage a cart, place orders, and admins can manage menu items — all in a clean, responsive UI.

> 💼 Built as a GitHub portfolio project to demonstrate real-world web development skills.

---

## 📸 Screenshots

## Screenshots

### Home Page
![Home Page](screenshots/home.png)

### Cart Page
![Cart Page](screenshots/cart.png)

### Checkout Page
![Checkout Page](screenshots/checkout.png)

### Order Success
![Order Success](screenshots/order.png)

### Admin Panel
![Admin Panel](screenshots/admin.png)


---

## ✨ Features

### 👤 User Features
- 🏠 **Home Page** — Browse food items by category (Pizza, Burgers, Pasta, Salads, Drinks, Wraps)
- 🛒 **Cart System** — Add, update quantities, remove items; cart persists via session
- 💳 **Checkout** — Enter name and delivery address; see full order summary with tax
- ✅ **Order Confirmation** — Success page with confetti animation and complete order details

### 🛡️ Admin Features
- ➕ **Add Menu Items** — Add new food items with name, price, image URL, and category
- 🗑️ **Delete Menu Items** — Remove items from the menu
- 📋 **View All Orders** — See all placed orders with customer info and totals
- 🔍 **Live Menu Search** — Filter menu items in the admin table in real-time

### 🎨 UI/UX
- Fully **responsive** Bootstrap 5 layout (mobile-friendly)
- Sticky navigation bar with cart item count badge
- Smooth scroll, card hover effects, and IntersectionObserver animations
- Flash messages for user feedback
- Live image preview when adding food items in admin panel

---

## 🗂️ Project Structure

```
food_ordering_app/
│
├── app.py                  # Flask routes, DB helpers, app logic
├── database.db             # SQLite database (auto-created on first run)
├── requirements.txt        # Python dependencies
├── README.md               # Project documentation
│
├── templates/
│   ├── base.html           # Base layout with navbar, footer, flash messages
│   ├── home.html           # Menu / homepage
│   ├── cart.html           # Shopping cart
│   ├── checkout.html       # Order form
│   ├── order_success.html  # Confirmation page
│   └── admin.html          # Admin panel
│
└── static/
    ├── css/
    │   └── style.css       # Custom styles
    └── images/             # (Optional) local images
```

---

## 🗄️ Database Schema

```sql
-- Food menu items
CREATE TABLE foods (
    id       INTEGER PRIMARY KEY AUTOINCREMENT,
    name     TEXT    NOT NULL,
    price    REAL    NOT NULL,
    image    TEXT    NOT NULL,
    category TEXT    DEFAULT 'Main'
);

-- Customer orders
CREATE TABLE orders (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_name TEXT    NOT NULL,
    address       TEXT    NOT NULL,
    total         REAL    NOT NULL,
    created_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Items within each order
CREATE TABLE order_items (
    id        INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id  INTEGER NOT NULL,
    food_id   INTEGER NOT NULL,
    food_name TEXT    NOT NULL,
    price     REAL    NOT NULL,
    quantity  INTEGER NOT NULL DEFAULT 1,
    FOREIGN KEY (order_id) REFERENCES orders(id),
    FOREIGN KEY (food_id)  REFERENCES foods(id)
);
```

---

## 🚀 Getting Started

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)

---

### Installation & Running Locally

**1. Clone the repository**
```bash
git clone https://github.com/YOUR_USERNAME/food_ordering_app.git
cd food_ordering_app
```

**2. Create a virtual environment** _(recommended)_
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS / Linux
python3 -m venv venv
source venv/bin/activate
```

**3. Install dependencies**
```bash
pip install -r requirements.txt
```

**4. Run the application**
```bash
python app.py
```

**5. Open in your browser**
```
http://127.0.0.1:5000
```

> The database (`database.db`) and 12 sample food items are created automatically on first run. No extra setup needed!

---

## 📌 Pages & Routes

| Route | Method | Description |
|-------|--------|-------------|
| `/` | GET | Home page — browse menu |
| `/add_to_cart/<id>` | POST | Add item to cart |
| `/cart` | GET | View cart |
| `/update_cart/<id>` | POST | Update item quantity |
| `/remove_from_cart/<id>` | POST | Remove item from cart |
| `/clear_cart` | POST | Empty the cart |
| `/checkout` | GET/POST | Checkout form & order submission |
| `/order_success/<id>` | GET | Order confirmation page |
| `/admin` | GET/POST | Admin panel — view/add items & orders |
| `/admin/delete_food/<id>` | POST | Delete a food item |

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Python 3, Flask |
| Database | SQLite (via Python's built-in `sqlite3`) |
| Frontend | HTML5, CSS3, Bootstrap 5 |
| Templating | Jinja2 |
| Fonts | Syne + DM Sans (Google Fonts) |
| Icons | Bootstrap Icons |

---

## 💡 Possible Extensions

- 🔐 User authentication (Flask-Login)
- 📧 Order confirmation email (Flask-Mail)
- 🖼️ Local image upload (Flask file uploads)
- 💳 Payment integration (Stripe)
- 🗺️ Live delivery tracking
- 📊 Admin dashboard with sales charts

---

## 📄 License

This project is open-source and available under the [MIT License](LICENSE).

---

## 🙌 Acknowledgements

- Food images from [Unsplash](https://unsplash.com)
- UI components from [Bootstrap 5](https://getbootstrap.com)
- Icons from [Bootstrap Icons](https://icons.getbootstrap.com)
