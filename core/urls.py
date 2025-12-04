from django.urls import path
from . import views

urlpatterns = [
    # Dashboard & List
    path('', views.dashboard, name='dashboard'),
    path('students/', views.student_list, name='student_list'),
    path('students/<int:pk>/', views.student_detail, name='student_detail'),
    
    # CRUD Operations
    path('students/add/', views.student_create, name='student_create'),
    path('students/<int:pk>/edit/', views.student_update, name='student_update'),
    path('students/<int:pk>/delete/', views.student_delete, name='student_delete'),
    
    # Bulk Import
    path('students/import/', views.student_import, name='student_import'),
    
    # Fees & Renewals (This is the line fixing your error)
    path('renewals/', views.renewal_list, name='renewal_list'),
]