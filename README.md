# 🛒 GrocerIQ – AI-Based Grocery Intelligence System

An intelligent web application that helps users manage household grocery inventory using **AI-based predictions** and enables **smart shopping decisions** through price comparison across stores.

---

## 🚀 Features

### 👤 User Features

* 📦 Manage grocery inventory
* 📊 AI-based prediction of stock depletion
* ⚠️ Smart alerts (Critical / Warning / Good)
* 🛍️ Auto-generated shopping list
* 📈 Consumption tracking & learning system
* 💰 Cheapest store recommendation for each item

---

### 🏪 Store Manager Features

* 💵 Manage product pricing
* 📊 View customer demand trends
* 🧠 Identify high-demand items
* 🏷️ Compete with other stores using price comparison

---

## 🧠 AI Logic Used

* Predicts number of days stock will last:

  ```
  days_left = current_stock / consumption_rate
  ```
* Updates consumption rate dynamically based on last 7 usage logs
* Generates smart shopping list for items with ≤ 5 days left

---

## 🛠️ Tech Stack

* **Backend:** Python (Flask)
* **Database:** SQLite
* **Frontend:** HTML (Jinja Templates)
* **Others:** Sessions, Flash Messaging

---

## 📁 Project Structure

```
GrocerIQ/
│
├── app.py
├── groceriq.db (ignored)
├── requirements.txt
├── .gitignore
└── templates/
```

---

## ⚙️ Installation & Setup

### 1️⃣ Clone the repository

```bash
git clone https://github.com/your-username/GrocerIQ-with-Login.git
cd GrocerIQ-with-Login
```

### 2️⃣ Install dependencies

```bash
pip install -r requirements.txt
```

### 3️⃣ Run the application

```bash
python app.py
```

### 4️⃣ Open in browser

```
http://127.0.0.1:5000/
```

---

## 🔐 Demo Credentials

### 👤 Users

* user1 / pass123
* user2 / pass123

### 🏪 Managers

* dmart / dmart123
* blinkit / blink123
* reliance / reli123

---

## 📊 Database Tables

* **users** → Stores login & role
* **inventory** → User grocery items
* **prices** → Store pricing data
* **usage_log** → Tracks consumption

---

## 🎯 Key Highlights

* 🔥 Real-world problem solving (household + retail)
* 🤖 AI-based prediction system
* 📈 Dynamic learning from user behavior
* 🛒 Smart shopping optimization
* 🏪 Dual-role system (User + Manager)

---

## 🧑‍💻 Authors

**Neer Marvaniya**
* BTech CE – Semester IV
* Python for Data Science (BTCE403T)
* Institute of Advanced Research, Gandhinagar

**Veer Parsaniya**
* BTech CE – Semester IV
* Python for Data Science (BTCE403T)
* Institute of Advanced Research, Gandhinagar

---

## ⭐ If you like this project

Give it a ⭐ on GitHub and share feedback!
