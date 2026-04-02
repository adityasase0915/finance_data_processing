# Finance Data Processing and Access Control Backend

A robust Django REST Framework backend for managing financial records with role-based access control (RBAC). This system allows users to manage financial transactions, generate dashboard summaries, and control access based on user roles.

## 🚀 Features

- ✅ **User & Role Management** - Create users and assign roles (Viewer, Analyst, Admin)
- ✅ **Financial Records CRUD** - Complete Create, Read, Update, Delete operations
- ✅ **Record Filtering** - Filter by date range, category, and transaction type
- ✅ **Dashboard Analytics** - Real-time totals, trends, and category-wise summaries
- ✅ **Role-Based Access Control** - Granular permissions based on user roles
- ✅ **Input Validation** - Comprehensive validation with meaningful error messages
- ✅ **Data Persistence** - SQLite database (easily switchable to PostgreSQL/MySQL)
- ✅ **JWT Authentication** - Secure token-based authentication

## 🛠️ Technology Stack

- **Backend Framework**: Django 4.2.7
- **API Framework**: Django REST Framework 3.14.0
- **Authentication**: JWT (djangorestframework-simplejwt)
- **Database**: SQLite (development) / PostgreSQL (production ready)
- **Language**: Python 3.8+

## 📋 Prerequisites

- Python 3.8 or higher
- pip (Python package manager)
- Virtual environment (recommended)
- Git

## 🔧 Installation & Setup

### 1. Clone the Repository

```bash
git clone https://github.com/yourusername/finance-backend.git
cd finance-backend
2. Create Virtual Environment
bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
3. Install Dependencies
bash
pip install -r requirements.txt
4. Configure Database
bash
# Run migrations
python manage.py makemigrations api
python manage.py migrate
5. Create Superuser (Admin)
bash
python manage.py createsuperuser
6. Create Default Groups
bash
python manage.py shell
python
from django.contrib.auth.models import Group
Group.objects.get_or_create(name='Viewer')
Group.objects.get_or_create(name='Analyst')
exit()
7. Run Development Server
bash
python manage.py runserver
Server will start at http://localhost:8000

📚 API Documentation
Base URL
text
http://localhost:8000/api/
Authentication Endpoints
Method	Endpoint	Description	Auth Required
POST	/auth/register/	Register new user	No
POST	/auth/login/	Login and get JWT tokens	No
POST	/auth/refresh/	Refresh access token	Yes
User Management (Admin Only)
Method	Endpoint	Description
GET	/users/	List all users
POST	/users/assign-role/	Assign role to user
PUT	/users/{id}/status/	Activate/deactivate user
Financial Records
Method	Endpoint	Description	Auth Required
GET	/records/	Get all records (with filters)	Yes
POST	/records/	Create new record	Yes
GET	/records/{id}/	Get single record	Yes
PUT	/records/{id}/	Update record	Yes
DELETE	/records/{id}/	Delete record	Yes
Dashboard & Analytics
Method	Endpoint	Description
GET	/dashboard/	Get dashboard summary
GET	/categories/	Get all categories
Filter Parameters for /records/

📮 API Testing Examples
1. Register User
bash
curl -X POST http://localhost:8000/api/auth/register/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "john_doe",
    "email": "john@example.com",
    "password": "Test@123",
    "first_name": "John",
    "last_name": "Doe"
  }'
2. Login
bash
curl -X POST http://localhost:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "john_doe",
    "password": "Test@123"
  }'
3. Create Financial Record
bash
curl -X POST http://localhost:8000/api/records/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "amount": 5000.00,
    "type": "income",
    "category": "Salary",
    "date": "2024-03-15",
    "description": "Monthly salary"
  }'
4. Get Records with Filters
bash
curl -X GET "http://localhost:8000/api/records/?type=expense&category=Food&date_from=2024-03-01" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
5. Get Dashboard Summary
bash
curl -X GET http://localhost:8000/api/dashboard/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
6. Assign Role (Admin Only)
bash
curl -X POST http://localhost:8000/api/users/assign-role/ \
  -H "Authorization: Bearer ADMIN_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": 2,
    "role": "Analyst"
  }'
📊 Sample Request/Response
Register Response (201 Created)
json
{
  "user": {
    "id": 2,
    "username": "john_doe",
    "email": "john@example.com",
    "first_name": "John",
    "last_name": "Doe",
    "is_active": true
  },
  "message": "User created successfully"
}
Login Response (200 OK)
json
{
  "refresh": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "access": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
}
Dashboard Response (200 OK)
json
{
  "summary": {
    "total_income": 15000.00,
    "total_expense": 5000.00,
    "net_balance": 10000.00,
    "total_records": 25
  },
  "category_totals": {
    "Salary": {
      "income": 10000.00,
      "expense": 0,
      "net": 10000.00
    },
    "Food": {
      "income": 0,
      "expense": 500.00,
      "net": -500.00
    }
  },
  "recent_activity": [],
  "monthly_trends": []
}
🗂️ Project Structure
text
finance_backend/
├── manage.py
├── requirements.txt
├── finance_backend/
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
└── api/
    ├── __init__.py
    ├── admin.py
    ├── apps.py
    ├── models.py
    ├── serializers.py
    ├── views.py
    ├── urls.py
    ├── permissions.py
    └── utils.py
🧪 Testing with Postman
Import the collection from postman_collection.json (if available)

Set environment variables:

base_url: http://localhost:8000/api

access_token: (auto-set after login)

Test endpoints in order:

Register → Login → Create Record → Get Dashboard

🔄 Common HTTP Status Codes
Status Code	Description
200	Success (GET, PUT)
201	Created (POST)
204	No Content (DELETE)
400	Bad Request (Validation error)
401	Unauthorized (Authentication required)
403	Forbidden (Permission denied)
404	Not Found
🚧 Error Handling Examples
json
// Validation Error (400)
{
  "amount": ["A valid number is required."],
  "type": ["\"income\" or \"expense\" is required."]
}

// Permission Denied (403)
{
  "error": "Permission denied"
}

// Not Found (404)
{
  "error": "Record not found"
}
🗄️ Database Schema
User Model (Django built-in)
username, email, password, first_name, last_name

is_active, is_staff, groups

FinancialRecord Model
amount (Decimal)

type (income/expense)

category (CharField)

date (DateField)

description (TextField)

created_by (ForeignKey to User)

created_at, updated_at (DateTimeField)

🔒 Security Features
JWT token-based authentication

Role-based access control (RBAC)

Input validation and sanitization

SQL injection protection (Django ORM)

CSRF protection

Secure password hashing

📈 Future Enhancements
Add pagination for records listing

Implement search functionality

Add soft delete for records

Export reports to PDF/Excel

Add email notifications

Implement rate limiting

Add API documentation with Swagger/DRF-YASG

Write unit tests

Add Docker support

Implement Redis caching for dashboard

🤝 Contributing
Fork the repository

Create your feature branch (git checkout -b feature/AmazingFeature)

Commit your changes (git commit -m 'Add some AmazingFeature')

Push to the branch (git push origin feature/AmazingFeature)

Open a Pull Request

📝 License
This project is licensed under the MIT License - see the LICENSE file for details.

👨‍💻 Author
Your Name

GitHub: @yourusername

Email: your.email@example.com

🙏 Acknowledgments
Django REST Framework documentation

Simple JWT documentation

Django community

📧 Support
For support, email your.email@example.com or create an issue in the GitHub repository.

⚡ Quick Start Commands
bash
# Clone and setup
git clone https://github.com/yourusername/finance-backend.git
cd finance-backend
python -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows
pip install -r requirements.txt

# Database setup
python manage.py makemigrations api
python manage.py migrate
python manage.py createsuperuser

# Create groups
python manage.py shell -c "from django.contrib.auth.models import Group; Group.objects.get_or_create(name='Viewer'); Group.objects.get_or_create(name='Analyst')"

# Run server
python manage.py runserver
API Base URL: http://localhost:8000/api/
Admin Panel: http://localhost:8000/admin/
uname : finance
password: 12345
