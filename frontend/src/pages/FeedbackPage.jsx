import { useState, useEffect } from 'react'
import { feedbackAPI, courseAPI } from '../api/endpoints'
import { useAuth } from '../context/AuthContext'
import DataTable from '../components/DataTable'
import toast from 'react-hot-toast'
import {
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip,
  ResponsiveContainer, PieChart, Pie, Cell, Legend,
} from 'recharts'

export default function FeedbackPage() {
  const { user, isStudent, isTeacher, isAdmin } = useAuth()
  const [activeTab, setActiveTab] = useState('list')
  const [feedback, setFeedback] = useState([])
  const [surveys, setSurveys] = useState([])
  const [courses, setCourses] = useState([])
  const [summary, setSummary] = useState(null)
  const [courseSummary, setCourseSummary] = useState(null)
  const [loading, setLoading] = useState(true)

  // Survey state
  const [selectedSurvey, setSelectedSurvey] = useState(null)
  const [surveyAnswers, setSurveyAnswers] = useState({})
  const [surveyResults, setSurveyResults] = useState({})
  const [submitting, setSubmitting] = useState(false)

  // Feedback form
  const [form, setForm] = useState({
    course: '', teacher: '', rating: 5, comment: '', is_anonymous: false,
  })

  useEffect(() => {
    const fetchData = async () => {
      try {
        const [fbRes, survRes, courseRes] = await Promise.all([
          feedbackAPI.list(),
          feedbackAPI.listSurveys(),
          courseAPI.list({ page_size: 100 }),
        ])
        setFeedback(fbRes.data?.data?.results || fbRes.data?.data || [])
        setSurveys(survRes.data?.data?.results || survRes.data?.data || [])
        setCourses(courseRes.data?.data?.results || courseRes.data?.data || [])
      } catch {
        toast.error('Failed to load feedback data')
      } finally {
        setLoading(false)
      }
    }
    fetchData()
  }, [])

  // Load summary when switching to summary tab
  useEffect(() => {
    const loadSummary = async () => {
      if (activeTab !== 'summary') return
      try {
        const teacherId = isAdmin ? undefined : user?.id
        const res = await feedbackAPI.getTeacherSummary(teacherId)
        setSummary(res.data?.data || null)
      } catch {
        // summary may fail if no data, that's ok
      }
    }
    loadSummary()
  }, [activeTab, user, isAdmin])

  const handleCourseChange = (courseId) => {
    const selectedCourse = courses.find((c) => String(c.id) === String(courseId))
    setForm({
      ...form,
      course: courseId,
      teacher: selectedCourse?.teacher || '',
    })
  }

  const submitFeedback = async (e) => {
    e.preventDefault()
    if (!form.teacher) {
      toast.error('Please select a course that has an assigned teacher')
      return
    }
    try {
      await feedbackAPI.create(form)
      toast.success('Feedback submitted successfully')
      setActiveTab('list')
      setForm({ course: '', teacher: '', rating: 5, comment: '', is_anonymous: false })
      // Refresh feedback list
      const fbRes = await feedbackAPI.list()
      setFeedback(fbRes.data?.data?.results || fbRes.data?.data || [])
    } catch (err) {
      toast.error(err.response?.data?.error?.message || err.response?.data?.non_field_errors?.[0] || 'Failed to submit feedback')
    }
  }

  const loadCourseSummary = async (courseId) => {
    if (!courseId) {
      setCourseSummary(null)
      return
    }
    try {
      const res = await feedbackAPI.getCourseSummary(courseId)
      setCourseSummary(res.data?.data || null)
    } catch {
      setCourseSummary(null)
    }
  }

  // Survey handlers
  const openSurvey = async (survey) => {
    setSelectedSurvey(survey)
    setSurveyAnswers({})
    // Try loading results (for teachers/admins)
    try {
      const res = await feedbackAPI.getSurveyResults(survey.id)
      setSurveyResults(res.data?.data || {})
    } catch {
      setSurveyResults({})
    }
  }

  const submitSurvey = async () => {
    const answers = Object.entries(surveyAnswers).map(([questionId, answer]) => ({
      question_id: Number(questionId),
      ...answer,
    }))
    if (answers.length === 0) {
      toast.error('Please answer at least one question')
      return
    }
    setSubmitting(true)
    try {
      await feedbackAPI.submitSurvey(selectedSurvey.id, { answers })
      toast.success('Survey response submitted')
      setSelectedSurvey(null)
      setSurveyAnswers({})
      // Refresh results
      const res = await feedbackAPI.getSurveyResults(selectedSurvey.id)
      setSurveyResults(res.data?.data || {})
    } catch (err) {
      toast.error(err.response?.data?.error?.message || err.response?.data?.message || 'Failed to submit survey')
    } finally {
      setSubmitting(false)
    }
  }

  const sentimentColors = {
    positive: 'badge-success',
    neutral: 'badge-info',
    negative: 'badge-danger',
  }

  const PIE_COLORS = ['#22c55e', '#f59e0b', '#ef4444']

  const columns = [
    { key: 'id', label: 'ID' },
    { key: 'course_title', label: 'Course' },
    { key: 'teacher_name', label: 'Teacher' },
    {
      key: 'rating', label: 'Rating',
      render: (val) => (
        <div className="flex items-center gap-1">
          {[1, 2, 3, 4, 5].map((star) => (
            <svg
              key={star}
              className={`w-4 h-4 ${star <= val ? 'text-yellow-400' : 'text-gray-300'}`}
              fill="currentColor"
              viewBox="0 0 20 20"
            >
              <path d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.07 3.292a1 1 0 00.95.69h3.462c.969 0 1.371 1.24.588 1.81l-2.8 2.034a1 1 0 00-.364 1.118l1.07 3.292c.3.921-.755 1.688-1.54 1.118l-2.8-2.034a1 1 0 00-1.175 0l-2.8 2.034c-.784.57-1.838-.197-1.539-1.118l1.07-3.292a1 1 0 00-.364-1.118L2.98 8.72c-.783-.57-.38-1.81.588-1.81h3.461a1 1 0 00.951-.69l1.07-3.292z" />
            </svg>
          ))}
        </div>
      ),
    },
    { key: 'comment', label: 'Comment' },
    {
      key: 'sentiment', label: 'Sentiment',
      render: (val) => val ? <span className={`badge ${sentimentColors[val] || 'badge-info'}`}>{val}</span> : '-',
    },
  ]

  const tabs = [
    { id: 'list', label: 'Feedback' },
    ...(isStudent ? [{ id: 'submit', label: 'Submit Feedback' }] : []),
    ...(isTeacher || isAdmin ? [{ id: 'summary', label: 'Summary & Analytics' }] : []),
    { id: 'surveys', label: 'Surveys' },
  ]

  // Build pie chart data from summary
  const sentimentPieData = summary
    ? [
        { name: 'Positive', value: summary.positive_count || 0 },
        { name: 'Neutral', value: summary.neutral_count || 0 },
        { name: 'Negative', value: summary.negative_count || 0 },
      ].filter((d) => d.value > 0)
    : []

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Feedback & Ratings</h1>
        <p className="mt-1 text-gray-500">Course evaluations and survey responses</p>
      </div>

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

      {/* Feedback List */}
      {activeTab === 'list' && (
        <DataTable columns={columns} data={feedback} loading={loading} />
      )}

      {/* Submit Feedback */}
      {activeTab === 'submit' && (
        <div className="max-w-lg">
          <div className="card card-body">
            <h3 className="text-lg font-semibold mb-4">Submit Course Feedback</h3>
            <form onSubmit={submitFeedback} className="space-y-4">
              <div>
                <label className="label">Course</label>
                <select
                  value={form.course}
                  onChange={(e) => handleCourseChange(e.target.value)}
                  required
                  className="input-field"
                >
                  <option value="">Select a course</option>
                  {courses.map((c) => (
                    <option key={c.id} value={c.id}>{c.code} - {c.title}</option>
                  ))}
                </select>
              </div>

              {form.teacher && (
                <div>
                  <label className="label">Teacher</label>
                  <input
                    type="text"
                    readOnly
                    value={courses.find((c) => String(c.id) === String(form.course))?.teacher_name || 'Unassigned'}
                    className="input-field bg-gray-50 cursor-not-allowed"
                  />
                </div>
              )}

              <div>
                <label className="label">Rating</label>
                <div className="flex items-center gap-2">
                  {[1, 2, 3, 4, 5].map((star) => (
                    <button
                      key={star}
                      type="button"
                      onClick={() => setForm({ ...form, rating: star })}
                      className="focus:outline-none"
                    >
                      <svg
                        className={`w-8 h-8 ${star <= form.rating ? 'text-yellow-400' : 'text-gray-300'}`}
                        fill="currentColor"
                        viewBox="0 0 20 20"
                      >
                        <path d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.07 3.292a1 1 0 00.95.69h3.462c.969 0 1.371 1.24.588 1.81l-2.8 2.034a1 1 0 00-.364 1.118l1.07 3.292c.3.921-.755 1.688-1.54 1.118l-2.8-2.034a1 1 0 00-1.175 0l-2.8 2.034c-.784.57-1.838-.197-1.539-1.118l1.07-3.292a1 1 0 00-.364-1.118L2.98 8.72c-.783-.57-.38-1.81.588-1.81h3.461a1 1 0 00.951-.69l1.07-3.292z" />
                      </svg>
                    </button>
                  ))}
                  <span className="text-sm text-gray-500">{form.rating}/5</span>
                </div>
              </div>

              <div>
                <label className="label">Comment</label>
                <textarea
                  value={form.comment}
                  onChange={(e) => setForm({ ...form, comment: e.target.value })}
                  className="input-field"
                  rows={4}
                  placeholder="Share your thoughts about this course..."
                />
              </div>

              <label className="flex items-center gap-2 text-sm text-gray-600">
                <input
                  type="checkbox"
                  checked={form.is_anonymous}
                  onChange={(e) => setForm({ ...form, is_anonymous: e.target.checked })}
                  className="rounded border-gray-300 text-primary-600"
                />
                Submit anonymously
              </label>

              <button type="submit" className="btn-primary w-full">Submit Feedback</button>
            </form>
          </div>
        </div>
      )}

      {/* Summary & Analytics */}
      {activeTab === 'summary' && (
        <div className="space-y-6">
          {/* Teacher Summary Stats */}
          <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
            <div className="card card-body text-center">
              <p className="text-3xl font-bold text-primary-600">
                {summary?.avg_rating ? Number(summary.avg_rating).toFixed(1) : '-'}
              </p>
              <p className="text-sm text-gray-500 mt-1">Average Rating</p>
            </div>
            <div className="card card-body text-center">
              <p className="text-3xl font-bold text-gray-900">
                {summary?.total_reviews ?? 0}
              </p>
              <p className="text-sm text-gray-500 mt-1">Total Reviews</p>
            </div>
            <div className="card card-body text-center">
              <p className="text-3xl font-bold text-green-600">
                {summary?.positive_count ?? 0}
              </p>
              <p className="text-sm text-gray-500 mt-1">Positive</p>
            </div>
            <div className="card card-body text-center">
              <p className="text-3xl font-bold text-red-600">
                {summary?.negative_count ?? 0}
              </p>
              <p className="text-sm text-gray-500 mt-1">Negative</p>
            </div>
          </div>

          {/* Sentiment Distribution */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div className="card card-body">
              <h3 className="text-sm font-semibold text-gray-700 mb-4">Sentiment Distribution</h3>
              {sentimentPieData.length > 0 ? (
                <ResponsiveContainer width="100%" height={250}>
                  <PieChart>
                    <Pie
                      data={sentimentPieData}
                      cx="50%"
                      cy="50%"
                      outerRadius={80}
                      dataKey="value"
                      label={({ name, value }) => `${name}: ${value}`}
                    >
                      {sentimentPieData.map((_, index) => (
                        <Cell key={index} fill={PIE_COLORS[index % PIE_COLORS.length]} />
                      ))}
                    </Pie>
                    <Tooltip />
                    <Legend />
                  </PieChart>
                </ResponsiveContainer>
              ) : (
                <p className="text-gray-400 text-center py-12">No feedback data yet</p>
              )}
            </div>

            <div className="card card-body">
              <h3 className="text-sm font-semibold text-gray-700 mb-4">Rating Breakdown</h3>
              {sentimentPieData.length > 0 ? (
                <ResponsiveContainer width="100%" height={250}>
                  <BarChart data={sentimentPieData}>
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis dataKey="name" />
                    <YAxis allowDecimals={false} />
                    <Tooltip />
                    <Bar dataKey="value" fill="#6366f1" radius={[4, 4, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              ) : (
                <p className="text-gray-400 text-center py-12">No feedback data yet</p>
              )}
            </div>
          </div>

          {/* Course-specific Summary (Admin only) */}
          {isAdmin && (
            <div className="card card-body">
              <h3 className="text-sm font-semibold text-gray-700 mb-4">Course Feedback Summary</h3>
              <div className="flex gap-4 items-start">
                <select
                  className="input-field max-w-xs"
                  onChange={(e) => loadCourseSummary(e.target.value)}
                  defaultValue=""
                >
                  <option value="">Select a course</option>
                  {courses.map((c) => (
                    <option key={c.id} value={c.id}>{c.code} - {c.title}</option>
                  ))}
                </select>
                {courseSummary && (
                  <div className="flex gap-6 text-sm">
                    <span><strong>Avg Rating:</strong> {courseSummary.avg_rating ? Number(courseSummary.avg_rating).toFixed(1) : '-'}/5</span>
                    <span><strong>Reviews:</strong> {courseSummary.total_reviews ?? 0}</span>
                    <span className="text-green-600"><strong>Positive:</strong> {courseSummary.positive_count ?? 0}</span>
                    <span className="text-yellow-600"><strong>Neutral:</strong> {courseSummary.neutral_count ?? 0}</span>
                    <span className="text-red-600"><strong>Negative:</strong> {courseSummary.negative_count ?? 0}</span>
                  </div>
                )}
              </div>
            </div>
          )}
        </div>
      )}

      {/* Surveys */}
      {activeTab === 'surveys' && !selectedSurvey && (
        <div className="space-y-4">
          {surveys.length === 0 ? (
            <div className="card card-body text-center py-12">
              <p className="text-gray-500">No active surveys</p>
            </div>
          ) : (
            surveys.map((survey) => (
              <div key={survey.id} className="card card-body">
                <div className="flex items-start justify-between">
                  <div className="flex-1">
                    <h3 className="font-semibold text-gray-900">{survey.title}</h3>
                    <p className="text-sm text-gray-500 mt-1">{survey.description}</p>
                    {survey.end_date && (
                      <p className="text-xs text-gray-400 mt-2">
                        Ends: {new Date(survey.end_date).toLocaleDateString()}
                      </p>
                    )}
                    {survey.questions && (
                      <p className="text-xs text-gray-400 mt-1">
                        {survey.questions.length} question{survey.questions.length !== 1 ? 's' : ''}
                        {survey.response_count ? ` · ${survey.response_count} response${survey.response_count !== 1 ? 's' : ''}` : ''}
                      </p>
                    )}
                  </div>
                  <div className="flex items-center gap-2">
                    <span className={`badge ${survey.is_active ? 'badge-success' : 'badge-info'}`}>
                      {survey.is_active ? 'Active' : 'Closed'}
                    </span>
                    <button
                      className="btn-secondary text-sm"
                      onClick={() => openSurvey(survey)}
                    >
                      {isStudent && survey.is_active ? 'Take Survey' : 'View Results'}
                    </button>
                  </div>
                </div>
              </div>
            ))
          )}
        </div>
      )}

      {/* Survey Detail: Questions / Submit / Results */}
      {activeTab === 'surveys' && selectedSurvey && (
        <div className="space-y-6">
          <div className="flex items-center gap-3">
            <button
              className="text-sm text-primary-600 hover:underline"
              onClick={() => setSelectedSurvey(null)}
            >
              &larr; Back to surveys
            </button>
          </div>

          <div className="card card-body">
            <div className="flex items-center justify-between mb-4">
              <div>
                <h3 className="text-lg font-semibold text-gray-900">{selectedSurvey.title}</h3>
                <p className="text-sm text-gray-500 mt-1">{selectedSurvey.description}</p>
              </div>
              <span className={`badge ${selectedSurvey.is_active ? 'badge-success' : 'badge-info'}`}>
                {selectedSurvey.is_active ? 'Active' : 'Closed'}
              </span>
            </div>

            {/* Questions */}
            {selectedSurvey.questions && selectedSurvey.questions.length > 0 ? (
              <div className="space-y-6 mt-4">
                {selectedSurvey.questions.map((q, idx) => (
                  <div key={q.id} className="border-b border-gray-100 pb-4">
                    <p className="text-sm font-medium text-gray-800 mb-2">
                      {idx + 1}. {q.question_text}
                      {q.is_required && <span className="text-red-500 ml-1">*</span>}
                    </p>

                    {q.question_type === 'text' && (
                      <textarea
                        className="input-field"
                        rows={3}
                        placeholder="Your answer..."
                        value={surveyAnswers[q.id]?.text_answer || ''}
                        onChange={(e) => setSurveyAnswers({
                          ...surveyAnswers,
                          [q.id]: { ...surveyAnswers[q.id], text_answer: e.target.value },
                        })}
                      />
                    )}

                    {q.question_type === 'rating' && (
                      <div className="flex items-center gap-2">
                        {[1, 2, 3, 4, 5].map((star) => (
                          <button
                            key={star}
                            type="button"
                            onClick={() => setSurveyAnswers({
                              ...surveyAnswers,
                              [q.id]: { ...surveyAnswers[q.id], rating_answer: star },
                            })}
                            className="focus:outline-none"
                          >
                            <svg
                              className={`w-7 h-7 ${
                                star <= (surveyAnswers[q.id]?.rating_answer || 0)
                                  ? 'text-yellow-400'
                                  : 'text-gray-300'
                              }`}
                              fill="currentColor"
                              viewBox="0 0 20 20"
                            >
                              <path d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.07 3.292a1 1 0 00.95.69h3.462c.969 0 1.371 1.24.588 1.81l-2.8 2.034a1 1 0 00-.364 1.118l1.07 3.292c.3.921-.755 1.688-1.54 1.118l-2.8-2.034a1 1 0 00-1.175 0l-2.8 2.034c-.784.57-1.838-.197-1.539-1.118l1.07-3.292a1 1 0 00-.364-1.118L2.98 8.72c-.783-.57-.38-1.81.588-1.81h3.461a1 1 0 00.951-.69l1.07-3.292z" />
                            </svg>
                          </button>
                        ))}
                        <span className="text-sm text-gray-500 ml-2">
                          {surveyAnswers[q.id]?.rating_answer
                            ? `${surveyAnswers[q.id].rating_answer}/5`
                            : 'Not rated'}
                        </span>
                      </div>
                    )}

                    {q.question_type === 'multiple_choice' && q.choices && (
                      <div className="space-y-2">
                        {q.choices.map((choice) => (
                          <label key={choice} className="flex items-center gap-2 text-sm text-gray-700 cursor-pointer">
                            <input
                              type="radio"
                              name={`q-${q.id}`}
                              value={choice}
                              checked={surveyAnswers[q.id]?.choice_answer === choice}
                              onChange={() => setSurveyAnswers({
                                ...surveyAnswers,
                                [q.id]: { ...surveyAnswers[q.id], choice_answer: choice },
                              })}
                              className="text-primary-600"
                            />
                            {choice}
                          </label>
                        ))}
                      </div>
                    )}

                    {q.question_type === 'yes_no' && (
                      <div className="flex gap-4">
                        {[{ label: 'Yes', value: true }, { label: 'No', value: false }].map(({ label, value }) => (
                          <label key={label} className="flex items-center gap-2 text-sm text-gray-700 cursor-pointer">
                            <input
                              type="radio"
                              name={`q-${q.id}-yn`}
                              checked={surveyAnswers[q.id]?.boolean_answer === value}
                              onChange={() => setSurveyAnswers({
                                ...surveyAnswers,
                                [q.id]: { ...surveyAnswers[q.id], boolean_answer: value },
                              })}
                              className="text-primary-600"
                            />
                            {label}
                          </label>
                        ))}
                      </div>
                    )}
                  </div>
                ))}

                {/* Submit button for students */}
                {isStudent && selectedSurvey.is_active && (
                  <button
                    className="btn-primary"
                    onClick={submitSurvey}
                    disabled={submitting}
                  >
                    {submitting ? 'Submitting...' : 'Submit Survey Response'}
                  </button>
                )}
              </div>
            ) : (
              <p className="text-gray-400 text-center py-8">No questions in this survey</p>
            )}
          </div>

          {/* Survey Results (for teachers/admins) */}
          {(isTeacher || isAdmin) && surveyResults.questions && (
            <div className="card card-body">
              <h3 className="text-sm font-semibold text-gray-700 mb-4">
                Survey Results ({surveyResults.total_responses || 0} response{(surveyResults.total_responses || 0) !== 1 ? 's' : ''})
              </h3>
              <div className="space-y-4">
                {surveyResults.questions.map((qResult) => (
                  <div key={qResult.question_id} className="border-b border-gray-100 pb-3">
                    <p className="text-sm font-medium text-gray-800 mb-2">{qResult.question_text}</p>
                    <p className="text-xs text-gray-400 mb-1">{qResult.total_responses} response{qResult.total_responses !== 1 ? 's' : ''}</p>

                    {qResult.question_type === 'rating' && qResult.average_rating != null && (
                      <div className="flex items-center gap-2">
                        <div className="flex items-center gap-1">
                          {[1, 2, 3, 4, 5].map((star) => (
                            <svg
                              key={star}
                              className={`w-4 h-4 ${star <= Math.round(qResult.average_rating) ? 'text-yellow-400' : 'text-gray-300'}`}
                              fill="currentColor"
                              viewBox="0 0 20 20"
                            >
                              <path d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.07 3.292a1 1 0 00.95.69h3.462c.969 0 1.371 1.24.588 1.81l-2.8 2.034a1 1 0 00-.364 1.118l1.07 3.292c.3.921-.755 1.688-1.54 1.118l-2.8-2.034a1 1 0 00-1.175 0l-2.8 2.034c-.784.57-1.838-.197-1.539-1.118l1.07-3.292a1 1 0 00-.364-1.118L2.98 8.72c-.783-.57-.38-1.81.588-1.81h3.461a1 1 0 00.951-.69l1.07-3.292z" />
                            </svg>
                          ))}
                        </div>
                        <span className="text-sm text-gray-600">Avg: {qResult.average_rating}/5</span>
                      </div>
                    )}

                    {qResult.question_type === 'multiple_choice' && qResult.distribution && (
                      <div className="space-y-1">
                        {qResult.distribution.map((d) => (
                          <div key={d.choice_answer} className="flex items-center gap-2 text-sm">
                            <span className="w-24 text-gray-600 truncate">{d.choice_answer}</span>
                            <div className="flex-1 bg-gray-100 rounded-full h-4 overflow-hidden">
                              <div
                                className="bg-primary-500 h-full rounded-full"
                                style={{
                                  width: `${qResult.total_responses > 0 ? (d.count / qResult.total_responses) * 100 : 0}%`,
                                }}
                              />
                            </div>
                            <span className="text-gray-500 w-8 text-right">{d.count}</span>
                          </div>
                        ))}
                      </div>
                    )}

                    {qResult.question_type === 'yes_no' && (
                      <div className="flex gap-4 text-sm">
                        <span className="text-green-600">Yes: {qResult.yes_count || 0}</span>
                        <span className="text-red-600">No: {qResult.no_count || 0}</span>
                      </div>
                    )}
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  )
}
