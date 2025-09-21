from django.urls import path
from .views import resume_upload_view

app_name = 'resumechecker'

urlpatterns = [
    path('upload/', resume_upload_view, name='upload'),  # Important: name='upload'
]
