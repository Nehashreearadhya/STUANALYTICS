import { useState, useEffect } from 'react'
import { courseAPI } from '../api/endpoints'
import { useAuth } from '../context/AuthContext'
import DataTable from '../components/DataTable'
import toast from 'react-hot-toast'

export default function Attendance() {
  const { isStudent } = useAuth()
  const [records, setRecords] = useState([])
  const [loading, setLoading] = useState(true)
  const [page, setPage] = useState(1)
  const [total, setTotal] = useState(0)
  const [courseFilter, setCourseFilter] = useState('')

  useEffect(() => { fetchAttendance() }, [page, courseFilter])

  const fetchAttendance = async () => {
    setLoading(true)
    try {
      const params = { page, course: courseFilter || undefined }
      const res = isStudent
        ? await courseAPI.getMyAttendance()
        : await courseAPI.listAttendance(params)
      const data = res.data.data
      setRecords(data.results || data)
      setTotal(data.count || data.length || 0)
    } catch (err) {
      console.error('Attendance fetch error:', err)
      toast.error('Failed to load attendance')
    } finally {
      setLoading(false)
    }
  }

  const statusColors = {
    present: 'badge-success',
    absent: 'badge-danger',
    late: 'badge-warning',
    excused: 'badge-info',
  }

  const columns = [
    ...(!isStudent ? [{ key: 'id', label: 'ID' }] : []),
    ...(!isStudent ? [{ key: 'student_name', label: 'Student' }] : []),
    { key: 'course_code', label: 'Course' },
    { key: 'date', label: 'Date' },
    {
      key: 'status', label: 'Status',
      render: (val) => <span className={statusColors[val] || 'badge-info'}>{val}</span>,
    },
    { key: 'notes', label: 'Notes' },
  ]

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Attendance Records</h1>
          <p className="mt-1 text-gray-500">
            {isStudent ? 'View your attendance history' : 'Track student attendance'}
          </p>
        </div>
        {!isStudent && (
          <select
            value={courseFilter}
            onChange={(e) => { setCourseFilter(e.target.value); setPage(1) }}
            className="input-field w-48"
          >
            <option value="">All Courses</option>
          </select>
        )}
      </div>

      <DataTable
        columns={columns}
        data={records}
        loading={loading}
        pagination={isStudent ? null : { page, total, pageSize: 20 }}
        onPageChange={setPage}
      />
    </div>
  )
}
