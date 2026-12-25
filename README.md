# 📚 STUDYBUDDY - Community Discussion Platform

![Django Version](https://img.shields.io/badge/django-6.0-green)
![Python Version](https://img.shields.io/badge/python-3.12-blue)
![Docker](https://img.shields.io/badge/docker-ready-2496ED)
![CI/CD](https://img.shields.io/badge/CI%2FCD-GitHub%20Actions-2088FF)

---

## 📋 Table of Contents
- [Overview](#overview)
- [Tech Stack](#tech-stack)
- [Key Features](#key-features)
- [Database Architecture](#database-architecture)
- [Project Structure](#project-structure)
- [Application Flow](#application-flow)
- [URL Routes](#url-routes)
- [Screenshots](#screenshots)
- [Configuration](#configuration)
- [Development Concepts Demonstrated](#development-concepts-demonstrated)

---

## Overview

**STUDYBUDDY** is a community-driven discussion platform built with Django, where users can create and join topic-based discussion rooms. The platform facilitates knowledge sharing and collaboration by enabling users to:

- Create discussion rooms on various topics
- Join existing rooms and participate in conversations
- Send and manage messages within rooms
- Create and customize user profiles
- Browse topics and recent activities
- Track room participants

**Live URL**: [https://spsroyal.me/projects/studybuddy/](https://spsroyal.me/projects/studybuddy/)

This application demonstrates core Django concepts including custom authentication, database relationships, CRUD operations, form validation, clear error handling, automated testing, REST API development, and Dockerized EC2 deployment with GitHub Actions CI/CD.

---

## 🛠️ Tech Stack

### Backend Framework
```
┌─────────────────────────────────────┐
│         Django 6.0                  │
│  Python Web Framework               │
└─────────────────────────────────────┘
```

### Core Technologies

| Category | Technology | Version | Purpose |
|----------|-----------|---------|---------|
| **Framework** | Django | 6.0 | Main web framework |
| **API** | Django REST Framework | 3.16.1 | RESTful API development |
| **Database** | SQLite | Built-in | Local DB & persisted Docker volume in production |
| **Server** | Gunicorn | 23.0.0 | Production WSGI HTTP server |
| **Reverse Proxy** | Nginx + Certbot | - | Subpath routing (`/projects/studybuddy/`), static/media serving & HTTPS |
| **Containerization** | Docker & Compose | - | Reproducible production runtime |
| **CI/CD** | GitHub Actions | - | Automated checks, tests & EC2 deployment |
| **Image Processing** | Pillow | 12.0.0 | Avatar image handling |
| **CORS** | django-cors-headers | 4.9.0 | Cross-Origin Resource Sharing |

### Additional Dependencies
- **asgiref** (3.11.0) - ASGI specification implementation
- **requests** (2.32.5) - HTTP library
- **sqlparse** (0.5.4) - SQL parsing utility
- **tzdata** (2025.2) - Time zone database

---

## Key Features

### 1. User Authentication System
- **Custom User Registration**: Users can sign up with their email and create a unique username
- **Email-based Login**: Case-insensitive login using email and password
- **Logout Functionality**
- **Password & Form Validation**: Clear inline field errors and dismissible flash messages

### 2. Room Management
- **Create Rooms**: Authenticated users can create discussion rooms with existing or new topics
- **Update Rooms**: Room hosts can edit room details
- **Delete Rooms**: Room hosts can delete their rooms
- **Join Rooms**: Users automatically become participants when messaging
- **Room Filtering**: Search rooms by topic, name, or description

### 3. Messaging System
- Message posting in rooms (authenticated users only; empty messages rejected)
- Message deletion by message owner (UI and backend permissions aligned)
- Message display with timestamps
- Recent activity tracking

### 4. User Profiles
- Custom user profiles with local avatar upload support
- Bio and personal information
- User activity history
- Profile update functionality (visible only to the profile owner)

### 5. Topic Browsing
- View all topics
- Filter rooms by topic
- Topic-based search functionality

### 6. Recent Activity Feed
- Global activity stream ordered by latest updates
- Topic/room/message-filtered activities
- User-specific activity tracking

### 7. REST API
- Available routes discovery endpoint
- Room listing endpoint
- Individual room details endpoint (returns JSON `404` when not found)

### 8. Error Handling & Testing
- Custom `403`, `404`, and `500` error pages matching the app theme
- Styled, dismissible flash messages and inline form errors
- Automated test suite covering auth, validation, permissions, templates, `/health/`, and API endpoints

---

## Database Architecture

### Entity Relationship Diagram

```mermaid
erDiagram
    User ||--o{ Room : "hosts"
    User ||--o{ Message : "writes"
    User }o--o{ Room : "participates"
    Topic ||--o{ Room : "categorizes"
    Room ||--o{ Message : "contains"

    User {
        int id PK
        string username
        string name
        string email UK
        string password
        text bio
        image avatar
        datetime date_joined
    }

    Topic {
        int id PK
        string name
    }

    Room {
        int id PK
        int host_id FK
        int topic_id FK
        string name
        text description
        datetime updated
        datetime created
    }

    Message {
        int id PK
        int user_id FK
        int room_id FK
        text body
        datetime updated
        datetime created
    }
```

---

## Project Structure

```
STUDYBUDDY/
│
├── 📁 .github/workflows/           # GitHub Actions CI/CD
│   ├── ci.yml                     # Checks, migration check & tests
│   └── deploy-ec2.yml             # Automated SSH deploy to EC2
│
├── 📁 studybuddy/                  # Main project directory
│   ├── __init__.py
│   ├── settings.py                # Env-driven local & prod settings
│   ├── urls.py                    # Main URL configuration
│   ├── asgi.py                    # ASGI configuration
│   └── wsgi.py                    # WSGI configuration
│
├── 📁 base/                        # Main application
│   ├── 📁 api/                     # REST API implementation
│   │   ├── __init__.py
│   │   ├── serializers.py         # API serializers
│   │   ├── views.py               # API views
│   │   └── urls.py                # API URL routing
│   │
│   ├── 📁 migrations/              # Database migrations
│   │   ├── __init__.py
│   │   └── 0001_initial.py        # Initial migration
│   │
│   ├── 📁 templates/base/          # HTML templates
│   │   ├── home.html              # Main landing page
│   │   ├── login_register.html    # Authentication page
│   │   ├── room.html              # Room detail page
│   │   ├── room_form.html         # Room creation/editing form
│   │   ├── profile.html           # User profile page
│   │   ├── update-user.html       # Profile update form
│   │   ├── delete.html            # Deletion confirmation
│   │   ├── topics.html            # Topics listing page
│   │   ├── activity.html          # Activity feed page
│   │   ├── feed_component.html    # Feed component
│   │   ├── topics_component.html  # Topics sidebar component
│   │   └── activity_component.html # Activity component
│   │
│   ├── __init__.py
│   ├── models.py                  # Database models
│   ├── views.py                   # View functions
│   ├── urls.py                    # App URL routing
│   ├── forms.py                   # Form classes
│   ├── admin.py                   # Admin configuration
│   ├── apps.py                    # App configuration
│   └── tests.py                   # Automated test suite
│
├── 📁 templates/                   # Global templates
│   ├── main.html                  # Base template
│   ├── navbar.html                # Navigation bar
│   ├── 403.html                   # Access denied error page
│   ├── 404.html                   # Not found error page
│   └── 500.html                   # Server error page
│
├── 📁 static/                      # Static & default media assets
│   ├── 📁 images/                  # Image assets & default avatar
│   │   ├── logo.svg
│   │   ├── avatar.svg
│   │   ├── favicon.ico
│   │   └── 📁 icons/              # UI icons
│   ├── 📁 styles/                  # CSS files
│   │   ├── style.css              # Main stylesheet
│   │   └── main.css
│   └── 📁 js/                      # JavaScript files
│       └── script.js              # Main script
│
├── 📁 deploy/                      # Deployment configuration & docs
│   ├── entrypoint.sh              # Container startup (collectstatic, migrate)
│   ├── EC2_DEPLOY_GUIDE.md        # Step-by-step AWS EC2 deployment guide
│   └── 📁 nginx/
│       └── portfolio-and-studybuddy.conf # Nginx subpath reverse-proxy config
│
├── manage.py                       # Django management script
├── requirements.txt                # Local & CI Python dependencies
├── requirements-prod.txt           # Production dependencies (includes Gunicorn)
├── Dockerfile                      # Production container image
├── docker-compose.yml              # Docker service & persistent volumes
├── .dockerignore                   # Docker build exclusions
└── .env.prod.example               # Production environment template
```

---

## Application Flow

### 1. User Authentication Flow

```mermaid
flowchart TD
    A[User visits site] --> B{Authenticated?}
    B -->|No| C[Show Login/Register Page]
    B -->|Yes| D[Redirect to Home]
    C --> E{User Action}
    E -->|Login| F[Enter email & password]
    E -->|Register| G[Fill registration form]
    F --> H{Valid credentials?}
    H -->|Yes| I[Create session]
    H -->|No| J[Show error message]
    G --> K{Form valid?}
    K -->|Yes| L[Create user account]
    K -->|No| M[Show validation errors]
    L --> I
    I --> D
    J --> C
    M --> C
```

### 2. Room Creation and Discussion Flow

```mermaid
flowchart TD
    A[Authenticated User] --> B[Click Create Room]
    B --> C[Fill Room Form]
    C --> D{Select/Create Topic}
    D -->|Existing| E[Choose from dropdown]
    D -->|New| F[Enter new topic name]
    E --> G[Enter room name & description]
    F --> G
    G --> H[Submit form]
    H --> I[Room created]
    I --> J[Redirect to room]

    K[User browses rooms] --> L{Search/Filter?}
    L -->|Yes| M[Apply filters]
    L -->|No| N[View all rooms]
    M --> O[Filtered room list]
    N --> O
    O --> P[Click room]
    P --> Q[View room details]
    Q --> R[See messages & participants]
    R --> S{Post message?}
    S -->|Yes| T[Type message]
    T --> U[Submit]
    U --> V[Message saved]
    V --> W[Added to participants]
    W --> X[Page refreshes]
    S -->|No| Y[Continue browsing]
```

### 3. Message Management Flow

```mermaid
flowchart TD
    A[User in Room] --> B[View messages]
    B --> C{User's own message?}
    C -->|Yes| D[Delete option visible]
    C -->|No| E[No delete option]
    D --> F{Click delete?}
    F -->|Yes| G[Show confirmation page]
    F -->|No| H[Continue viewing]
    G --> I{Confirm deletion?}
    I -->|Yes| J[Message deleted]
    I -->|No| K[Return to room]
    J --> K
```

### 4. Profile Management Flow

```mermaid
flowchart TD
    A[Authenticated User] --> B[Click profile]
    B --> C[View profile page]
    C --> D[Display user info]
    D --> E[Show user's rooms]
    D --> F[Show user's activities]
    C --> G{Update profile?}
    G -->|Yes| H[Click edit]
    G -->|No| I[Continue browsing]
    H --> J[Profile update form]
    J --> K[Edit fields]
    K --> L{Upload avatar?}
    L -->|Yes| M[Select image file]
    L -->|No| N[Skip avatar]
    M --> O[Submit form]
    N --> O
    O --> P[Profile updated]
    P --> Q[Redirect to profile]
```

### 5. Room Update/Delete Flow

```mermaid
flowchart TD
    A[User views room] --> B{Is room host?}
    B -->|No| C[View only mode]
    B -->|Yes| D[Edit/Delete options visible]
    D --> E{User action}
    E -->|Edit| F[Show room form with data]
    E -->|Delete| G[Show confirmation page]
    F --> H[Modify fields]
    H --> I[Submit changes]
    I --> J[Room updated]
    J --> K[Redirect to room]
    G --> L{Confirm deletion?}
    L -->|Yes| M[Room deleted]
    L -->|No| N[Return to room]
    M --> O[Redirect to home]
```

---

## URL Routes

### URL Structure
```
Local:      http://127.0.0.1:8000/
Production: https://spsroyal.me/projects/studybuddy/
API:        base-url/api/
Admin:      base-url/admin/
Health:     base-url/health/
```

### Web Application Routes

| Method | Endpoint | View Function | Purpose | Auth Required |
|--------|----------|--------------|---------|---------------|
| GET | `/health/` | `health` | Service health check (`ok`) | No |
| GET/POST | `/login/` | `loginPage` | User login | No |
| GET | `/logout/` | `logoutUser` | User logout | No |
| GET/POST | `/register/` | `registerUser` | User registration | No |
| GET | `/` | `home` | Home page with rooms | No |
| GET/POST | `/room/<int:pk>/` | `room` | Room detail & messaging | GET: No, POST: Yes |
| GET | `/profile/<int:pk>/` | `userProfile` | User profile | No |
| GET/POST | `/create-room/` | `createRoom` | Create new room | Yes |
| GET/POST | `/update-room/<int:pk>/` | `updateRoom` | Update room | Yes (Host only) |
| GET/POST | `/delete-room/<int:pk>/` | `deleteRoom` | Delete room | Yes (Host only) |
| GET/POST | `/delete-message/<int:pk>/` | `deleteMessage` | Delete message | Yes (Owner only) |
| GET/POST | `/update-user/` | `updateUser` | Update user profile | Yes |
| GET | `/topics/` | `topicsPage` | Topics listing | No |
| GET | `/activities/` | `activitiesPage` | Activities feed | No |

### REST API Routes

| Method | Endpoint | View Function | Response | Auth Required |
|--------|----------|--------------|----------|---------------|
| GET | `/api/` | `getRoutes` | List of available API routes | No |
| GET | `/api/rooms/` | `getRooms` | List of all rooms (JSON) | No |
| GET | `/api/rooms/<int:pk>/` | `getRoom` | Single room details (JSON) | No |

### API Response Examples

#### GET /api/rooms/
```json
[
    {
        "id": 1,
        "host": 2,
        "topic": 3,
        "name": "Django Best Practices",
        "description": "Discuss Django development patterns",
        "participants": [2, 5, 8],
        "updated": "2025-02-13T10:30:00Z",
        "created": "2025-02-10T14:20:00Z"
    }
]
```

#### GET /api/rooms/1/
```json
{
    "id": 1,
    "host": 2,
    "topic": 3,
    "name": "Django Best Practices",
    "description": "Discuss Django development patterns",
    "participants": [2, 5, 8],
    "updated": "2025-02-13T10:30:00Z",
    "created": "2025-02-10T14:20:00Z"
}
```

---

## Screenshots

### Home Page
![Home Page](placeholder-images/home-page.png)
*Main landing page showing available rooms, topics, and recent activities*

### Room Detail
![Room Detail](placeholder-images/room-detail.png)
*Discussion room showing messages and participants*

### Login/Register
![Authentication](placeholder-images/login-register.png)
*User authentication interface*

### Create Room
![Create Room](placeholder-images/create-room.png)
*Room creation form with topic selection*

### User Profile
![User Profile](placeholder-images/user-profile.png)
*User profile showing rooms and activities*

### Topics Page
![Topics](placeholder-images/topics-page.png)
*Browse all discussion topics*

---

## Configuration

### Run Locally

```bash
# Install dependencies
pip install -r requirements.txt

# Apply migrations
python manage.py migrate

# Start the development server
python manage.py runserver
```

The app runs locally with SQLite (`db.sqlite3`) and no external cloud services required.

### Run Checks & Tests

```bash
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py test base
```

### Environment Variables (Production)

See [`.env.prod.example`](.env.prod.example) for all production options:

| Variable | Purpose |
|----------|---------|
| `DJANGO_DEBUG` | Set to `False` in production (`True` locally) |
| `SECRET_KEY` | Secret key for signing sessions & CSRF tokens |
| `ALLOWED_HOSTS` | Comma-separated allowed hostnames |
| `CSRF_TRUSTED_ORIGINS` | Comma-separated trusted HTTPS origins |
| `FORCE_SCRIPT_NAME` | Optional subpath prefix (e.g. `/projects/studybuddy`) |
| `SQLITE_PATH` | Path to persisted SQLite database inside Docker volume |
| `MEDIA_ROOT` | Path to persisted user-uploaded media directory |
| `CORS_ALLOWED_ORIGINS` | Comma-separated origins allowed for `/api/` in production |

For step-by-step free-tier AWS EC2, Docker, Nginx, Certbot, and GitHub Actions CI/CD instructions, see [`deploy/EC2_DEPLOY_GUIDE.md`](deploy/EC2_DEPLOY_GUIDE.md).

---

## Development Concepts Demonstrated

### Django & DevOps Concepts Applied

1. **MVT Architecture**
   - Models: Database schema definition
   - Views: Business logic, permissions & request handling
   - Templates: HTML rendering with Django template language

2. **ORM (Object-Relational Mapping)**
   - Model relationships (`ForeignKey`, `ManyToManyField`)
   - QuerySet API usage
   - Filtered search queries with `Q` objects

3. **Authentication & Authorization**
   - Custom user model extending `AbstractUser`
   - Case-insensitive email login & logout
   - `login_required` decorators and explicit HTTP `403` / `404` checks

4. **Forms & Error Handling**
   - `ModelForm` validation with inline field errors
   - Dismissible flash messages via Django messages framework
   - Custom `403`, `404`, and `500` error pages
   - Avatar file upload handling

5. **URL Routing & Subpath Hosting**
   - Typed URL parameters (`<int:pk>`) and named URLs
   - Environment-driven `FORCE_SCRIPT_NAME` support for Nginx subpath proxying

6. **Template Inheritance & Static/Media Assets**
   - Base templates, blocks, reusable includes, and empty states
   - Local static/media serving in dev and Nginx volume serving in production

7. **Admin Interface**
   - Model registration for managing users, topics, rooms, and messages

8. **REST API Development**
   - Django REST Framework serializers and `@api_view` endpoints
   - Clean `404` handling with `get_object_or_404`

9. **Automated Testing**
   - Django `TestCase` suite covering auth, validation, permissions, templates, health checks, and API routes

10. **Containerization, Deployment & CI/CD**
    - Docker & Docker Compose with persistent volumes for DB, static, and media files
    - Gunicorn behind Nginx with Certbot HTTPS on AWS EC2 Free Tier
    - GitHub Actions CI/CD pipelines for checks, testing, and automated deployment

---

<!-- 
## Future Development

*This section will be updated as new features are added*

Potential features under consideration:
- Real-time messaging with WebSockets
- Direct messaging between users
- Room categories and tagging
- Search functionality enhancements
- User notifications system
- File sharing in rooms
- Room moderation features
- User following system
- Mobile responsive improvements
-->

## License

This is an educational project developed for learning purposes.

---

## Contributing

As this is a personal learning project, it is not currently open for contributions. However, feedback and suggestions are welcome!

> **Note:** This project is developed as a learning initiative to enhance my skills in Django web development.

---

![Version](https://img.shields.io/badge/Version-1.0.0-blue)
![Project Status](https://img.shields.io/badge/status-Active-brightgreen)
