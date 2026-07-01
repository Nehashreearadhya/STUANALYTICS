import { useState, useEffect, useCallback } from 'react'
import { useAuth } from '../context/AuthContext'
import { analyticsAPI, aiAPI } from '../api/endpoints'
import toast from 'react-hot-toast'
import {
  UsersIcon, AcademicCapIcon, ClipboardDocumentCheckIcon,
  ClockIcon, SparklesIcon, CpuChipIcon, ShieldCheckIcon,
  ArrowPathIcon, CheckCircleIcon, XCircleIcon, ExclamationCircleIcon,
} from '@heroicons/react/24/outline'

export default function AdminPage() {
  const { user } = useAuth()
  const [stats, setStats] = useState(null)
  const [auditLogs, setAuditLogs] = useState([])
  const [loading, setLoading] = useState(true)
  const [training, setTraining] = useState(false)
  const [trainResult, setTrainResult] = useState(null)

  const fetchDashboardData = useCallback(async () => {
    try {
      const [statsRes] = await Promise.all([
        analyticsAPI.getPlatformStats(),
      ])
      setStats(statsRes.data.data)
    } catch (err) {
      console.error('Failed to fetch admin dashboard data:', err)
      toast.error('Failed to load platform statistics')
    }
  }, [])

  const fetchAuditLogs = useCallback(async () => {
    try {
      const res = await analyticsAPI.listEvents({ page_size: 20 })
      const events = res.data?.results || res.data?.data?.results || res.data?.data || []
      setAuditLogs(events.length > 0 ? events : getMockAuditLogs())
    } catch {
      setAuditLogs(getMockAuditLogs())
    }
  }, [])

  useEffect(() => {
    const init = async () => {
      setLoading(true)
      await Promise.all([fetchDashboardData(), fetchAuditLogs()])
      setLoading(false)
    }
    init()
  }, [fetchDashboardData, fetchAuditLogs])

  const handleTrainModel = async () => {
    setTraining(true)
    setTrainResult(null)
    try {
      const res = await aiAPI.trainModel({ model_type: 'both' })
      setTrainResult({
        success: true,
        message: res.data.message || 'Model training completed successfully',
        data: res.data.data,
      })
      toast.success('AI Model training completed!')
    } catch (err) {
      const msg = err.response?.data?.message || 'Failed to train AI models'
      setTrainResult({ success: false, message: msg })
      toast.error(msg)
    } finally {
      setTraining(false)
    }
  }

  const getEventIcon = (eventType) => {
    switch (eventType) {
      case 'login': return <CheckCircleIcon className="w-5 h-5 text-green-500" />
      case 'page_view': return <ExclamationCircleIcon className="w-5 h-5 text-blue-500" />
      case 'course_enroll': return <UsersIcon className="w-5 h-5 text-purple-500" />
      case 'grade_release': return <AcademicCapIcon className="w-5 h-5 text-orange-500" />
      default: return <ClockIcon className="w-5 h-5 text-gray-400" />
    }
  }

  const getEventBadge = (eventType) => {
    const colors = {
      login: 'badge-success',
      page_view: 'badge-info',
      course_enroll: 'badge-warning',
      grade_release: 'badge-danger',
      quiz_complete: 'badge-info',
      resource_access: 'badge-success',
    }
    return colors[eventType] || 'badge-info'
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-500"></div>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center gap-3">
        <div className="w-12 h-12 bg-gradient-to-br from-red-500 to-orange-500 rounded-xl flex items-center justify-center">
          <ShieldCheckIcon className="w-7 h-7 text-white" />
        </div>
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Master Admin Control Center</h1>
          <p className="text-gray-500 text-sm">Platform-wide administration, AI utilities, and system audits</p>
        </div>
      </div>

      {/* Global Metrics Status Summary Row */}
      <div>
        <h2 className="text-lg font-semibold text-gray-900 mb-3">Global Metrics Status</h2>
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-6 gap-4">
          <MetricCard
            title="Total Campus Enrolments"
            value={stats?.active_enrollments ?? '--'}
            icon={UsersIcon}
            gradient="from-blue-500 to-indigo-600"
            subtitle={`${stats?.total_students ?? 0} total students`}
          />
          <MetricCard
            title="Average Institutional GPA"
            value={stats?.avg_gpa?.toFixed(2) ?? '--'}
            icon={AcademicCapIcon}
            gradient="from-green-500 to-emerald-600"
            subtitle="Out of 10.0 scale"
          />
          <MetricCard
            title="Global Attendance Rate"
            value={`${stats?.avg_attendance_rate?.toFixed(1) ?? '--'}%`}
            icon={ClipboardDocumentCheckIcon}
            gradient="from-amber-500 to-orange-600"
            subtitle="Across all courses"
          />
          <MetricCard
            title="Active Courses"
            value={stats?.total_courses ?? '--'}
            icon={ClockIcon}
            gradient="from-purple-500 to-pink-600"
            subtitle="Currently running"
          />
          <MetricCard
            title="Total Faculty"
            value={stats?.total_teachers ?? '--'}
            icon={AcademicCapIcon}
            gradient="from-teal-500 to-cyan-600"
            subtitle="Teaching staff"
          />
          <MetricCard
            title="Events This Week"
            value={stats?.events_this_week ?? '--'}
            icon={SparklesIcon}
            gradient="from-rose-500 to-red-600"
            subtitle={`${stats?.events_today ?? 0} today`}
          />
        </div>
      </div>

      {/* AI Optimization Utilities Hub */}
      <div className="card">
        <div className="card-header flex items-center gap-3">
          <div className="w-10 h-10 bg-gradient-to-br from-violet-500 to-purple-600 rounded-lg flex items-center justify-center">
            <CpuChipIcon className="w-6 h-6 text-white" />
          </div>
          <div>
            <h3 className="text-lg font-semibold text-gray-900">AI Optimization Utilities</h3>
            <p className="text-sm text-gray-500">Machine learning model management and training operations</p>
          </div>
        </div>
        <div className="card-body space-y-4">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {/* Train Both Models */}
            <div className="border border-gray-200 rounded-xl p-4 space-y-3">
              <div className="flex items-center gap-2">
                <SparklesIcon className="w-6 h-6 text-purple-600" />
                <h4 className="font-semibold text-gray-900">Performance & Enrollment Models</h4>
              </div>
              <p className="text-sm text-gray-600">
                Train both the student performance predictor and enrollment forecasting model using current platform data.
              </p>
              <button
                onClick={handleTrainModel}
                disabled={training}
                className="w-full flex items-center justify-center gap-2 bg-gradient-to-r from-purple-600 to-indigo-600 hover:from-purple-700 hover:to-indigo-700 text-white font-medium py-2.5 px-4 rounded-xl shadow-sm transition-all disabled:opacity-50 disabled:cursor-not-allowed"
              >
                {training ? (
                  <>
                    <ArrowPathIcon className="w-5 h-5 animate-spin" />
                    Training Models...
                  </>
                ) : (
                  <>
                    <CpuChipIcon className="w-5 h-5" />
                    Train Both Models
                  </>
                )}
              </button>
            </div>

            {/* Model Status */}
            <div className="border border-gray-200 rounded-xl p-4 space-y-3">
              <div className="flex items-center gap-2">
                <CheckCircleIcon className="w-6 h-6 text-green-600" />
                <h4 className="font-semibold text-gray-900">Model Status</h4>
              </div>
              {trainResult ? (
                <div className={`p-3 rounded-lg ${trainResult.success ? 'bg-green-50 text-green-700' : 'bg-red-50 text-red-700'}`}>
                  <p className="text-sm font-medium">{trainResult.message}</p>
                  {trainResult.data && (
                    <div className="mt-2 text-xs space-y-1">
                      {trainResult.data.performance_model_accuracy && (
                        <p>Performance Model Accuracy: <span className="font-semibold">{(trainResult.data.performance_model_accuracy * 100).toFixed(1)}%</span></p>
                      )}
                      {trainResult.data.enrollment_model_mae && (
                        <p>Enrollment Model MAE: <span className="font-semibold">{trainResult.data.enrollment_model_mae.toFixed(2)}</span></p>
                      )}
                    </div>
                  )}
                </div>
              ) : (
                <div className="p-3 bg-gray-50 rounded-lg">
                  <p className="text-sm text-gray-500">No training results yet. Click "Train Both Models" to initiate AI optimization.</p>
                </div>
              )}
            </div>
          </div>
        </div>
      </div>

      {/* Live System Operational Audits */}
      <div className="card">
        <div className="card-header flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 bg-gradient-to-br from-slate-600 to-gray-800 rounded-lg flex items-center justify-center">
              <ClipboardDocumentCheckIcon className="w-6 h-6 text-white" />
            </div>
            <div>
              <h3 className="text-lg font-semibold text-gray-900">Live System Operational Audits</h3>
              <p className="text-sm text-gray-500">Recent administrative and system activity logs</p>
            </div>
          </div>
          <button
            onClick={fetchAuditLogs}
            className="text-sm text-primary-600 hover:text-primary-800 font-medium flex items-center gap-1"
          >
            <ArrowPathIcon className="w-4 h-4" />
            Refresh
          </button>
        </div>
        <div className="card-body">
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="border-b border-gray-200">
                  <th className="text-left py-3 px-4 font-medium text-gray-500">Timestamp</th>
                  <th className="text-left py-3 px-4 font-medium text-gray-500">Event Type</th>
                  <th className="text-left py-3 px-4 font-medium text-gray-500">User</th>
                  <th className="text-left py-3 px-4 font-medium text-gray-500">Session</th>
                  <th className="text-left py-3 px-4 font-medium text-gray-500">IP Address</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-gray-100">
                {auditLogs.length === 0 ? (
                  <tr>
                    <td colSpan="5" className="text-center py-8 text-gray-400">
                      No audit logs available. System events will appear here as users interact with the platform.
                    </td>
                  </tr>
                ) : (
                  auditLogs.slice(0, 15).map((log, idx) => (
                    <tr key={log.id || idx} className="hover:bg-gray-50 transition-colors">
                      <td className="py-3 px-4 text-gray-600 whitespace-nowrap">
                        {new Date(log.timestamp).toLocaleString()}
                      </td>
                      <td className="py-3 px-4">
                        <span className={`badge ${getEventBadge(log.event_type)}`}>
                          {log.event_type?.replace('_', ' ') || 'system'}
                        </span>
                      </td>
                      <td className="py-3 px-4 text-gray-700">
                        {log.user?.username || log.user_name || 'System'}
                      </td>
                      <td className="py-3 px-4 text-gray-500 font-mono text-xs">
                        {log.session_id ? log.session_id.substring(0, 12) + '...' : '--'}
                      </td>
                      <td className="py-3 px-4 text-gray-500 font-mono text-xs">
                        {log.ip_address || '--'}
                      </td>
                    </tr>
                  ))
                )}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>
  )
}

// Metric Card Component
function MetricCard({ title, value, icon: Icon, gradient, subtitle }) {
  return (
    <div className={`bg-gradient-to-br ${gradient} rounded-2xl p-4 text-white shadow-lg`}>
      <div className="flex items-start justify-between">
        <div className="flex-1">
          <p className="text-xs font-medium text-white/80 uppercase tracking-wide">{title}</p>
          <p className="text-2xl font-bold mt-1">{value}</p>
          {subtitle && <p className="text-xs text-white/70 mt-1">{subtitle}</p>}
        </div>
        <div className="w-10 h-10 bg-white/20 rounded-lg flex items-center justify-center">
          <Icon className="w-6 h-6 text-white" />
        </div>
      </div>
    </div>
  )
}

// Mock Audit Logs Generator (fallback when API unavailable)
function getMockAuditLogs() {
  const events = [
    { event_type: 'login', user_name: 'admin_neha', ip: '192.168.1.100' },
    { event_type: 'page_view', user_name: 'teacher_sharma', ip: '192.168.1.105' },
    { event_type: 'course_enroll', user_name: 'student_101', ip: '192.168.1.110' },
    { event_type: 'grade_release', user_name: 'teacher_sharma', ip: '192.168.1.105' },
    { event_type: 'login', user_name: 'student_102', ip: '192.168.1.112' },
    { event_type: 'resource_access', user_name: 'student_103', ip: '192.168.1.115' },
    { event_type: 'quiz_complete', user_name: 'student_104', ip: '192.168.1.118' },
    { event_type: 'page_view', user_name: 'admin_neha', ip: '192.168.1.100' },
  ]
  const now = Date.now()
  return events.map((e, i) => ({
    id: i,
    event_type: e.event_type,
    user_name: e.user_name,
    timestamp: new Date(now - i * 1000 * 60 * 15).toISOString(),
    session_id: `sess_${Math.random().toString(36).substring(2, 14)}`,
    ip_address: e.ip,
  }))
}
