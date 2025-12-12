from django.urls import path
from django.conf import settings
from django.conf.urls.static import static
from . import views 

urlpatterns = [
    # -------------------------
    # ✅ PUBLIC PAGES (No Login Required)
    # -------------------------
    path('', views.index, name='index'),
    path('about/', views.about, name='about'),
    path('blog/', views.blog, name='blog'),
    path('single/', views.single_blog, name='single_blog'),
    path('jobs/', views.job_listing, name='job_listing'),
    path('jobs/details/', views.job_details, name='job_details'),
    path('contact/', views.contact, name='contact'),
    path('elements/', views.elements, name='elements'),
    path('main/', views.main, name='main'),
    path('docs/', views.doc_index, name='doc_index'),
    path('fonts/flaticon/', views.fonts_flaticon, name='fonts_flaticon'),

    # -------------------------
    # 🚀 AUTHENTICATION
    # -------------------------
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.custom_logout, name='logout'),

    # -------------------------
    # 💼 DASHBOARDS
    # -------------------------
    path('dashboard/', views.dashboard, name='dashboard'),
    path('recruiter/', views.recruiter_dashboard, name='recruiter_dashboard'),
    path('seeker/', views.seeker_dashboard, name='seeker_dashboard'),

    # -------------------------
    # ⚙️ FEATURES (Jobs, Applications)
    # -------------------------
    path('add_job/', views.add_job, name='add_job'),
    path('job/<int:job_id>/edit/', views.edit_job, name='edit_job'),        # EDIT a posted job (recruiter only)
    path('job/<int:job_id>/delete/', views.delete_job, name='delete_job'),  # DELETE a posted job (recruiter only)
    path('apply/<int:job_id>/', views.apply_job, name='apply_job'),
    path('applicants/<int:job_id>/', views.view_applicants, name='view_applicants'),
    path('my_applications/', views.my_applications, name='my_applications'),

    # -------------------------
    # 👤 PROFILE SYSTEM (View & Edit)
    # -------------------------
    path('profile/', views.profile_view, name='profile'),
    path('profile/edit/', views.edit_profile, name='edit_profile'),
    path('profile/<int:user_id>/', views.profile_view, name='profile_view_others'),
]

# 👇 THIS IS CRITICAL FOR DISPLAYING UPLOADED IMAGES (dev only)
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
