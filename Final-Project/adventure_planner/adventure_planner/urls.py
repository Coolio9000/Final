"""
URL configuration for adventure planner project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/4.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""

from django.contrib import admin
from django.urls import path
from app1 import views

urlpatterns = [
    path("admin/", admin.site.urls),
    path('', views.home, name='home'),
    path('rules/', views.rules, name='rules'),
    path('about/', views.about, name='about'),
    path("login/", views.user_login, name="login"),
    path("join/", views.join, name="join"),
    path("logout/", views.user_logout, name="logout"),
    path("adventures/create/", views.create_adventure, name="create_adventure"),
    path("adventures/<int:adventure_id>/", views.adventure_detail, name="adventure_detail"),
    path("adventures/<int:adventure_id>/edit/", views.edit_adventure, name="edit_adventure"),
    path("adventures/<int:adventure_id>/delete/", views.delete_adventure, name="delete_adventure"),
    path("adventures/<int:adventure_id>/packing/", views.packing_list, name="packing_list"),
    path("adventures/<int:adventure_id>/packing/<int:item_id>/toggle/", views.toggle_packed, name="toggle_packed"),
    path("adventures/<int:adventure_id>/packing/<int:item_id>/delete/", views.delete_packing_item, name="delete_packing_item"),
    path("adventures/<int:adventure_id>/complete/", views.complete_adventure, name="complete_adventure"),
    path("explore/", views.explore, name="explore"),
    path("explore/<int:adventure_id>/", views.public_adventure_detail, name="public_adventure_detail"),
    path("adventures/<int:adventure_id>/log/", views.adventure_log, name="adventure_log"),
    path("adventures/<int:adventure_id>/packing/<int:item_id>/edit/", views.edit_packing_item, name="edit_packing_item"),
]
