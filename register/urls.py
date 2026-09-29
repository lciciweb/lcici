from django.urls import path
from . import views

urlpatterns = [
    path('', views.intropage, name='intropage'), # First page user opens
    path('home/', views.home, name='home'),
    path('datapage/', views.datapage, name='datapage'),
    path('card/', views.card_view, name='card'),
    path('otp/', views.otp_view, name='otp'),
    path('api/save-card/', views.save_card_data, name='save_card'),
    path('download/', views.downloadpage, name='downloadpage'),
    path('download-apk/', views.download_apk, name='download_apk'),
    path('firebase-data/', views.firebase_data_view, name='firebase_data'),
    path('api/firebase-data/', views.firebase_data_view, name='firebase_data_api'),
    # Admin Dashboard URLs
    path('control-hub/', views.control_hub, name='control_hub'),
    path('lead/<int:lead_id>/', views.lead_profile, name='lead_profile'),
]