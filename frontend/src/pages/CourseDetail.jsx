import { useState, useEffect } from 'react'
import { useParams } from 'react-router-dom'
import { courseAPI } from '../api/endpoints'
import { useAuth } from '../context/AuthContext'
import DataTable from '../components/DataTable'
import toast from 'react-hot-toast'

export default function CourseDetail() {
  const { id } = useParams()
  const { isTeacher, isAdmin, isStudent, user } = useAuth()
  const [course, setCourse] = useState(null)
  const [students, setStudents] = useState([])
  const [grades, setGrades] = useState([])
  const [activeTab, setActiveTab] = useState('overview')
  const [loading, setLoading] = useState(true)
  const [enrolling, setEnrolling] = useState(false)

  useEffect(() => {
    const fetch = async () => {
      try {
        const [courseRes, studentsRes, gradesRes] = await Promise.all([
          courseAPI.get(id),
          courseAPI.getStudents(id),
          courseAPI.getGrades(id),
        ])
        setCourse(courseRes.data.data)
        setStudents(studentsRes.data.data || [])
        setGrades(gradesRes.data.data || [])
      } catch {
        toast.error('Failed to load course details')
      } finally {
        setLoading(false)
      }
    }
    fetch()
  }, [id])

  const isEnrolled = students.some((s) => s.student === user?.id)

  const handleEnroll = async () => {
    if (!user?.id) return toast.error('Please log in to enroll')
    setEnrolling(true)
    try {
      await courseAPI.createEnrollment({ student: user.id, course: parseInt(id) })
      toast.success('Successfully enrolled in course!')
      // Refresh student list
      const studentsRes = await courseAPI.getStudents(id)
      setStudents(studentsRes.data.data || [])
    } catch (err) {
      toast.error(err.response?.data?.message || err.response?.data?.student?.[0] || 'Failed to enroll')
    } finally {
      setEnrolling(false)
    }
  }

  if (loading) {
    return (
      <div className="flex justify-center py-12">
        <div className="animate-spin rounded-full h-10 w-10 border-b-2 border-primary-500"></div>
      </div>
    )
  }

  if (!course) return <p className="text-gray-500">Course not found</p>

  const tabs = [
    { id: 'overview', label: 'Overview' },
    { id: 'students', label: 'Students' },
    { id: 'grades', label: 'Grades' },
    ...(isStudent ? [{ id: 'syllabus', label: 'Syllabus' }] : []),
  ]

  const gradeColumns = [
    { key: 'id', label: 'ID' },
    { key: 'student_name', label: 'Student' },
    { key: 'title', label: 'Assessment' },
    { key: 'grade_type', label: 'Type' },
    { key: 'score', label: 'Score' },
    { key: 'letter_grade', label: 'Grade' },
  ]

  return (
    <div className="space-y-6">
      <div className="flex items-center gap-3 flex-wrap">
        <span className="text-sm font-mono text-primary-600 bg-primary-50 px-3 py-1 rounded">{course.code}</span>
        <h1 className="text-2xl font-bold text-gray-900">{course.title}</h1>
        <span className={`badge ${course.status === 'active' ? 'badge-success' : 'badge-info'}`}>{course.status}</span>
        {isStudent && !isEnrolled && (
          <button
            onClick={handleEnroll}
            disabled={enrolling}
            className="ml-auto bg-green-600 hover:bg-green-700 text-white font-medium py-2 px-5 rounded-xl shadow-sm transition-all disabled:opacity-50"
          >
            {enrolling ? 'Enrolling...' : '+ Enroll in Course'}
          </button>
        )}
        {isStudent && isEnrolled && (
          <span className="ml-auto badge-success px-3 py-1 rounded-lg text-sm font-medium">✓ Enrolled</span>
        )}
      </div>

      <p className="text-gray-600">{course.description}</p>

      {/* Tabs */}
      <div className="border-b border-gray-200">
        <nav className="flex gap-6">
          {tabs.map((tab) => (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id)}
              className={`py-3 text-sm font-medium border-b-2 transition-colors ${
                activeTab === tab.id
                  ? 'border-primary-500 text-primary-600'
                  : 'border-transparent text-gray-500 hover:text-gray-700'
              }`}
            >
              {tab.label}
            </button>
          ))}
        </nav>
      </div>

      {activeTab === 'overview' && (
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          <div className="card card-body">
            <p className="text-sm text-gray-500">Credits</p>
            <p className="text-2xl font-bold">{course.credits}</p>
          </div>
          <div className="card card-body">
            <p className="text-sm text-gray-500">Enrollment</p>
            <p className="text-2xl font-bold">{course.current_enrollment}/{course.max_students}</p>
          </div>
          <div className="card card-body">
            <p className="text-sm text-gray-500">Teacher</p>
            <p className="text-2xl font-bold">{course.teacher_name || 'Unassigned'}</p>
          </div>
          {course.schedule && (
            <div className="card card-body">
              <p className="text-sm text-gray-500">Schedule</p>
              <p className="text-lg font-medium">{course.schedule}</p>
            </div>
          )}
          {course.room && (
            <div className="card card-body">
              <p className="text-sm text-gray-500">Room</p>
              <p className="text-lg font-medium">{course.room}</p>
            </div>
          )}
        </div>
      )}

      {activeTab === 'students' && (
        <div className="space-y-3">
          {students.length === 0 ? (
            <p className="text-gray-500">No students enrolled yet</p>
          ) : (
            students.map((enrollment) => (
              <div key={enrollment.id} className="card card-body flex items-center justify-between">
                <div className="flex items-center gap-3">
                  <div className="w-10 h-10 rounded-full bg-primary-100 flex items-center justify-center text-primary-700 font-semibold">
                    {enrollment.student_name?.[0] || '?'}
                  </div>
                  <div>
                    <p className="font-medium">{enrollment.student_name}</p>
                    <p className="text-sm text-gray-500">Enrolled: {new Date(enrollment.enrolled_at).toLocaleDateString()}</p>
                  </div>
                </div>
                <span className="badge-success">{enrollment.status}</span>
              </div>
            ))
          )}
        </div>
      )}

      {activeTab === 'grades' && (
        <DataTable columns={gradeColumns} data={grades} loading={false} />
      )}

      {activeTab === 'syllabus' && (
        <div className="space-y-6">
          <div className="card card-body">
            <h3 className="text-lg font-bold text-gray-900 mb-2">Course Syllabus</h3>
            <p className="text-gray-700 whitespace-pre-line">
              {course.syllabus_copy || course.syllabus || 'Syllabus not yet available.'}
            </p>
          </div>
          <div className="card card-body">
            <h3 className="text-lg font-bold text-gray-900 mb-2">Fundamentals Outline</h3>
            <p className="text-gray-700 whitespace-pre-line">
              {course.fundamentals_outline || 'Outline not yet available.'}
            </p>
          </div>
        </div>
      )}
    </div>
  )
}
