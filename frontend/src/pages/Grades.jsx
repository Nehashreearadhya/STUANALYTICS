import { useState, useEffect } from 'react'
import { courseAPI } from '../api/endpoints'
import { useAuth } from '../context/AuthContext'
import DataTable from '../components/DataTable'
import toast from 'react-hot-toast'

export default function Grades() {
  const { isStudent } = useAuth()
  const [grades, setGrades] = useState([])
  const [loading, setLoading] = useState(true)
  const [page, setPage] = useState(1)
  const [total, setTotal] = useState(0)

  useEffect(() => { fetchGrades() }, [page])

  const fetchGrades = async () => {
    setLoading(true)
    try {
      const res = isStudent
        ? await courseAPI.getMyGrades()
        : await courseAPI.listGrades({ page, page_size: 20 })
      const data = res.data.data
      setGrades(data.results || data)
      setTotal(data.count || data.length || 0)
    } catch {
      toast.error('Failed to load grades')
    } finally {
      setLoading(false)
    }
  }

  const columns = [
    { key: 'id', label: 'ID' },
    { key: 'student_name', label: 'Student' },
    { key: 'course_code', label: 'Course' },
    { key: 'title', label: 'Assessment' },
    { key: 'grade_type', label: 'Type' },
    {
      key: 'score', label: 'Score',
      render: (val, row) => `${val}/${row.max_score}`,
    },
    {
      key: 'letter_grade', label: 'Grade',
      render: (val) => {
        const colors = { A: 'badge-success', B: 'badge-info', C: 'badge-warning', D: 'badge-warning', F: 'badge-danger' }
        return <span className={colors[val] || 'badge-info'}>{val}</span>
      },
    },
    {
      key: 'percentage', label: '%',
      render: (val) => `${val?.toFixed(1)}%`,
    },
  ]

  // Add Class Rank column for students
  if (isStudent) {
    columns.push({
      key: 'class_rank', label: 'Class Rank',
      render: (val, row) => {
        if (!val || !row.class_size) return <span className="text-gray-400">--</span>
        const suffix = val === 1 ? 'st' : val === 2 ? 'nd' : val === 3 ? 'rd' : 'th'
        return (
          <span className={`font-semibold ${val <= 3 ? 'text-green-600' : val <= 10 ? 'text-blue-600' : 'text-gray-600'}`}>
            {val}{suffix} out of {row.class_size} students
          </span>
        )
      },
    })
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">
          {isStudent ? 'My Grades' : 'Grades Management'}
        </h1>
        <p className="mt-1 text-gray-500">
          {isStudent ? 'View your academic performance' : 'View and manage student grades'}
        </p>
      </div>

      <DataTable
        columns={columns}
        data={grades}
        loading={loading}
        pagination={isStudent ? null : { page, total, pageSize: 20 }}
        onPageChange={setPage}
      />
    </div>
  )
}
