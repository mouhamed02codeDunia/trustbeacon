from django.urls import path
from . import views

urlpatterns = [
    path('dashboard/', views.dashboard, name='dashboard'),
    path('space/new/', views.space_create, name='space_create'),
    path('space/<slug:slug>/', views.space_detail, name='space_detail'),
    path('space/<slug:slug>/qrcode.png', views.qr_code_image, name='qr_code_image'),
    path('space/<slug:slug>/qrcode-affiche.png', views.qr_code_poster, name='qr_code_poster'),
    path('space/<slug:slug>/badge.png', views.badge_image, name='badge_image'),
    path('space/<slug:slug>/delete/', views.space_delete, name='space_delete'),
    path('testimonial/<int:testimonial_id>/toggle/', views.toggle_approval, name='toggle_approval'),
    path('testimonial/<int:testimonial_id>/delete/', views.delete_testimonial, name='delete_testimonial'),
    
    # Public views
    path('share/<slug:slug>/', views.submit_testimonial, name='submit_testimonial'),
    path('widget/<slug:slug>/', views.widget_embed, name='widget_embed'),
    path('badge/<slug:slug>/', views.badge_embed, name='badge_embed'),
]
