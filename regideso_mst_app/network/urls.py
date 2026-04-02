from django.urls import path
from . import views

app_name = 'network'

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('graph/', views.graph_view, name='graph'),
    path('nodes/', views.node_list, name='node_list'),
    path('edges/', views.edge_list, name='edge_list'),
    path('simulations/', views.simulation_list, name='simulation_list'),
    path('simulations/<int:pk>/', views.simulation_detail, name='simulation_detail'),
    path('seed-demo/', views.seed_demo, name='seed_demo'),
]
