from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('login/', views.login_view, name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('create/', views.create_change_request, name='create_change_request'),
    path('create-user/', views.create_user, name='create_user'),
    path('change/<int:pk>/', views.change_detail, name='change_detail'),
    path('change/<int:pk>/download/pdf/', views.download_change_pdf, name='download_change_pdf'),
    path('change/<int:pk>/download/docx/', views.download_change_docx, name='download_change_docx'),
    path('list/', views.change_list, name='change_list'),
    path('my-approvals/', views.my_approvals, name='my_approvals'),
    path('approve/<uuid:token>/', views.approve_change, name='approve_change'),
    path('approval-success/', views.approval_success, name='approval_success'),
    path("test-dashboard/", views.test_dashboard_view, name="test_dashboard"),
]
