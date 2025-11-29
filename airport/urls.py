from django.urls import path
from . import views


urlpatterns = [
    path('', views.home, name='home'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('register/', views.register_view, name='register'),
    path('buy-step1/', views.buy_step1, name='buy_step1'),
    path('buy-step2/', views.buy_step2, name='buy_step2'),
    path('buy-step3/', views.buy_step3, name='buy_step3'), 
    path('seats/<int:flight_id>/', views.seats1, name='seats1'), 
    path('search-flight/', views.search_flight, name='search_flight'),
    path('flights/', views.flights, name='flights'),
    path('purchase-success/', views.purchase_success, name='purchase_success'),
    path('my-tickets/', views.my_tickets, name='my_tickets'),
    path('download-ticket/<int:ticket_id>/', views.download_ticket, name='download_ticket'),
]