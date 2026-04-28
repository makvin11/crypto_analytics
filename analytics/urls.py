from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('traders/', views.trader_list, name='trader_list'),
    path('traders/new/', views.trader_create, name='trader_create'),
    path('traders/<int:pk>/', views.trader_detail, name='trader_detail'),
    path('traders/<int:pk>/edit/', views.trader_edit, name='trader_edit'),
    path('traders/<int:pk>/delete/', views.trader_delete, name='trader_delete'),
]
