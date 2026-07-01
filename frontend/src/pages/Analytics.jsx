import { useState, useEffect } from 'react'
import { analyticsAPI } from '../api/endpoints'
import { useAuth } from '../context/AuthContext'
import StatCard from '../components/StatCard'
import {
  UsersIcon, AcademicCapIcon, BookOpenIcon,
  ChartBarIcon, ClipboardDocumentCheckIcon,
} from '@heroicons/react/24/outline'
import {
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip,
  ResponsiveContainer, LineChart, Line, PieChart, Pie, Cell, Legend,
} from 'recharts'

const COLORS = ['#667eea', '#764ba2', '#f093fb', '#4facfe', '#00f2fe', '#43e97b', '#fa709a', '#fee140']

export default function Analytics() {
  const { isAdmin, isTeacher } = useAuth()
  const [stats, setStats] = useState(null)
  const [dashboards, setDashboards] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    const fetch = async () => {
      try {
        const [statsRes, dashRes] = await Promise.all([
          analyticsAPI.getPlatformStats(),
          analyticsAPI.listDashboards(),
        ])
        setStats(statsRes.data.data)
        setDashboards(dashRes.data?.data?.results || dashRes.data?.data || [])
      } catch {
        // Will use fallback data
      } finally {
        setLoading(false)
      }
    }
    fetch()
  }, [])

  // Sample chart data for demonstration
  const enrollmentTrend = [
    { month: 'Jan', students: 320 },
    { month: 'Feb', students: 340 },
    { month: 'Mar', students: 365 },
    { month: 'Apr', students: 380 },
    { month: 'May', students: 410 },
    { month: 'Jun', students: 425 },
  ]

  const gradeDistribution = [
    { grade: 'A', count: 45 },
    { grade: 'B', count: 85 },
    { grade: 'C', count: 60 },
    { grade: 'D', count: 25 },
    { grade: 'F', count: 10 },
  ]

  const attendanceBreakdown = [
    { name: 'Present', value: 72 },
    { name: 'Late', value: 8 },
    { name: 'Absent', value: 15 },
    { name: 'Excused', value: 5 },
  ]

  if (loading) {
    return (
      <div className="flex justify-center py-12">
        <div className="animate-spin rounded-full h-10 w-10 border-b-2 border-primary-500"></div>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Analytics Dashboard</h1>
        <p className="mt-1 text-gray-500">Comprehensive insights into academic performance</p>
      </div>

      {/* Stats Row */}
      {stats && (
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
          <StatCard title="Total Students" value={stats.total_students} icon={UsersIcon} color="primary" />
          <StatCard title="Active Courses" value={stats.total_courses} icon={BookOpenIcon} color="accent" />
          <StatCard title="Avg Attendance" value={`${stats.avg_attendance_rate}%`} icon={ClipboardDocumentCheckIcon} color="green" />
          <StatCard title="Avg GPA" value={stats.avg_gpa?.toFixed(2)} icon={AcademicCapIcon} color="blue" />
        </div>
      )}

      {/* Charts */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Enrollment Trend */}
        <div className="card">
          <div className="card-header">
            <h3 className="text-lg font-semibold text-gray-900">Enrollment Trend</h3>
          </div>
          <div className="card-body">
            <div className="h-72">
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={enrollmentTrend}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
                  <XAxis dataKey="month" fontSize={12} />
                  <YAxis fontSize={12} />
                  <Tooltip />
                  <Line type="monotone" dataKey="students" stroke="#667eea" strokeWidth={3} dot={{ fill: '#667eea', r: 4 }} />
                </LineChart>
              </ResponsiveContainer>
            </div>
          </div>
        </div>

        {/* Grade Distribution */}
        <div className="card">
          <div className="card-header">
            <h3 className="text-lg font-semibold text-gray-900">Grade Distribution</h3>
          </div>
          <div className="card-body">
            <div className="h-72">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={gradeDistribution}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
                  <XAxis dataKey="grade" fontSize={12} />
                  <YAxis fontSize={12} />
                  <Tooltip />
                  <Bar dataKey="count" radius={[4, 4, 0, 0]}>
                    {gradeDistribution.map((_, index) => (
                      <Cell key={index} fill={COLORS[index % COLORS.length]} />
                    ))}
                  </Bar>
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>
        </div>

        {/* Attendance Breakdown */}
        <div className="card">
          <div className="card-header">
            <h3 className="text-lg font-semibold text-gray-900">Attendance Breakdown</h3>
          </div>
          <div className="card-body">
            <div className="h-72">
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  <Pie
                    data={attendanceBreakdown}
                    cx="50%" cy="50%"
                    innerRadius={60} outerRadius={100}
                    paddingAngle={5}
                    dataKey="value"
                    label={({ name, percent }) => `${name} ${(percent * 100).toFixed(0)}%`}
                  >
                    {attendanceBreakdown.map((_, index) => (
                      <Cell key={index} fill={COLORS[index % COLORS.length]} />
                    ))}
                  </Pie>
                  <Tooltip />
                  <Legend />
                </PieChart>
              </ResponsiveContainer>
            </div>
          </div>
        </div>

        {/* Power BI Dashboards */}
        <div className="card">
          <div className="card-header">
            <h3 className="text-lg font-semibold text-gray-900">Power BI Dashboards</h3>
          </div>
          <div className="card-body">
            {dashboards.length === 0 ? (
              <div className="text-center py-8">
                <ChartBarIcon className="w-12 h-12 text-gray-300 mx-auto mb-3" />
                <p className="text-gray-500">No Power BI dashboards configured</p>
                <p className="text-sm text-gray-400 mt-1">Configure dashboards in admin settings</p>
              </div>
            ) : (
              <div className="space-y-3">
                {dashboards.map((dash) => (
                  <div key={dash.id} className="flex items-center justify-between p-4 bg-gray-50 rounded-lg">
                    <div>
                      <p className="font-medium text-gray-900">{dash.name}</p>
                      <p className="text-sm text-gray-500">{dash.get_dashboard_type_display || dash.dashboard_type}</p>
                    </div>
                    <button
                      onClick={async () => {
                        try {
                          const res = await analyticsAPI.getDashboardEmbed(dash.id)
                          // In production, use powerbi-client-react to embed
                          toast.success('Dashboard embed token generated')
                        } catch {
                          toast.error('Failed to get embed token')
                        }
                      }}
                      className="btn-primary text-sm"
                    >
                      Open Dashboard
                    </button>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}
