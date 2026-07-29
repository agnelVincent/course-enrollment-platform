import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { useAuth } from '../contexts/AuthContext'
import api from '../api/axios'

export default function CoursesPage() {
  const { user, logout } = useAuth()
  const navigate = useNavigate()

  const [courses, setCourses] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  const [showCreateForm, setShowCreateForm] = useState(false)
  const [newCourse, setNewCourse] = useState({ title: '', description: '' })
  const [createLoading, setCreateLoading] = useState(false)

  const [expandedCourseId, setExpandedCourseId] = useState(null)
  const [courseModules, setCourseModules] = useState([])
  const [courseSubmissions, setCourseSubmissions] = useState([])
  const [newModuleTitle, setNewModuleTitle] = useState('')
  const [newModuleDesc, setNewModuleDesc] = useState('')

  const fetchCourses = () => {
    setLoading(true)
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
  }

  useEffect(() => {
    fetchCourses()
  }, [navigate])

  const handleLogout = async () => {
    await logout()
    navigate('/login')
  }

  const handleEnrol = async (courseId) => {
    try {
      await api.post(`/courses/${courseId}/enrol/`)
      
      setCourses(courses.map(course => 
        course.id === courseId 
          ? { ...course, is_enrolled: true } 
          : course
      ))
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to enrol in course.')
    }
  }

  const handleCreateCourse = async (e) => {
    e.preventDefault()
    setCreateLoading(true)
    setError(null)
    try {
      const res = await api.post('/courses/', newCourse)
      setCourses([res.data, ...courses])
      setNewCourse({ title: '', description: '' })
      setShowCreateForm(false)
    } catch (err) {
      setError('Failed to create course.')
    } finally {
      setCreateLoading(false)
    }
  }


    const toggleManageCourse = async (courseId) => {
    if (expandedCourseId === courseId) {
      setExpandedCourseId(null) 
      return
    }
    
    setExpandedCourseId(courseId)
    setCourseModules([])
    setCourseSubmissions([])

    try {
      const [modulesRes, submissionsRes] = await Promise.all([
        api.get(`/courses/${courseId}/modules/`),
        api.get(`/courses/${courseId}/submissions/`)
      ])
      setCourseModules(modulesRes.data)
      setCourseSubmissions(submissionsRes.data)
    } catch (err) {
      setError('Failed to load course details.')
    }
  }

  const handleAddModule = async (e, courseId) => {
    e.preventDefault()
    try {
      const res = await api.post(`/courses/${courseId}/modules/`, {
        title: newModuleTitle,
        description: newModuleDesc,
        order: courseModules.length + 1
      })
      setCourseModules([...courseModules, res.data])
      setNewModuleTitle('')
      setNewModuleDesc('')
    } catch (err) {
      setError('Failed to add module.')
    }
  }


  const canCreateCourse = user?.role === 'instructor' || user?.role === 'admin'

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
        {error && (
          <div className="error-banner" role="alert">
            {error}
          </div>
        )}

        {canCreateCourse && (
          <div className="create-section">
            {!showCreateForm ? (
              <button 
                className="btn-primary" 
                style={{ marginBottom: '2rem', width: 'auto' }}
                onClick={() => setShowCreateForm(true)}
              >
                + Create New Course
              </button>
            ) : (
              <div className="auth-card" style={{ maxWidth: '100%', marginBottom: '2rem' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                  <h2>Create a Course</h2>
                  <button className="btn-secondary btn-small" onClick={() => setShowCreateForm(false)}>Cancel</button>
                </div>
                <form onSubmit={handleCreateCourse} style={{ marginTop: '1rem' }}>
                  <div className="form-group">
                    <label>Title</label>
                    <input 
                      type="text" 
                      required 
                      value={newCourse.title}
                      onChange={e => setNewCourse({...newCourse, title: e.target.value})}
                    />
                  </div>
                  <div className="form-group">
                    <label>Description</label>
                    <input 
                      type="text" 
                      value={newCourse.description}
                      onChange={e => setNewCourse({...newCourse, description: e.target.value})}
                    />
                  </div>
                  <button type="submit" className="btn-primary" disabled={createLoading}>
                    {createLoading ? 'Creating...' : 'Save Course'}
                  </button>
                </form>
              </div>
            )}
          </div>
        )}

        {loading && <p className="state-msg">Loading courses…</p>}

        {!loading && courses.length === 0 && (
          <p className="state-msg">No courses available yet.</p>
        )}

        {!loading && courses.length > 0 && (
          <ul className="course-list">
            {courses.map((course) => (
              <li key={course.id} className="course-card">

                <h2>{course.title}</h2>
                <p>{course.description || 'No description provided.'}</p>
                <div className="course-footer">
                  <span className="course-meta">
                    Instructor: {course.instructor_name}
                  </span>
                  
                  {user?.role === 'student' && !course.is_enrolled && (
                    <button 
                      className="btn-primary btn-small"
                      onClick={() => handleEnrol(course.id)}
                    >
                      Enrol Now
                    </button>
                  )}

                  {user?.role === 'student' && course.is_enrolled && (
                    <span className="enrolled-badge">✓ Enrolled</span>
                  )}
                </div>
              </li>
            ))}
          </ul>
        )}
      </main>
    </div>
  )
}