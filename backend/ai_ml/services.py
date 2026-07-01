import os
import logging
import pandas as pd
import numpy as np
from pathlib import Path
from datetime import datetime, timedelta
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier, GradientBoostingRegressor
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.metrics import accuracy_score, mean_absolute_error, classification_report
import joblib

from django.conf import settings

logger = logging.getLogger(__name__)

MODEL_DIR = Path(settings.BASE_DIR) / 'ai_ml' / 'trained_models'
MODEL_DIR.mkdir(parents=True, exist_ok=True)


class StudentPerformancePredictor:
    """Predict student performance and identify at-risk students."""

    def __init__(self):
        self.model = None
        self.scaler = None
        self.label_encoders = {}
        self.model_path = MODEL_DIR / 'performance_model.joblib'
        self.scaler_path = MODEL_DIR / 'performance_scaler.joblib'

    def prepare_features(self, student_data):
        """Prepare feature matrix from student data.

        Expected columns: attendance_rate, gpa, num_courses, avg_grade,
                          assignment_completion_rate, quiz_avg, participation_score,
                          days_inactive, total_resources_accessed
        """
        df = pd.DataFrame(student_data)

        feature_columns = [
            'attendance_rate', 'gpa', 'num_courses', 'avg_grade',
            'assignment_completion_rate', 'quiz_avg', 'participation_score',
            'days_inactive', 'total_resources_accessed',
        ]

        for col in feature_columns:
            if col not in df.columns:
                df[col] = 0.0

        features = df[feature_columns].fillna(0)

        if self.scaler is None:
            self.scaler = StandardScaler()
            features_scaled = self.scaler.fit_transform(features)
        else:
            features_scaled = self.scaler.transform(features)

        return features_scaled, feature_columns

    def train(self, student_data, labels):
        """Train the performance prediction model.

        Args:
            student_data: List of dicts with student feature data.
            labels: List of risk labels (0=safe, 1=at_risk, 2=high_risk).
        """
        features, feature_names = self.prepare_features(student_data)
        labels = np.array(labels)

        X_train, X_test, y_train, y_test = train_test_split(
            features, labels, test_size=0.2, random_state=42, stratify=labels,
        )

        self.model = RandomForestClassifier(
            n_estimators=100,
            max_depth=10,
            random_state=42,
            class_weight='balanced',
        )
        self.model.fit(X_train, y_train)

        y_pred = self.model.predict(X_test)
        accuracy = accuracy_score(y_test, y_pred)

        logger.info(f"Performance model trained. Accuracy: {accuracy:.4f}")
        logger.info(f"\n{classification_report(y_test, y_pred, zero_division=0)}")

        self._save_model()
        return accuracy

    def predict(self, student_data):
        """Predict risk level for students.

        Returns:
            List of dicts with prediction results.
        """
        if self.model is None:
            self._load_model()

        assert self.model is not None, "Performance model is not trained or could not be loaded."
        model = self.model

        features, feature_names = self.prepare_features(student_data)
        predictions = model.predict(features)
        probabilities = model.predict_proba(features)

        risk_labels = {0: 'safe', 1: 'at_risk', 2: 'high_risk'}

        results = []
        for i, (pred, probs) in enumerate(zip(predictions, probabilities)):
            results.append({
                'risk_level': risk_labels.get(pred, 'unknown'),
                'confidence': float(max(probs)),
                'risk_probability': {risk_labels.get(j, f'class_{j}'): float(p) for j, p in enumerate(probs)},
            })

        return results

    def get_feature_importance(self):
        """Return feature importance from the trained model."""
        if self.model is None:
            self._load_model()

        if self.model is None:
            return {}

        importance = self.model.feature_importances_
        feature_names = [
            'attendance_rate', 'gpa', 'num_courses', 'avg_grade',
            'assignment_completion_rate', 'quiz_avg', 'participation_score',
            'days_inactive', 'total_resources_accessed',
        ]
        return dict(zip(feature_names, importance.tolist()))

    def _save_model(self):
        """Persist trained model and scaler to disk."""
        if self.model:
            joblib.dump(self.model, self.model_path)
        if self.scaler:
            joblib.dump(self.scaler, self.scaler_path)
        logger.info("Model and scaler saved to disk.")

    def _load_model(self):
        """Load trained model and scaler from disk."""
        if self.model_path.exists():
            self.model = joblib.load(self.model_path)
            logger.info("Model loaded from disk.")
        if self.scaler_path.exists():
            self.scaler = joblib.load(self.scaler_path)
            logger.info("Scaler loaded from disk.")


class EnrollmentPredictor:
    """Forecast future course enrollment trends using Gradient Boosting."""

    def __init__(self):
        self.model = None
        self.scaler = None
        self.model_path = MODEL_DIR / 'enrollment_model.joblib'
        self.scaler_path = MODEL_DIR / 'enrollment_scaler.joblib'

    def prepare_features(self, enrollment_data):
        """Prepare feature matrix from historical enrollment data.

        Expected columns: month, year, course_code_encoded, prev_month_enrollment,
                          prev_year_same_month_enrollment, total_active_students, course_capacity
        """
        df = pd.DataFrame(enrollment_data)

        feature_columns = [
            'month', 'year', 'course_code_encoded', 'prev_month_enrollment',
            'prev_year_same_month_enrollment', 'total_active_students', 'course_capacity',
        ]

        for col in feature_columns:
            if col not in df.columns:
                df[col] = 0.0

        features = df[feature_columns].fillna(0)

        if self.scaler is None:
            self.scaler = StandardScaler()
            features_scaled = self.scaler.fit_transform(features)
        else:
            features_scaled = self.scaler.transform(features)

        return features_scaled, feature_columns

    def train(self, enrollment_data, target_enrollments):
        """Train the enrollment prediction model.

        Args:
            enrollment_data: List of dicts with historical enrollment features.
            target_enrollments: List of actual enrollment counts.
        """
        features, feature_names = self.prepare_features(enrollment_data)
        targets = np.array(target_enrollments)

        X_train, X_test, y_train, y_test = train_test_split(
            features, targets, test_size=0.2, random_state=42,
        )

        self.model = GradientBoostingRegressor(
            n_estimators=200,
            max_depth=5,
            learning_rate=0.1,
            random_state=42,
        )
        self.model.fit(X_train, y_train)

        y_pred = self.model.predict(X_test)
        mae = mean_absolute_error(y_test, y_pred)

        logger.info(f"Enrollment model trained. MAE: {mae:.4f}")

        self._save_model()
        return mae

    def predict(self, enrollment_data):
        """Predict future enrollment numbers.

        Returns:
            List of predicted enrollment counts.
        """
        if self.model is None:
            self._load_model()

        assert self.model is not None, "Enrollment model is not trained or could not be loaded."
        model = self.model

        features, feature_names = self.prepare_features(enrollment_data)
        predictions = model.predict(features)

        return [max(0, int(round(p))) for p in predictions]

    def _save_model(self):
        if self.model:
            joblib.dump(self.model, self.model_path)
        if self.scaler:
            joblib.dump(self.scaler, self.scaler_path)

    def _load_model(self):
        if self.model_path.exists():
            self.model = joblib.load(self.model_path)
        if self.scaler_path.exists():
            self.scaler = joblib.load(self.scaler_path)


class AnalyticsDataService:
    """Service to gather data from the Django ORM and format for ML models."""

    @staticmethod
    def get_student_features():
        """Gather student features for performance prediction from the DB."""
        from django.contrib.auth import get_user_model
        from django.db.models import Avg
        from profiles.models import StudentProfile
        from courses.models import Enrollment, Grade, Attendance

        User = get_user_model()
        students = User.objects.filter(role='student', is_active=True)
        student_data = []

        for student in students:
            try:
                profile = student.student_profile
                attendance_rate = float(profile.attendance_rate)
                gpa = float(profile.gpa) if profile.gpa else 0.0
            except StudentProfile.DoesNotExist:
                attendance_rate = 0.0
                gpa = 0.0

            num_courses = Enrollment.objects.filter(
                student=student, status='active'
            ).count()

            grades = Grade.objects.filter(student=student)
            avg_grade = grades.aggregate(avg=Avg('score'))['avg'] or 0.0

            # Count assignment grades
            assignment_count = grades.filter(grade_type='assignment').count()
            assignment_completion_rate = min(assignment_count / max(num_courses * 5, 1), 1.0) * 100

            quiz_avg = grades.filter(grade_type='quiz').aggregate(
                avg=Avg('score')
            )['avg'] or 0.0

            participation_score = grades.filter(grade_type='participation').aggregate(
                avg=Avg('score')
            )['avg'] or 0.0

            # Days inactive (simplified)
            last_activity = Attendance.objects.filter(student=student).order_by('-date').first()
            days_inactive = (datetime.now().date() - last_activity.date).days if last_activity else 999

            total_resources_accessed = 0  # Could track via AnalyticsEvent

            student_data.append({
                'student_id': student.id,
                'attendance_rate': attendance_rate,
                'gpa': gpa,
                'num_courses': num_courses,
                'avg_grade': float(avg_grade),
                'assignment_completion_rate': assignment_completion_rate,
                'quiz_avg': float(quiz_avg),
                'participation_score': float(participation_score),
                'days_inactive': days_inactive,
                'total_resources_accessed': total_resources_accessed,
            })

        return student_data

    @staticmethod
    def get_enrollment_features():
        """Gather historical enrollment data for prediction."""
        from courses.models import Enrollment, Course
        from django.db.models import Count
        from django.db.models import functions

        enrollment_data = []
        courses = Course.objects.all()

        for course in courses:
            monthly = (
                Enrollment.objects.filter(course=course)
                .annotate(month=functions.ExtractMonth('enrolled_at'))
                .annotate(year=functions.ExtractYear('enrolled_at'))
                .values('month', 'year')
                .annotate(count=Count('id'))
                .order_by('year', 'month')
            )

            for entry in monthly:
                enrollment_data.append({
                    'month': entry['month'],
                    'year': entry['year'],
                    'course_code': course.code,
                    'enrollment_count': entry['count'],
                    'course_capacity': course.max_students,
                })

        return enrollment_data
