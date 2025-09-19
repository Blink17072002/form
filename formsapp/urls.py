from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),                              
    path('form/', views.submit_view, name='submit'),                
    path('success/<uuid:submission_id>/', views.submission_success, name='submission_success'),

   
    path('dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('dashboard/login/', views.dashboard_login, name='dashboard_login'),
    path('dashboard/logout/', views.dashboard_logout, name='dashboard_logout'),
    path('submission/<uuid:submission_id>/', views.submission_detail, name='submission_detail'),

    
    path('export/csv/', views.export_csv, name='export_csv'),
    path('submission/<uuid:submission_id>/update-status/', views.update_submission_status, name='update_status'),
    path('submission/<uuid:submission_id>/toggle-certification/', views.toggle_certification, name='toggle_certification'),


    path('api/submission/<uuid:submission_id>/status/', views.api_submission_status, name='api_status'),
]