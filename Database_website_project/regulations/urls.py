from django.urls import path, include
from . import views
from django.contrib.auth import views as auth_views

urlpatterns = [
    path('', views.regulation_home, name='regulation_home'),
    path('list/', views.regulation_list, name='regulation_list'),
    path('add/', views.add_regulation, name='add_regulation'),
    path('detail/<int:id>/', views.regulation_detail, name='regulation_detail'),
    path('edit/<int:id>/', views.edit_regulation, name='edit_regulation'),
    path("delete/<int:id>/", views.delete_regulation, name="delete_regulation"),
    path("logs/<int:id>/", views.regulation_logs, name="regulation_logs"),
    path("audit-logs/", views.audit_logs, name="audit_logs"),
    
    path("accounts/", include("django.contrib.auth.urls")),
    
    path("regulations/export/csv/", views.export_regulations_csv, name="export_regulations_csv"),
    path("regulations/import/csv/", views.import_regulations_csv, name="import_regulations_csv"),
    path("calendar/events/", views.regulation_calendar_events, name="regulation_calendar_events"),
    path("calendar/", views.calendar_view, name="regulation_calendar"),
]