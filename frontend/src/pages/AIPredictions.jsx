import { useState } from 'react'
import { aiAPI, genaiAPI } from '../api/endpoints'
import { useAuth } from '../context/AuthContext'
import toast from 'react-hot-toast'
import {
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip,
  ResponsiveContainer,
} from 'recharts'

export default function AIPredictions() {
  const { isAdmin } = useAuth()
  const [activeTab, setActiveTab] = useState('risk')
  const [riskResults, setRiskResults] = useState([])
  const [enrollmentResults, setEnrollmentResults] = useState([])
  const [featureImportance, setFeatureImportance] = useState([])
  const [reportCard, setReportCard] = useState('')
  const [studyRecs, setStudyRecs] = useState('')
  const [loading, setLoading] = useState(false)
  const [trainLoading, setTrainLoading] = useState(false)

  const predictRisk = async () => {
    setLoading(true)
    try {
      const res = await aiAPI.predictRisk({})
      setRiskResults(res.data.data || [])
      toast.success('Risk prediction completed')
    } catch (err) {
      toast.error(err.response?.data?.message || 'Prediction failed - train model first')
    } finally {
      setLoading(false)
    }
  }

  const predictEnrollment = async () => {
    setLoading(true)
    try {
      const res = await aiAPI.predictEnrollment({ months_ahead: 3 })
      setEnrollmentResults(res.data.data || [])
      toast.success('Enrollment prediction completed')
    } catch (err) {
      toast.error(err.response?.data?.message || 'Prediction failed - train model first')
    } finally {
      setLoading(false)
    }
  }

  const trainModels = async () => {
    setTrainLoading(true)
    try {
      await aiAPI.trainModel({ model_type: 'both' })
      toast.success('Models trained successfully')
      // Fetch feature importance after training
      try {
        const impRes = await aiAPI.getFeatureImportance()
        setFeatureImportance(impRes.data.data || [])
      } catch {}
    } catch {
      toast.error('Training failed')
    } finally {
      setTrainLoading(false)
    }
  }

  const generateReportCard = async (studentId) => {
    setLoading(true)
    try {
      const res = await genaiAPI.generateReportCard({ student_id: studentId })
      setReportCard(res.data.data.summary)
      toast.success('Report card generated')
    } catch (err) {
      toast.error(err.response?.data?.message || 'Generation failed')
    } finally {
      setLoading(false)
    }
  }

  const generateStudyRecs = async (studentId) => {
    setLoading(true)
    try {
      const res = await genaiAPI.generateStudyRecommendations({ student_id: studentId })
      setStudyRecs(res.data.data.recommendations)
      toast.success('Study recommendations generated')
    } catch (err) {
      toast.error(err.response?.data?.message || 'Generation failed')
    } finally {
      setLoading(false)
    }
  }

  const riskColorMap = {
    safe: 'badge-success',
    at_risk: 'badge-warning',
    high_risk: 'badge-danger',
  }

  const tabs = [
    { id: 'risk', label: 'Risk Prediction' },
    { id: 'enrollment', label: 'Enrollment Forecast' },
    { id: 'genai', label: 'AI Reports' },
    { id: 'training', label: 'Model Training' },
  ]

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">AI & Predictive Analytics</h1>
        <p className="mt-1 text-gray-500">Machine learning insights and AI-powered recommendations</p>
      </div>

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

      {/* Risk Prediction Tab */}
      {activeTab === 'risk' && (
        <div className="space-y-4">
          <div className="flex items-center gap-4">
            <button onClick={predictRisk} disabled={loading} className="btn-primary">
              {loading ? 'Predicting...' : 'Run Risk Prediction'}
            </button>
            <p className="text-sm text-gray-500">Identifies students at risk of failing or dropping out</p>
          </div>

          {riskResults.length > 0 && (
            <div className="card">
              <div className="table-container">
                <table className="data-table">
                  <thead>
                    <tr>
                      <th>Student ID</th>
                      <th>Risk Level</th>
                      <th>Confidence</th>
                      <th>Risk Probability</th>
                    </tr>
                  </thead>
                  <tbody>
                    {riskResults.map((r, i) => (
                      <tr key={i}>
                        <td>{r.student_id}</td>
                        <td><span className={riskColorMap[r.risk_level] || 'badge-info'}>{r.risk_level}</span></td>
                        <td>{(r.confidence * 100).toFixed(1)}%</td>
                        <td>
                          <div className="flex gap-2 text-xs">
                            {Object.entries(r.risk_probability || {}).map(([k, v]) => (
                              <span key={k}>{k}: {(v * 100).toFixed(0)}%</span>
                            ))}
                          </div>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          )}
        </div>
      )}

      {/* Enrollment Forecast Tab */}
      {activeTab === 'enrollment' && (
        <div className="space-y-4">
          <div className="flex items-center gap-4">
            <button onClick={predictEnrollment} disabled={loading} className="btn-primary">
              {loading ? 'Forecasting...' : 'Run Enrollment Forecast'}
            </button>
            <p className="text-sm text-gray-500">Predicts future enrollment trends</p>
          </div>

          {enrollmentResults.length > 0 && (
            <div className="card">
              <div className="card-header">
                <h3 className="font-semibold">Predicted Enrollment</h3>
              </div>
              <div className="card-body">
                <div className="h-72">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={enrollmentResults}>
                      <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
                      <XAxis dataKey="course_code" fontSize={10} />
                      <YAxis fontSize={12} />
                      <Tooltip />
                      <Bar dataKey="predicted_enrollment" fill="#667eea" radius={[4, 4, 0, 0]} />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              </div>
            </div>
          )}
        </div>
      )}

      {/* GenAI Tab */}
      {activeTab === 'genai' && (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <div className="card">
            <div className="card-header">
              <h3 className="font-semibold">AI Report Card Summary</h3>
            </div>
            <div className="card-body space-y-4">
              <p className="text-sm text-gray-500">Generate AI-powered report card summaries for students</p>
              <button onClick={() => generateReportCard(1)} disabled={loading} className="btn-primary">
                Generate Report Card
              </button>
              {reportCard && (
                <div className="bg-gray-50 rounded-lg p-4 text-sm text-gray-700 whitespace-pre-wrap">
                  {reportCard}
                </div>
              )}
            </div>
          </div>

          <div className="card">
            <div className="card-header">
              <h3 className="font-semibold">AI Study Recommendations</h3>
            </div>
            <div className="card-body space-y-4">
              <p className="text-sm text-gray-500">Generate personalized study recommendations</p>
              <button onClick={() => generateStudyRecs(1)} disabled={loading} className="btn-primary">
                Generate Recommendations
              </button>
              {studyRecs && (
                <div className="bg-gray-50 rounded-lg p-4 text-sm text-gray-700 whitespace-pre-wrap">
                  {studyRecs}
                </div>
              )}
            </div>
          </div>
        </div>
      )}

      {/* Training Tab */}
      {activeTab === 'training' && isAdmin && (
        <div className="space-y-6">
          <div className="card">
            <div className="card-header">
              <h3 className="font-semibold">Train ML Models</h3>
            </div>
            <div className="card-body space-y-4">
              <p className="text-sm text-gray-500">
                Train prediction models using current student and enrollment data.
                This process uses Random Forest (performance) and Gradient Boosting (enrollment).
              </p>
              <button onClick={trainModels} disabled={trainLoading} className="btn-primary">
                {trainLoading ? 'Training...' : 'Train All Models'}
              </button>
            </div>
          </div>

          {featureImportance.length > 0 && (
            <div className="card">
              <div className="card-header">
                <h3 className="font-semibold">Feature Importance (Performance Model)</h3>
              </div>
              <div className="card-body">
                <div className="h-64">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={featureImportance} layout="vertical">
                      <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
                      <XAxis type="number" fontSize={12} />
                      <YAxis type="category" dataKey="feature" fontSize={11} width={140} />
                      <Tooltip />
                      <Bar dataKey="importance" fill="#764ba2" radius={[0, 4, 4, 0]} />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  )
}
