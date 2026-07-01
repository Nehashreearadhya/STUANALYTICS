import api from './client'

// ── Auth ──────────────────────────────────────────────────────────────────
export const authAPI = {
  login: (credentials) => api.post('/api/auth/login/', credentials),
  register: (data) => api.post('/api/auth/register/', data),
  refreshToken: (refresh) => api.post('/api/auth/refresh/', { refresh }),
  logout: (refresh) => api.post('/api/auth/logout/', { refresh }),
  changePassword: (data) => api.post('/api/auth/users/change-password/', data),
  passwordReset: (email) => api.post('/api/auth/password-reset/', { email }),
  passwordResetConfirm: (data) => api.post('/api/auth/password-reset/confirm/', data),
  getMe: () => api.get('/api/auth/users/me/'),
}

// ── Profiles ──────────────────────────────────────────────────────────────
export const profileAPI = {
  getStudentProfile: (id) => api.get(`/api/profiles/students/${id}/`),
  getMyStudentProfile: () => api.get('/api/profiles/students/me/'),
  updateStudentProfile: (id, data) => api.patch(`/api/profiles/students/${id}/`, data),
  getTeacherProfile: (id) => api.get(`/api/profiles/teachers/${id}/`),
  getMyTeacherProfile: () => api.get('/api/profiles/teachers/me/'),
  updateTeacherProfile: (id, data) => api.patch(`/api/profiles/teachers/${id}/`, data),
  getAdminProfile: (id) => api.get(`/api/profiles/admins/${id}/`),
  listStudents: (params) => api.get('/api/profiles/students/', { params }),
  listTeachers: (params) => api.get('/api/profiles/teachers/', { params }),
}

// ── Courses ───────────────────────────────────────────────────────────────
export const courseAPI = {
  list: (params) => api.get('/api/courses/', { params }),
  get: (id) => api.get(`/api/courses/${id}/`),
  create: (data) => api.post('/api/courses/', data),
  update: (id, data) => api.patch(`/api/courses/${id}/`, data),
  delete: (id) => api.delete(`/api/courses/${id}/`),
  getStudents: (id) => api.get(`/api/courses/${id}/students/`),
  getGrades: (id) => api.get(`/api/courses/${id}/grades/`),
  // Enrollments
  listEnrollments: (params) => api.get('/api/courses/enrollments/', { params }),
  createEnrollment: (data) => api.post('/api/courses/enrollments/', data),
  dropEnrollment: (id) => api.post(`/api/courses/enrollments/${id}/drop/`),
  // Grades
  listGrades: (params) => api.get('/api/courses/grades/', { params }),
  createGrade: (data) => api.post('/api/courses/grades/', data),
  getMyGrades: () => api.get('/api/courses/grades/my-grades/'),
  // Attendance
  listAttendance: (params) => api.get('/api/courses/attendance/', { params }),
  createAttendance: (data) => api.post('/api/courses/attendance/', data),
  bulkAttendance: (data) => api.post('/api/courses/attendance/bulk/', data),
  getMyAttendance: () => api.get('/api/courses/attendance/my-attendance/'),
}

// ── Analytics ─────────────────────────────────────────────────────────────
export const analyticsAPI = {
  getPlatformStats: () => api.get('/api/analytics/platform-stats/'),
  getGradeDistribution: (courseId) => api.get('/api/analytics/grade-distribution/', { params: { course_id: courseId } }),
  getAttendanceSummary: (courseId) => api.get('/api/analytics/attendance-summary/', { params: { course_id: courseId } }),
  listDashboards: () => api.get('/api/analytics/dashboards/'),
  getDashboardEmbed: (id) => api.get(`/api/analytics/dashboards/${id}/embed/`),
  trackEvent: (data) => api.post('/api/analytics/events/', data),
  listEvents: (params) => api.get('/api/analytics/events/', { params }),
}

// ── Notifications ─────────────────────────────────────────────────────────
export const notificationAPI = {
  list: (params) => api.get('/api/notifications/', { params }),
  getUnread: () => api.get('/api/notifications/unread/'),
  markRead: (id) => api.post(`/api/notifications/${id}/mark-read/`),
  markAllRead: () => api.post('/api/notifications/mark-all-read/'),
  create: (data) => api.post('/api/notifications/', data),
  bulkCreate: (data) => api.post('/api/notifications/bulk/', data),
}

// ── AI/ML ─────────────────────────────────────────────────────────────────
export const aiAPI = {
  predictRisk: (data) => api.post('/api/ai/predict/risk/', data),
  predictEnrollment: (data) => api.post('/api/ai/predict/enrollment/', data),
  trainModel: (data) => api.post('/api/ai/train/', data),
  getFeatureImportance: () => api.get('/api/ai/feature-importance/'),
}

// ── GenAI ─────────────────────────────────────────────────────────────────
export const genaiAPI = {
  generateReportCard: (data) => api.post('/api/genai/report-card/', data),
  generateStudyRecommendations: (data) => api.post('/api/genai/study-recommendations/', data),
  genericGenerate: (data) => api.post('/api/genai/generate/', data),
}

// ── Feedback ──────────────────────────────────────────────────────────────
export const feedbackAPI = {
  list: (params) => api.get('/api/feedback/', { params }),
  create: (data) => api.post('/api/feedback/', data),
  getTeacherSummary: (teacherId) => api.get('/api/feedback/teacher-summary/', { params: { teacher_id: teacherId } }),
  getCourseSummary: (courseId) => api.get('/api/feedback/course-summary/', { params: { course_id: courseId } }),
  // Surveys
  listSurveys: (params) => api.get('/api/feedback/surveys/', { params }),
  getSurvey: (id) => api.get(`/api/feedback/surveys/${id}/`),
  createSurvey: (data) => api.post('/api/feedback/surveys/', data),
  submitSurvey: (id, data) => api.post(`/api/feedback/surveys/${id}/submit/`, data),
  getSurveyResults: (id) => api.get(`/api/feedback/surveys/${id}/results/`),
}
