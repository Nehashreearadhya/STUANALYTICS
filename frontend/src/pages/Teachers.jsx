import { useState, useEffect } from 'react'
import { profileAPI } from '../api/endpoints'
import DataTable from '../components/DataTable'
import toast from 'react-hot-toast'

export default function Teachers() {
  const [teachers, setTeachers] = useState([])
  const [loading, setLoading] = useState(true)
  const [page, setPage] = useState(1)
  const [total, setTotal] = useState(0)
  const [search, setSearch] = useState('')

  useEffect(() => {
    fetchTeachers()
  }, [page, search])

  const fetchTeachers = async () => {
    setLoading(true)
    try {
      const res = await profileAPI.listTeachers({ page, search, page_size: 20 })
      const data = res.data.data
      setTeachers(data.results || data)
      setTotal(data.count || data.length || 0)
    } catch {
      toast.error('Failed to load teachers')
    } finally {
      setLoading(false)
    }
  }

  const columns = [
    { key: 'id', label: 'ID' },
    {
      key: 'user', label: 'Name',
      render: (val) => val ? `${val.first_name} ${val.last_name}` : '-',
    },
    {
      key: 'user', label: 'Email',
      render: (val) => val?.email || '-',
    },
    { key: 'employee_id', label: 'Employee ID' },
    { key: 'department', label: 'Department' },
    { key: 'designation', label: 'Designation' },
    { key: 'specialization', label: 'Specialization' },
    {
      key: 'years_of_experience', label: 'Experience',
      render: (val) => val ? `${val} yrs` : '-',
    },
  ]

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Teachers</h1>
          <p className="mt-1 text-gray-500">Manage and view teacher profiles</p>
        </div>
        <input
          type="text"
          placeholder="Search teachers..."
          value={search}
          onChange={(e) => { setSearch(e.target.value); setPage(1) }}
          className="input-field w-64"
        />
      </div>

      <DataTable
        columns={columns}
        data={teachers}
        loading={loading}
        pagination={{ page, total, pageSize: 20 }}
        onPageChange={setPage}
      />
    </div>
  )
}
