from django.contrib import admin
from .models import UserProfile, Job, Application

# This allows you to see the User Role in the admin panel
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'user_type', 'company_name', 'phone')

class JobAdmin(admin.ModelAdmin):
    list_display = ('title', 'recruiter', 'location', 'posted_at')

class ApplicationAdmin(admin.ModelAdmin):
    list_display = ('applicant', 'job', 'applied_at')

admin.site.register(UserProfile, UserProfileAdmin)
admin.site.register(Job, JobAdmin)
admin.site.register(Application, ApplicationAdmin)