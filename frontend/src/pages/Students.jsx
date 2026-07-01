import { useState, useEffect } from 'react'
import { courseAPI, profileAPI } from '../api/endpoints'
import { useAuth } from '../context/AuthContext'
import toast from 'react-hot-toast'

export default function Students() {
  const { isTeacher, isAdmin } = useAuth()
  const [students, setStudents] = useState([])
  const [loading, setLoading] = useState(true)
  const [search, setSearch] = useState('')
  const [showModal, setShowModal] = useState(false)
  const [isEditing, setIsEditing] = useState(false)
  const [selectedProfileId, setSelectedProfileId] = useState(null)
  // Enroll modal state
  const [showEnrollModal, setShowEnrollModal] = useState(false)
  const [enrollStudentId, setEnrollStudentId] = useState(null)
  const [enrollStudentName, setEnrollStudentName] = useState('')
  const [enrollCourseId, setEnrollCourseId] = useState('')
  const [courses, setCourses] = useState([])
  const [enrolling, setEnrolling] = useState(false)

  // Combined Form State for both User Account and Student Analytics Profiles
  const [form, setForm] = useState({
    username: '',
    first_name: '',
    last_name: '',
    email: '',
    student_id: '',
    department: '',
    academic_year: '3rd Year',
    gpa: '',
    attendance_rate: '',
    learning_preference: 'visual'
  })

  useEffect(() => {
    fetchStudents()
  }, [search])

  useEffect(() => {
    // Load courses for enrollment dropdown
    if (isTeacher || isAdmin) {
      courseAPI.list().then((res) => {
        const courseData = res.data?.data?.results || res.data?.data || res.data || []
        setCourses(courseData)
      }).catch(() => {})
    }
  }, [])

  const handleOpenEnroll = (student) => {
    setEnrollStudentId(student.id || student.user?.id)
    setEnrollStudentName(`${student.first_name} ${student.last_name}`)
    setEnrollCourseId('')
    setShowEnrollModal(true)
  }

  const handleEnrollSubmit = async (e) => {
    e.preventDefault()
    if (!enrollCourseId || !enrollStudentId) return toast.error('Please select a course')
    setEnrolling(true)
    try {
      await courseAPI.createEnrollment({ student: enrollStudentId, course: parseInt(enrollCourseId) })
      toast.success(`${enrollStudentName} enrolled successfully!`)
      setShowEnrollModal(false)
    } catch (err) {
      toast.error(err.response?.data?.student?.[0] || err.response?.data?.course?.[0] || 'Failed to enroll student')
    } finally {
      setEnrolling(false)
    }
  }

  const fetchStudents = async () => {
    setLoading(true)
    try {
      // Fetching all student records from the backend
      const res = await courseAPI.listStudents({ search: search || undefined })
      setStudents(res.data?.data?.results || res.data?.results || res.data?.data || res.data || [])
    } catch (err) {
      console.error('Failed to load students:', err)
      toast.error('Failed to load student profiles')
    } finally {
      setLoading(false)
    }
  }

  const handleOpenCreate = () => {
    setIsEditing(false)
    setForm({
      username: '', first_name: '', last_name: '', email: '',
      student_id: '', department: '', academic_year: '3rd Year',
      gpa: '', attendance_rate: '', learning_preference: 'visual'
    })
    setShowModal(true)
  }

  const handleOpenEdit = (student) => {
    setIsEditing(true)
    setSelectedProfileId(student.profile_id || student.id)
    setForm({
      username: student.username || '',
      first_name: student.first_name || '',
      last_name: student.last_name || '',
      email: student.email || '',
      student_id: student.student_id || '',
      department: student.department || '',
      academic_year: student.academic_year || '3rd Year',
      gpa: student.gpa || '',
      attendance_rate: student.attendance_rate || '',
      learning_preference: student.learning_preference || 'visual'
    })
    setShowModal(true)
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    try {
      if (isEditing) {
        // Update operational metrics path
        await courseAPI.updateStudentProfile(selectedProfileId, form)
        toast.success('Student profile updated successfully!')
      } else {
        // Create full student entry path
        await courseAPI.createStudentProfile(form)
        toast.success('Student profile created successfully!')
      }
      setShowModal(false)
      fetchStudents()
    } catch (err) {
      console.error('Submission Error:', err.response?.data)
      toast.error(err.response?.data?.message || 'Failed to sync student data')
    }
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Students</h1>
          <p className="mt-1 text-gray-500">Manage and view student profiles</p>
        </div>
        {(isTeacher || isAdmin) && (
          <button onClick={handleOpenCreate} className="bg-indigo-600 hover:bg-indigo-700 text-white font-medium py-2 px-4 rounded-xl shadow-sm transition-all">
            + Add Student Profile
          </button>
        )}
      </div>

      {/* Filter and Search Bar */}
      <div className="flex items-center max-w-md">
        <input
          type="text"
          placeholder="Search students by name, ID, department..."
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          className="w-full border border-gray-200 rounded-xl px-4 py-2 text-sm focus:outline-none focus:border-indigo-500"
        />
      </div>

      {/* Roster Data Layout Table */}
      <div className="bg-white border border-gray-100 rounded-2xl shadow-sm overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full text-left border-collapse text-sm">
            <thead>
              <tr className="bg-gray-50/70 border-b border-gray-100 text-gray-500 font-medium uppercase tracking-wider text-xs">
                <th className="p-4">ID</th>
                <th className="p-4">Name</th>
                <th className="p-4">Email</th>
                <th className="p-4">Student ID</th>
                <th className="p-4">Department</th>
                <th className="p-4">GPA</th>
                <th className="p-4">Attendance</th>
                <th className="p-4">Learning Style</th>
                {(isTeacher || isAdmin) && <th className="p-4 text-center">Actions</th>}
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-50">
              {loading ? (
                <tr>
                  <td colSpan="9" className="text-center py-10 text-gray-400">Loading roster metrics...</td>
                </tr>
              ) : students.length === 0 ? (
                <tr>
                  <td colSpan="9" className="text-center py-12 text-gray-400 font-medium">No data available</td>
                </tr>
              ) : (
                students.map((student, idx) => (
                  <tr key={student.id || idx} className="hover:bg-gray-50/50 transition-colors text-gray-700">
                    <td className="p-4 font-mono text-xs text-gray-400">{idx + 1}</td>
                    <td className="p-4 font-medium text-gray-900">{student.first_name} {student.last_name}</td>
                    <td className="p-4 text-gray-500">{student.email}</td>
                    <td className="p-4 font-mono text-gray-600">{student.student_id || '-'}</td>
                    <td className="p-4">{student.department || '-'}</td>
                    <td className="p-4 font-semibold text-indigo-600">{student.gpa ? parseFloat(student.gpa).toFixed(2) : '-'}</td>
                    <td className="p-4">
                      {student.attendance_rate ? (
                        <span className={`inline-block px-2 py-0.5 rounded text-xs font-medium ${student.attendance_rate >= 85 ? 'bg-green-50 text-green-700' : 'bg-amber-50 text-amber-700'}`}>
                          {student.attendance_rate}%
                        </span>
                      ) : '-'}
                    </td>
                    <td className="p-4 capitalize"><span className="px-2 py-1 bg-gray-100 text-gray-600 rounded text-xs">{student.learning_preference || '-'}</span></td>
                    {(isTeacher || isAdmin) && (
                      <td className="p-4 text-center">
                        <div className="flex items-center justify-center gap-2">
                          <button onClick={() => handleOpenEdit(student)} className="text-indigo-600 hover:text-indigo-900 font-medium text-xs bg-indigo-50 hover:bg-indigo-100 px-3 py-1 rounded-lg transition-all">
                            Update
                          </button>
                          <button onClick={() => handleOpenEnroll(student)} className="text-green-600 hover:text-green-900 font-medium text-xs bg-green-50 hover:bg-green-100 px-3 py-1 rounded-lg transition-all">
                            Enroll Student
                          </button>
                        </div>
                      </td>
                    )}
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>

      {/* Enroll Student Modal */}
      {showEnrollModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-gray-900/40 backdrop-blur-xs p-4">
          <div className="bg-white rounded-2xl shadow-xl max-w-md w-full p-6 space-y-4">
            <h2 className="text-xl font-bold text-gray-900">Enroll Student in Course</h2>
            <p className="text-sm text-gray-500">Enrolling: <span className="font-semibold text-gray-800">{enrollStudentName}</span></p>
            <form onSubmit={handleEnrollSubmit} className="space-y-4">
              <div>
                <label className="block text-xs font-medium text-gray-600 mb-1">Select Course</label>
                <select
                  required
                  value={enrollCourseId}
                  onChange={(e) => setEnrollCourseId(e.target.value)}
                  className="w-full border border-gray-200 rounded-xl px-3 py-2 text-sm focus:outline-none focus:border-green-500 bg-white"
                >
                  <option value="">-- Choose a course --</option>
                  {courses.map((c) => (
                    <option key={c.id} value={c.id}>{c.code} - {c.title}</option>
                  ))}
                </select>
              </div>
              <div className="flex gap-3 pt-3">
                <button type="submit" disabled={enrolling} className="bg-green-600 hover:bg-green-700 text-white text-sm font-medium py-2 px-4 rounded-xl flex-1 shadow-xs transition-all disabled:opacity-50">
                  {enrolling ? 'Enrolling...' : 'Confirm Enrollment'}
                </button>
                <button type="button" onClick={() => setShowEnrollModal(false)} className="bg-gray-100 hover:bg-gray-200 text-gray-700 text-sm font-medium py-2 px-4 rounded-xl flex-1 transition-all">
                  Cancel
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Create / Edit Form Modal Backdrop */}
      {showModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-gray-900/40 backdrop-blur-xs p-4 overflow-y-auto">
          <div className="bg-white rounded-2xl shadow-xl max-w-lg w-full p-6 space-y-4 my-8 max-h-[90vh] overflow-y-auto">
            <h2 className="text-xl font-bold text-gray-900">{isEditing ? 'Modify Student Metrics' : 'Register New Student Profile'}</h2>
            <form onSubmit={handleSubmit} className="space-y-4">
              
              {!isEditing && (
                <div>
                  <label className="block text-xs font-medium text-gray-600 mb-1">Target Account Username</label>
                  <input required value={form.username} onChange={(e) => setForm({ ...form, username: e.target.value })} className="w-full border border-gray-200 rounded-xl px-3 py-2 text-sm focus:outline-none focus:border-indigo-500" placeholder="student_arjun" />
                </div>
              )}

              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="block text-xs font-medium text-gray-600 mb-1">First Name</label>
                  <input required value={form.first_name} onChange={(e) => setForm({ ...form, first_name: e.target.value })} className="w-full border border-gray-200 rounded-xl px-3 py-2 text-sm focus:outline-none focus:border-indigo-500" placeholder="Arjun" />
                </div>
                <div>
                  <label className="block text-xs font-medium text-gray-600 mb-1">Last Name</label>
                  <input required value={form.last_name} onChange={(e) => setForm({ ...form, last_name: e.target.value })} className="w-full border border-gray-200 rounded-xl px-3 py-2 text-sm focus:outline-none focus:border-indigo-500" placeholder="Verma" />
                </div>
              </div>

              <div>
                <label className="block text-xs font-medium text-gray-600 mb-1">Contact Email</label>
                <input required type="email" value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })} className="w-full border border-gray-200 rounded-xl px-3 py-2 text-sm focus:outline-none focus:border-indigo-500" placeholder="arjun@stuanalytics.edu" />
              </div>

              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="block text-xs font-medium text-gray-600 mb-1">Institutional Student ID</label>
                  <input required value={form.student_id} onChange={(e) => setForm({ ...form, student_id: e.target.value })} className="w-full border border-gray-200 rounded-xl px-3 py-2 text-sm focus:outline-none focus:border-indigo-500" placeholder="STU2026_01" />
                </div>
                <div>
                  <label className="block text-xs font-medium text-gray-600 mb-1">Department Stream</label>
                  <input required value={form.department} onChange={(e) => setForm({ ...form, department: e.target.value })} className="w-full border border-gray-200 rounded-xl px-3 py-2 text-sm focus:outline-none focus:border-indigo-500" placeholder="Computer Science" />
                </div>
              </div>

              <div className="grid grid-cols-3 gap-4">
                <div>
                  <label className="block text-xs font-medium text-gray-600 mb-1">Current GPA</label>
                  <input required type="number" step="0.01" min="0" max="10" value={form.gpa} onChange={(e) => setForm({ ...form, gpa: e.target.value })} className="w-full border border-gray-200 rounded-xl px-3 py-2 text-sm focus:outline-none focus:border-indigo-500" placeholder="8.5" />
                </div>
                <div>
                  <label className="block text-xs font-medium text-gray-600 mb-1">Attendance (%)</label>
                  <input required type="number" min="0" max="100" value={form.attendance_rate} onChange={(e) => setForm({ ...form, attendance_rate: e.target.value })} className="w-full border border-gray-200 rounded-xl px-3 py-2 text-sm focus:outline-none focus:border-indigo-500" placeholder="92" />
                </div>
                <div>
                  <label className="block text-xs font-medium text-gray-600 mb-1">Learning Style</label>
                  <select value={form.learning_preference} onChange={(e) => setForm({ ...form, learning_preference: e.target.value })} className="w-full border border-gray-200 rounded-xl px-3 py-2 text-sm focus:outline-none focus:border-indigo-500 bg-white">
                    <option value="visual">Visual</option>
                    <option value="auditory">Auditory</option>
                    <option value="reading">Reading</option>
                    <option value="kinesthetic">Kinesthetic</option>
                  </select>
                </div>
              </div>

              <div className="flex gap-3 pt-3">
                <button type="submit" className="bg-indigo-600 hover:bg-indigo-700 text-white text-sm font-medium py-2 px-4 rounded-xl flex-1 shadow-xs transition-all">
                  {isEditing ? 'Commit Profile Updates' : 'Save New Profile'}
                </button>
                <button type="button" onClick={() => setShowModal(false)} className="bg-gray-100 hover:bg-gray-200 text-gray-700 text-sm font-medium py-2 px-4 rounded-xl flex-1 transition-all">
                  Cancel
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  )
}