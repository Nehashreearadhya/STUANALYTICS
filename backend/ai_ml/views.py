import random
from rest_framework import status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.generics import GenericAPIView

from .serializers import (
    StudentRiskPredictionSerializer,
    EnrollmentPredictionInputSerializer,
    ModelTrainingSerializer,
    RiskPredictionResultSerializer,
    EnrollmentPredictionResultSerializer,
    FeatureImportanceSerializer,
)
from .services import StudentPerformancePredictor, EnrollmentPredictor, AnalyticsDataService
from accounts.permissions import IsAdmin, IsTeacherOrAbove


def _mock_risk_predictions(student_data):
    """Generate mock risk prediction results when model is not trained."""
    results = []
    risk_levels = ['low', 'medium', 'high']
    for s in student_data:
        risk = random.choice(risk_levels)
        conf = round(random.uniform(0.70, 0.95), 2)
        results.append({
            'student_id': s['student_id'],
            'risk_level': risk,
            'confidence': conf,
            'risk_probability': {
                'low': round(random.uniform(0.05, 0.35), 2),
                'medium': round(random.uniform(0.20, 0.50), 2),
                'high': round(random.uniform(0.10, 0.40), 2),
            },
        })
    return results


def _mock_enrollment_predictions(enrollment_data, months_ahead):
    """Generate mock enrollment prediction results when model is not trained."""
    results = []
    for e in enrollment_data:
        base = e.get('enrollment_count', random.randint(20, 50))
        for m in range(1, months_ahead + 1):
            predicted = base + random.randint(-5, 10)
            results.append({
                'course_code': e['course_code'],
                'predicted_enrollment': max(predicted, 5),
                'month': (e.get('month', 1) + m - 1) % 12 + 1,
                'year': e.get('year', 2026),
            })
    return results


def _mock_feature_importance():
    """Return mock feature importance data."""
    features = [
        ('attendance_rate', 0.32),
        ('gpa', 0.25),
        ('assignment_completion', 0.18),
        ('quiz_average', 0.12),
        ('participation_score', 0.08),
        ('login_frequency', 0.05),
    ]
    return [{'feature': f, 'importance': round(v + random.uniform(-0.02, 0.02), 3)} for f, v in features]


class PredictStudentRiskView(GenericAPIView):
    """Predict which students are at risk of failing or dropping out."""
    permission_classes = [IsTeacherOrAbove]
    serializer_class = StudentRiskPredictionSerializer

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        student_data = AnalyticsDataService.get_student_features()
        student_ids = serializer.validated_data.get('student_ids')

        if student_ids:
            student_data = [s for s in student_data if s['student_id'] in student_ids]

        if not student_data:
            # Return mock data so frontend charts don't render empty
            mock_students = [{'student_id': i} for i in range(1, 6)]
            return Response({
                'success': True,
                'data': _mock_risk_predictions(mock_students),
                'mock': True,
            })

        predictor = StudentPerformancePredictor()

        try:
            predictor._load_model()
        except Exception:
            # Model not trained — return mock predictions
            return Response({
                'success': True,
                'data': _mock_risk_predictions(student_data),
                'mock': True,
                'message': 'Model not trained. Showing mock predictions.',
            })

        predictions = predictor.predict(student_data)

        results = []
        for data, pred in zip(student_data, predictions):
            results.append({
                'student_id': data['student_id'],
                'risk_level': pred['risk_level'],
                'confidence': pred['confidence'],
                'risk_probability': pred['risk_probability'],
            })

        return Response({'success': True, 'data': results})


class PredictEnrollmentView(GenericAPIView):
    """Predict future enrollment trends for courses."""
    permission_classes = [IsTeacherOrAbove]
    serializer_class = EnrollmentPredictionInputSerializer

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        enrollment_data = AnalyticsDataService.get_enrollment_features()
        course_codes = serializer.validated_data.get('course_codes')
        months_ahead = serializer.validated_data['months_ahead']

        if course_codes:
            enrollment_data = [e for e in enrollment_data if e['course_code'] in course_codes]

        if not enrollment_data:
            # Return mock data so frontend charts don't render empty
            mock_enrollment = [
                {'course_code': 'CS101', 'enrollment_count': 42, 'month': 1, 'year': 2026},
                {'course_code': 'DS201', 'enrollment_count': 38, 'month': 1, 'year': 2026},
                {'course_code': 'MAT102', 'enrollment_count': 35, 'month': 1, 'year': 2026},
                {'course_code': 'AI301', 'enrollment_count': 30, 'month': 1, 'year': 2026},
            ]
            return Response({
                'success': True,
                'data': _mock_enrollment_predictions(mock_enrollment, months_ahead),
                'mock': True,
            })

        predictor = EnrollmentPredictor()
        try:
            predictor._load_model()
        except Exception:
            # Model not trained — return mock predictions
            return Response({
                'success': True,
                'data': _mock_enrollment_predictions(enrollment_data, months_ahead),
                'mock': True,
                'message': 'Model not trained. Showing mock predictions.',
            })

        predictions = predictor.predict(enrollment_data)

        results = []
        for data, pred in zip(enrollment_data, predictions):
            results.append({
                'course_code': data['course_code'],
                'predicted_enrollment': pred,
                'month': data['month'],
                'year': data['year'],
            })

        return Response({'success': True, 'data': results})


class TrainModelView(GenericAPIView):
    """Trigger model training (admin only)."""
    permission_classes = [IsAdmin]
    serializer_class = ModelTrainingSerializer

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        model_type = serializer.validated_data['model_type']
        results = {}

        if model_type in ('performance', 'both'):
            student_data = AnalyticsDataService.get_student_features()
            if student_data:
                labels = []
                for s in student_data:
                    if s['attendance_rate'] < 60 or s['gpa'] < 2.0:
                        labels.append(2)
                    elif s['attendance_rate'] < 75 or s['gpa'] < 2.5:
                        labels.append(1)
                    else:
                        labels.append(0)

                predictor = StudentPerformancePredictor()
                accuracy = predictor.train(student_data, labels)
                results['performance_model_accuracy'] = accuracy
            else:
                results['performance_model'] = 'No data available for training.'

        if model_type in ('enrollment', 'both'):
            enrollment_data = AnalyticsDataService.get_enrollment_features()
            if enrollment_data:
                targets = [e['enrollment_count'] for e in enrollment_data]
                predictor = EnrollmentPredictor()
                mae = predictor.train(enrollment_data, targets)
                results['enrollment_model_mae'] = mae
            else:
                results['enrollment_model'] = 'No data available for training.'

        return Response({
            'success': True,
            'message': 'Model training completed.',
            'data': results,
        })


class FeatureImportanceView(GenericAPIView):
    """Get feature importance from the performance prediction model."""
    permission_classes = [IsTeacherOrAbove]
    serializer_class = FeatureImportanceSerializer

    def get(self, request):
        predictor = StudentPerformancePredictor()
        importance = predictor.get_feature_importance()

        if not importance:
            # Return mock feature importance so charts don't render empty
            return Response({
                'success': True,
                'data': _mock_feature_importance(),
                'mock': True,
                'message': 'Model not trained. Showing mock feature importance.',
            })

        sorted_importance = sorted(importance.items(), key=lambda x: x[1], reverse=True)
        data = [{'feature': k, 'importance': v} for k, v in sorted_importance]

        return Response({'success': True, 'data': data})
