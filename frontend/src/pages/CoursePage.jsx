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

  const [submissionText, setSubmissionText] = useState({})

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


  const handleSubmitWork = async (e, courseId, moduleId) => {
    e.preventDefault()

    const content = submissionText[moduleId]
    if (!content) return
    try {
      
      const res = await api.post(`/courses/${courseId}/modules/${moduleId}/submissions/`, {
        content: content
      })
      
      setCourseSubmissions([...courseSubmissions, res.data])
      
      setSubmissionText(prev => {
        const newState = { ...prev }
        delete newState[moduleId]
        return newState
      })
      
    } catch (err) {
      setError('Failed to submit work.')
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
                  
                  {/* Student UI */}
                  {user?.role === 'student' && !course.is_enrolled && (
                    <button className="btn-primary btn-small" onClick={() => handleEnrol(course.id)}>
                      Enrol Now
                    </button>
                  )}
                  {user?.role === 'student' && course.is_enrolled && (
                    <span className="enrolled-badge">✓ Enrolled</span>
                  )}

                  {/* Instructor UI */}
                  {(user?.role === 'instructor' || user?.role === 'admin') && (
                    <button className="btn-secondary btn-small" onClick={() => toggleManageCourse(course.id)}>
                      {expandedCourseId === course.id ? 'Close' : 'Manage Course'}
                    </button>
                  )}
                </div>

                {/* EXPANDED INSTRUCTOR PANEL */}
                {expandedCourseId === course.id && (user?.role === 'instructor' || user?.role === 'admin') && (
                  <div style={{ marginTop: '1.5rem', padding: '1rem', background: '#111', borderRadius: '6px' }}>
                    
                    {/* Modules Section */}
                    <h3 style={{ marginTop: 0 }}>Modules</h3>
                    {courseModules.length === 0 ? (
                      <p style={{ color: '#888', fontSize: '0.9rem' }}>No modules yet.</p>
                    ) : (
                      <ul style={{ listStyle: 'none', padding: 0 }}>
                        {courseModules.map(mod => (
                          <li key={mod.id} style={{ padding: '0.5rem', borderBottom: '1px solid #333' }}>
                            <strong>{mod.title}</strong> - <span style={{color: '#888'}}>{mod.description}</span>
                          </li>
                        ))}
                      </ul>
                    )}

                    {/* Add Module Form */}
                    <form onSubmit={(e) => handleAddModule(e, course.id)} style={{ display: 'flex', gap: '0.5rem', marginTop: '1rem' }}>
                      <input 
                        type="text" 
                        placeholder="Module Title" 
                        required 
                        value={newModuleTitle}
                        onChange={e => setNewModuleTitle(e.target.value)}
                        style={{ flex: 1, padding: '0.4rem' }}
                      />
                      <input 
                        type="text" 
                        placeholder="Description (optional)" 
                        value={newModuleDesc}
                        onChange={e => setNewModuleDesc(e.target.value)}
                        style={{ flex: 2, padding: '0.4rem' }}
                      />
                      <button type="submit" className="btn-primary btn-small">Add Module</button>
                    </form>

                    {/* Submissions Section */}
                    <h3 style={{ marginTop: '2rem' }}>Student Submissions</h3>
                    {courseSubmissions.length === 0 ? (
                      <p style={{ color: '#888', fontSize: '0.9rem' }}>No submissions yet.</p>
                    ) : (
                      <ul style={{ listStyle: 'none', padding: 0 }}>
                        {courseSubmissions.map(sub => (
                          <li key={sub.id} style={{ padding: '0.75rem', background: '#222', marginBottom: '0.5rem', borderRadius: '4px' }}>
                            <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '0.25rem' }}>
                              <strong>{sub.student_email}</strong>
                              <span style={{color: '#888', fontSize: '0.85rem'}}>{sub.module_title}</span>
                            </div>
                            <p style={{ margin: 0, fontStyle: 'italic' }}>"{sub.content}"</p>
                          </li>
                        ))}
                      </ul>
                    )}
                  </div>

                )}
              </li>
            ))}
          </ul>
        )}
      </main>
    </div>
  )
}