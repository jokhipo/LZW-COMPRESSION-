from django.urls import path
from . import views

urlpatterns = [
    path('', views.upload_file, name='upload'),
    path('register/', views.register_user, name='register'),
    path('login/', views.login_user, name='login'),
    path('logout/', views.logout_user, name='logout'),
    path('download/<str:filename>/', views.download_compressed_file, name='download_compressed_file'),

]
