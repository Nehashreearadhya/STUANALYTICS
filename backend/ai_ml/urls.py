from django.urls import path
from .views import (
    PredictStudentRiskView,
    PredictEnrollmentView,
    TrainModelView,
    FeatureImportanceView,
)

urlpatterns = [
    path('predict/risk/', PredictStudentRiskView.as_view(), name='predict-risk'),
    path('predict/enrollment/', PredictEnrollmentView.as_view(), name='predict-enrollment'),
    path('train/', TrainModelView.as_view(), name='train-model'),
    path('feature-importance/', FeatureImportanceView.as_view(), name='feature-importance'),
]
