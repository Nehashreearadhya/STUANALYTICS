import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { courseAPI } from '../api/endpoints'
import { useAuth } from '../context/AuthContext'
import toast from 'react-hot-toast'

export default function Courses() {
  const [courses, setCourses] = useState([])
  const [loading, setLoading] = useState(true)
  const [search, setSearch] = useState('')
  const [statusFilter, setStatusFilter] = useState('')
  const [showCreate, setShowCreate] = useState(false)
  
  // FIXED: Added default 'status' field to prevent backend schema validation failure
  const [form, setForm] = useState({ 
    code: '', 
    title: '', 
    description: '', 
    credits: 3, 
    max_students: 50,
    status: 'active' 
  })
  
  const { isTeacher, isAdmin } = useAuth()
  const navigate = useNavigate()

  useEffect(() => { 
    fetchCourses() 
  }, [search, statusFilter])

  const fetchCourses = async () => {
    setLoading(true)
    try {
      const res = await courseAPI.list({ search, status: statusFilter || undefined })
      // FIXED: Made unpacking safer to catch standard Django REST Framework arrays or paginated setups
      setCourses(res.data?.data?.results || res.data?.results || res.data?.data || res.data || [])
    } catch (err) {
      console.error('Fetch Courses Error:', err)
      toast.error('Failed to load courses')
    } finally {
      setLoading(false)
    }
  }

  const handleCreate = async (e) => {
    e.preventDefault()
    try {
      await courseAPI.create(form)
      toast.success('Course created successfully')
      setShowCreate(false)
      
      // Reset form including the status fallback
      setForm({ code: '', title: '', description: '', credits: 3, max_students: 50, status: 'active' })
      fetchCourses()
    } catch (err) {
      // FIXED: Logs the exact backend fields error payload to the browser DevTools Console (F12)
      console.error('Backend Creation Validation Failure Details:', err.response?.data)
      
      const backendMessage = err.response?.data ? JSON.stringify(err.response.data) : 'Failed to create course'
      toast.error(`Error: ${backendMessage}`)
    }
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Courses</h1>
          <p className="mt-1 text-gray-500">Browse and manage courses</p>
        </div>
        {(isTeacher || isAdmin) && (
          <button onClick={() => setShowCreate(true)} className="btn-primary">
            + New Course
          </button>
        )}
      </div>

      {/* Filters */}
      <div className="flex flex-col sm:flex-row gap-3">
        <input
          type="text"
          placeholder="Search courses..."
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          className="input-field w-full sm:w-64"
        />
        <select
          value={statusFilter}
          onChange={(e) => setStatusFilter(e.target.value)}
          className="input-field w-full sm:w-40"
        >
          <option value="">All Status</option>
          <option value="active">Active</option>
          <option value="draft">Draft</option>
          <option value="completed">Completed</option>
          <option value="archived">Archived</option>
        </select>
      </div>

      {/* Course Grid */}
      {loading ? (
        <div className="flex justify-center py-12">
          <div className="animate-spin rounded-full h-10 w-10 border-b-2 border-primary-500"></div>
        </div>
      ) : (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">
          {courses.map((course) => (
            <div
              key={course.id}
              onClick={() => navigate(`/courses/${course.id}`)}
              className="card hover:shadow-md transition-shadow cursor-pointer"
            >
              <div className="p-5">
                <div className="flex items-start justify-between mb-3">
                  <span className="text-xs font-mono text-primary-600 bg-primary-50 px-2 py-1 rounded">
                    {course.code}
                  </span>
                  <span className={`badge ${course.status === 'active' ? 'badge-success' : course.status === 'draft' ? 'badge-warning' : 'badge-info'}`}>
                    {course.status}
                  </span>
                </div>
                <h3 className="text-lg font-semibold text-gray-900 mb-2">{course.title}</h3>
                <p className="text-sm text-gray-500 line-clamp-2 mb-4">{course.description}</p>
                <div className="flex items-center justify-between text-sm text-gray-500">
                  <span>{course.credits} credits</span>
                  <span>{course.current_enrollment || 0}/{course.max_students} students</span>
                </div>
              </div>
            </div>
          ))}
          {!loading && courses.length === 0 && (
            <div className="col-span-full text-center py-12 text-gray-500">
              No courses found. Click "+ New Course" to add one.
            </div>
          )}
        </div>
      )}

      {/* Create Modal */}
      {showCreate && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-gray-900/50 p-4">
          <div className="bg-white rounded-2xl shadow-xl max-w-md w-full p-6">
            <h2 className="text-xl font-bold mb-4">Create New Course</h2>
            <form onSubmit={handleCreate} className="space-y-4">
              <div>
                <label className="label">Course Code</label>
                <input required value={form.code} onChange={(e) => setForm({ ...form, code: e.target.value })} className="input-field" placeholder="CS101" />
              </div>
              <div>
                <label className="label">Title</label>
                <input required value={form.title} onChange={(e) => setForm({ ...form, title: e.target.value })} className="input-field" placeholder="Introduction to Computer Science" />
              </div>
              <div>
                <label className="label">Description</label>
                <textarea value={form.description} onChange={(e) => setForm({ ...form, description: e.target.value })} className="input-field" rows={3} placeholder="Course outline..." />
              </div>
              
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="label">Credits</label>
                  <input type="number" value={form.credits} onChange={(e) => setForm({ ...form, credits: parseInt(e.target.value) || 0 })} className="input-field" min={1} />
                </div>
                <div>
                  <label className="label">Max Students</label>
                  <input type="number" value={form.max_students} onChange={(e) => setForm({ ...form, max_students: parseInt(e.target.value) || 0 })} className="input-field" min={1} />
                </div>
              </div>

              <div>
                <label className="label">Initial Status</label>
                <select value={form.status} onChange={(e) => setForm({ ...form, status: e.target.value })} className="input-field">
                  <option value="active">Active</option>
                  <option value="draft">Draft</option>
                </select>
              </div>

              <div className="flex gap-3 pt-2">
                <button type="submit" className="btn-primary flex-1">Create</button>
                <button type="button" onClick={() => setShowCreate(false)} className="btn-secondary flex-1">Cancel</button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  )
}