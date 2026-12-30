from django.urls import path

from . import views

app_name = 'users'

urlpatterns = [
    path('register/', views.register, name='register'),
    path('verify/', views.verify_sent, name='verify_sent'),
    path('verify/<uidb64>/<token>/', views.verify_email, name='verify_email'),
    path('email/<str:token>/', views.confirm_email_change, name='confirm_email_change'),
    path('login/', views.EmailLoginView.as_view(), name='login'),
    path('password/reset/', views.password_reset, name='password_reset'),
    path('password/reset/sent/', views.password_reset_sent, name='password_reset_sent'),
    path('password/reset/<uidb64>/<token>/', views.password_reset_confirm, name='password_reset_confirm'),
    path('login/link/', views.send_login_link, name='send_login_link'),
    path('login/link/sent/', views.login_link_sent, name='login_link_sent'),
    path('login/link/<str:token>/', views.link_login, name='link_login'),
    path('password/', views.password, name='password'),
    path('logout/', views.logout, name='logout'),
    path('account/', views.account, name='account'),
]
