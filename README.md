# Course Enrollment Platform

A modern, role-based e-learning platform built with Django REST Framework (Backend) and React + Vite (Frontend).

## 🚀 Architecture Overview

This project uses a decoupled architecture where a React single-page application communicates with a Django REST API. It implements a robust, highly secure authentication system using HttpOnly cookies to store JSON Web Tokens (JWT).

### Tech Stack
* **Backend:** Python, Django, Django REST Framework, SimpleJWT, PostgreSQL (or SQLite for dev).
* **Frontend:** React, Vite, React Router DOM, Axios.

---

## 🔐 Authentication Flow & Security

The platform utilizes a highly secure, silent-refresh JWT architecture to prevent XSS (Cross-Site Scripting) attacks from stealing access tokens.

### 1. Login & Token Delivery
When a user logs in via `/api/auth/login/`, the server generates two JWTs (Access and Refresh). Instead of sending these tokens in the JSON response body, the backend attaches them to the response as **HttpOnly, Secure cookies**. 
* **HttpOnly** ensures malicious JavaScript running in the browser cannot read the tokens.
* The Access token lives for 5 minutes. The Refresh token lives for 7 days.

### 2. Axios Request Interceptor (CSRF)
Since we use cookies, we are protected from XSS but vulnerable to CSRF (Cross-Site Request Forgery). To mitigate this, Django sets a `csrftoken` cookie. The React frontend reads this cookie and attaches it as the `X-CSRFToken` header on every outbound request via an Axios **Request Interceptor**.

### 3. Axios Response Interceptor (Silent Refresh)
When the 5-minute Access token expires, API requests return a `401 Unauthorized` status.
Instead of forcing the user to log in again, the React application intercepts this `401` error:
1. It pauses the failed request.
2. It makes a background request to `/api/auth/refresh/`. Because the 7-day Refresh token is also an HttpOnly cookie, the browser automatically sends it.
3. The server validates the Refresh token and issues a new HttpOnly Access token.
4. The interceptor resumes the original paused request, making the entire refresh process invisible to the user.

If the Refresh token itself is expired, the interceptor cleanly catches the failure, resets the local application state, and redirects the user to the login screen.

---

## 👥 Role-Based Access Control (RBAC)

The system revolves around three distinct user roles, enforced tightly at both the database level (Django Permissions) and the UI level (React Conditional Rendering).

### 1. Students
* **Capabilities:** Browse all courses, enrol in courses, view modules of enrolled courses, and submit work for modules.
* **Backend Enforcement:** The `CourseViewSet` requires the user role to be `student` for the `/enrol/` endpoint. `ModuleViewSet` checks if the student has an active `Enrolment` record before serving module data.

### 2. Instructors
* **Capabilities:** Create new courses, add modules to their own courses, and view submissions from students enrolled in their specific courses.
* **Backend Enforcement:** The `IsCourseOwnerOrAdmin` permission class ensures instructors can only modify courses they created (where `course.instructor == request.user`). They are blocked from viewing submissions for other instructors' courses.

### 3. Admins
* **Capabilities:** Universal access. They can view, create, and manage all courses and modules. Crucially, they can view the complete list of students enrolled in any course.
* **Backend Enforcement:** The `/enrolled_students/` endpoint explicitly requires `user.role == 'admin'`.

---

## 🔀 Project Data Flow (A User's Journey)

### Scenario: A Student Taking a Course

1. **Registration:** The user signs up via `/register`. The backend (`RegisterSerializer`) validates their name (alphabetic, min length) and password (alphanumeric, min length).
2. **Browsing:** The user lands on the `/courses` page. The React app hits `GET /api/courses/`. The Django backend queries the database, attaching an `is_enrolled` boolean to each course based on the current user's ID.
3. **Enrollment:** The student clicks "Enrol". React sends `POST /api/courses/{id}/enrol/`. Django creates an `Enrolment` database record linking the `User` and the `Course`.
4. **Learning:** The student clicks "View Course". React hits `GET /api/courses/{id}/modules/`. Django verifies the student's enrollment and returns the modules.
5. **Submission:** The student types an assignment and clicks submit. React hits `POST /api/courses/{id}/modules/{module_id}/submissions/`. Django validates the text length (>10 chars) and creates a `Submission` record.

### Scenario: An Admin Reviewing a Course

1. **Viewing:** The admin opens the course. React makes three parallel requests: `GET /modules/`, `GET /submissions/`, and importantly, `GET /enrolled_students/`.
2. **Validation:** Django verifies the user's role is exactly `admin` before returning the sensitive student list.
3. **Rendering:** The React component (`CoursePage.jsx`) waits for all promises to resolve, then renders the course modules, all submissions, and a dedicated panel listing every enrolled student with their registration timestamp.

---

## 📁 Directory Structure

```text
/
├── backend/                  # Django Application
│   ├── config/               # Core Django settings, routing, WSGI/ASGI
│   ├── users/                # Auth backend, models, CookieJWTAuthentication
│   ├── courses/              # Models, Views, Serializers for courses logic
│   └── manage.py             
│
└── frontend/                 # React SPA
    ├── src/
    │   ├── api/axios.js      # Core interceptor logic for silent JWT refresh
    │   ├── contexts/         # React Context (AuthContext) for global user state
    │   ├── pages/            # Page-level components (CoursePage, LoginPage)
    │   ├── App.jsx           # React Router setup & ProtectedRoutes
    │   └── index.css         # Styling
    └── package.json
```
