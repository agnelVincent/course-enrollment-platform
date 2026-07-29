import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { useAuth } from '../contexts/AuthContext'
import api from '../api/axios'


export default function CoursesPage() {
  const { user, logout } = useAuth()
  const navigate          = useNavigate()

  const [courses, setCourses] = useState([])
  const [loading, setLoading] = useState(true)
  const [error,   setError]   = useState(null)

  useEffect(() => {
    api.get('/courses/')
      .then((res) => setCourses(res.data))
      .catch((err) => {
        if (err.response?.status === 401) {
          navigate('/login')
        } else {
          setError('Failed to load courses. Please try again.')
        }
      })
      .finally(() => setLoading(false))
  }, [navigate])

  const handleLogout = async () => {
    await logout()
    navigate('/login')
  }

  return (
    <div className="page-container">
      <header className="page-header">
        <div>
          <h1>Courses</h1>
          <p className="user-info">
            Logged in as <strong>{user?.email}</strong>
            <span className="role-badge">{user?.role}</span>
          </p>
        </div>
        <button className="btn-secondary" onClick={handleLogout}>
          Logout
        </button>
      </header>

      <main>
        {loading && <p className="state-msg">Loading courses…</p>}

        {error && (
          <div className="error-banner" role="alert">
            {error}
          </div>
        )}

        {!loading && !error && courses.length === 0 && (
          <p className="state-msg">No courses available yet.</p>
        )}

        {!loading && !error && courses.length > 0 && (
          <ul className="course-list">
            {courses.map((course) => (
              <li key={course.id} className="course-card">
                <h2>{course.title}</h2>
                <p>{course.description || 'No description provided.'}</p>
                <span className="course-meta">
                  Instructor: {course.instructor_name}
                </span>
              </li>
            ))}
          </ul>
        )}
      </main>
    </div>
  )
}