# AutoMate AI 🚗

### AI-Powered Automotive Parts E-Commerce and Recommendation System

AutoMate AI is a full-stack automotive parts e-commerce platform that helps customers find vehicle-related spare parts, manage purchases, and receive AI-based product recommendations.

The platform also provides administrators with inventory management, order tracking, sales analytics, and machine-learning-based sales forecasting.

## 🚀 Key Features

### 1. User Management
- User registration and login
- Secure password hashing
- Customer and administrator roles

### 2. Vehicle Selection
- Select vehicle brand, model, and year
- Find compatible automotive products
- Display available stock

### 3. Product Management
- Browse automotive products
- Add new products
- Update product information
- Delete products
- Manage inventory and stock

### 4. Shopping Cart and Orders
- Add products to cart
- Update product quantities
- Remove cart items
- Place orders
- View order history
- Track order status

### 5. AI Product Recommendations
- Machine-learning-based product recommendations
- TF-IDF text similarity
- Cosine similarity
- Vehicle brand and model relevance scoring
- Recommendation explanations

**Note:** AI recommendations indicate relevance, not verified vehicle compatibility. Compatibility is checked separately.

### 6. Sales Analytics
- Total sales revenue
- Number of valid orders
- Products sold
- Best-selling product
- Daily sales reports

### 7. Sales Forecasting
- Random Forest Regression
- Historical sales analysis
- Lag-based feature engineering
- Rolling average features
- Mean Absolute Error (MAE) evaluation
- Seven-day sales prediction

The forecasting model requires sufficient real sales history before training.


## 📸 Project Screenshots

### Home Page
![AutoMate AI Home Page](screenshots/01-home-page.webp)

### Admin Dashboard & Sales Forecast
![Admin Dashboard](screenshots/02-admin-dashboard-forecast.webp)

### Compatible Parts & AI Recommendations
![AI Recommendations](screenshots/03-compatible-parts-ai-recommendations.webp)

### Customer Orders
![My Orders](screenshots/04-my-orders.webp)

### Product Management & Customer Management
![Product Management](screenshots/05-product-management-orders-users.webp)

## 🛠️ Technologies Used

| Category | Technologies |
|---|---|
| Backend | Python, Flask |
| Frontend | HTML, CSS, JavaScript |
| Database | SQLite |
| Machine Learning | Scikit-learn |
| Data Processing | Pandas, NumPy |
| Version Control | Git, GitHub |

## 📂 Project Structure

```text
AutoMate-AI/
│
├── app.py
├── admin_setup.py
├── requirements.txt
├── .gitignore
│
├── database/
│   ├── db.py
│   └── seed.py
│
├── datasets/
│   └── recommendation_data.csv
│
├── ml/
│   ├── recommendation.py
│   ├── sales_prediction.py
│   └── forecasting.py
│
├── templates/
│   ├── index.html
│   ├── login.html
│   ├── register.html
│   ├── admin.html
│   ├── admin_products.html
│   ├── cart.html
│   └── my_orders.html
│
└── static/
    ├── css/
    │   └── style.css
    └── js/
        └── vehicle.js
```

## ⚙️ Installation and Setup

### Step 1: Clone the Repository

```bash
git clone https://github.com/KirubaStark001-spec/AutoMate-AI.git
```

### Step 2: Navigate to the Project

```bash
cd AutoMate-AI
```

### Step 3: Create a Virtual Environment

```bash
python -m venv .venv
```

### Step 4: Activate Virtual Environment

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### Step 5: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 6: Run the Application

```bash
python app.py
```

### Step 7: Open in Browser

```text
http://127.0.0.1:5000
```

## 🧠 Machine Learning Methodology

### Product Recommendation

The recommendation module uses:
- TF-IDF vectorization
- Cosine similarity
- Brand matching
- Vehicle model matching
- Product category relevance

The system combines these relevance signals to rank products.

### Sales Forecasting

The forecasting module uses Random Forest Regression.

Features include:
- Previous day's sales
- Previous seven-day sales
- Seven-day rolling average
- Day of the week
- Month

Model evaluation uses Mean Absolute Error (MAE).

Forecasting becomes available after sufficient real sales history is collected.

## 🔐 Security

- Password hashing
- Role-based admin access
- Database parameterized queries
- Git ignore rules for local database and environment files

## 🔮 Future Enhancements

- Online payment integration
- Advanced vehicle compatibility database
- Improved sales forecasting with larger datasets
- Product image management
- Customer reviews and ratings
- Cloud deployment
- Advanced analytics dashboard

## 👨‍💻 Developer

**AutoMate AI**

AI-powered automotive e-commerce and recommendation platform.

## 📄 License

This project is developed for educational and portfolio purposes.
