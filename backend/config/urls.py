from django.contrib import admin
from django.urls import path, include
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/auth/', include('accounts.urls')),
    path('api/profiles/', include('profiles.urls')),
    path('api/courses/', include('courses.urls')),
    path('api/analytics/', include('analytics.urls')),
    path('api/notifications/', include('notifications.urls')),
    path('api/ai/', include('ai_ml.urls')),
    path('api/genai/', include('genai.urls')),
    path('api/feedback/', include('feedback.urls')),
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),  # type: ignore[misc]
    path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
]
