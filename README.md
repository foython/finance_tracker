# Finance Tracker Backend API

A robust Django REST API for personal finance management, featuring secure authentication, role-based access control, comprehensive transaction and category management, and insightful financial analytics.

## Table of Contents

- [Features](#features)
- [User Authorization & Roles](#user-authorization--roles)
- [Tech Stack](#tech-stack)
- [Installation](#installation)
- [Usage](#usage)
  - [Authentication](#authentication)
  - [API Endpoints](#api-endpoints)
  - [Permissions Summary](#permissions-summary)
- [API Documentation](#api-documentation)
- [Development](#development)
- [License](#license)

## Features

-   **User Authentication**: Secure JWT-based authentication with token refresh.
-   **Role-Based Access Control**: Granular permissions for `viewer`, `analyst`, and `admin` roles.
-   **Transaction Management**: Create, read, update, and delete financial transactions with filtering capabilities (by type, category, date range).
-   **Category Management**: Define and manage income/expense categories (both global default and user-specific custom categories).
-   **Financial Analytics**: Endpoints for generating useful financial summaries, category breakdowns, monthly totals, and recent activity.
-   **Admin Analytics**: Dedicated endpoint for administrators to view analytics data for specific users.
-   **API Documentation**: Interactive Swagger/OpenAPI documentation automatically generated using `drf-spectacular`.
-   **Pagination**: Paginated responses for transaction listings.

## User Authorization & Roles

This system implements a custom user model with role-based access to ensure secure and differentiated access to financial data.

### Custom User Model
-   Uses a custom `CustomUser` model extending Django's `AbstractUser`.
-   **Email-Based Authentication**: Users log in using their email address, which is set as the `USERNAME_FIELD`.
-   Includes an additional `role` field with choices: `viewer`, `analyst`, `admin`.

### User Roles and Permissions

-   **Viewer**:
    *   Can **view** their own transactions and categories (including default categories).
    *   Cannot view other users' data.
    *   Cannot create, update, or delete any data.
    *   Cannot access admin-specific analytics.
-   **Analyst**:
    *   Can **view** their own transactions and categories (including default categories).
    *   Can **create, update, and delete** their own transactions and non-default categories.
    *   Cannot view or modify other users' data.
    *   Cannot modify default categories.
    *   Cannot access admin-specific analytics.
-   **Admin**:
    *   Has **full access** to all features.
    *   Can **view, create, update, and delete** any transaction or category across all users.
    *   Can modify default categories and set categories as default.
    *   Can access admin-specific analytics endpoints to view data for any user.

## Tech Stack

-   **Backend**: Django 6.0.3, Django REST Framework
-   **Authentication**: JWT (djangorestframework-simplejwt)
-   **Database**: SQLite (default for simplicity)
-   **Filtering**: `django-filter`
-   **API Documentation**: `drf-spectacular`
-   **Python**: 3.8+

## Installation

1.  **Clone the repository**:
    ```bash
    git clone <repository-url>
    cd finance_tracker
    ```

2.  **Create a virtual environment**:
    ```bash
    python -m venv .venv
    source .venv/bin/activate  # On Windows: .venv\Scripts\activate
    ```

3.  **Install dependencies**:
    ```bash
    pip install django djangorestframework djangorestframework-simplejwt django-filter drf-spectacular
    ```

4.  **Apply migrations**:
    ```bash
    python manage.py migrate
    ```

5.  **Create a superuser** (optional, for admin access):
    ```bash
    python manage.py createsuperuser
    ```

6.  **Run the development server**:
    ```bash
    python manage.py runserver
    ```

    The API will be available at `http://127.0.0.1:8000/`

## Usage

### Authentication

1.  **Register a new user** (POST `/api/accounts/register/`):
    ```json
    {     
      "email": "your_email@example.com",
      "password": "your_password",
      "role": "viewer"  // or "analyst" or "admin"
    }
    ```

2.  **Login** (POST `/api/accounts/login/`):
    ```json
    {
      "email": "your_email@example.com",
      "password": "your_password"
    }
    ```
    Returns `access` and `refresh` tokens.

3.  **Refresh token** (POST `/api/accounts/token/refresh/`):
    ```json
    {
      "refresh": "your_refresh_token"
    }
    ```

### API Endpoints

All endpoints require authentication (JWT Access Token in `Authorization: Bearer <token>` header).

#### Categories (`/api/transactions/categories/`)
-   `GET /api/transactions/categories/` - List categories (user's own and default). Optional filters: `?type=income` or `?type=expense`.
-   `POST /api/transactions/categories/` - Create a new category (Analyst/Admin only).
-   `GET /api/transactions/categories/{id}/` - Retrieve a specific category (owner, admin, or default).
-   `PUT/PATCH /api/transactions/categories/{id}/` - Update a category (owner, admin). Admins can modify default categories.
-   `DELETE /api/transactions/categories/{id}/` - Delete a category (owner, admin). Admins can delete default categories.

#### Transactions (`/api/transactions/transactions/`)
-   `GET /api/transactions/transactions/` - List transactions (user's own, admin sees all). Paginated. Optional filters: `?type=income/expense`, `?category_id=ID`, `?date_from=YYYY-MM-DD`, `?date_to=YYYY-MM-DD`.
-   `POST /api/transactions/transactions/` - Create a new transaction (Analyst/Admin only).
-   `GET /api/transactions/transactions/{id}/` - Retrieve a specific transaction (owner, admin).
-   `PUT/PATCH /api/transactions/transactions/{id}/` - Update a transaction (owner, admin).
-   `DELETE /api/transactions/transactions/{id}/` - Delete a transaction (owner, admin).

#### Analytics (`/api/analytics/`)
-   `GET /api/analytics/summary/` - Financial summary for the authenticated user.
-   `GET /api/analytics/category-breakdown/` - Category-wise breakdown for the authenticated user.
-   `GET /api/analytics/monthly-totals/` - Monthly income/expense totals for the authenticated user.
-   `GET /api/analytics/recent-activity/` - Recent transactions for the authenticated user.
-   `GET /api/analytics/category-total/` - Total amount for a specific category for the authenticated user. Requires `?category_id=ID`.
-   `GET /api/analytics/admin/summary-for-user/` - **Admin Only**: Financial summary for a specific user. Requires `?user_id=ID`.

### Permissions Summary

| Action / Resource | Viewer | Analyst | Admin |
| :---------------- | :----- | :------ | :---- |
| **Categories**    |        |         |       |
| List Own/Default  | ✅     | ✅      | ✅    |
| List All          | ❌     | ❌      | ✅    |
| Retrieve Own/Default | ✅     | ✅      | ✅    |
| Retrieve Other    | ❌     | ❌      | ✅    |
| Create            | ❌     | ✅      | ✅    |
| Update Own        | ❌     | ✅      | ✅    |
| Update Other      | ❌     | ❌      | ✅    |
| Update Default    | ❌     | ❌      | ✅    |
| Delete Own        | ❌     | ✅      | ✅    |
| Delete Other      | ❌     | ❌      | ✅    |
| Delete Default    | ❌     | ❌      | ✅    |
| **Transactions**  |        |         |       |
| List Own          | ✅     | ✅      | ✅    |
| List All          | ❌     | ❌      | ✅    |
| Retrieve Own      | ✅     | ✅      | ✅    |
| Retrieve Other    | ❌     | ❌      | ✅    |
| Create            | ❌     | ✅      | ✅    |
| Update Own        | ❌     | ✅      | ✅    |
| Update Other      | ❌     | ❌      | ✅    |
| Delete Own        | ❌     | ✅      | ✅    |
| Delete Other      | ❌     | ❌      | ✅    |
| **Analytics**     |        |         |       |
| Own Data          | ✅     | ✅      | ✅    |
| Other Users' Data | ❌     | ❌      | ✅    |

## API Documentation

Visit `http://127.0.0.1:8000/api/schema/swagger-ui/` for interactive Swagger UI documentation, which provides a user-friendly interface to explore and test all API endpoints.

## Development

### Running Tests
```bash
python manage.py test
```

### Code Formatting
Use Black or your preferred formatter for Python code.

## License

This project is licensed under the MIT License.
