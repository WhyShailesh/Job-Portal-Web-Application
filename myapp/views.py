from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.contrib import messages
from django.contrib.auth.models import User
from django.http import HttpResponseForbidden

# Database models and Forms
from .models import Job, Application, UserProfile
from .forms import (
    CustomRegisterForm,
    JobPostForm,
    ApplicationForm,
    UserUpdateForm,     # New Import
    ProfileUpdateForm   # New Import
)

# ==========================================
# PART 1: PUBLIC WEBSITE PAGES
# ==========================================

def index(request):
    jobs = Job.objects.all().order_by('-posted_at')[:5]
    return render(request, 'index.html', {'jobs': jobs})

def about(request):
    return render(request, 'about.html')

def blog(request):
    return render(request, 'blog.html')

def single_blog(request):
    return render(request, 'single-blog.html')

def job_listing(request):
    return render(request, 'job_listing.html')

def job_details(request):
    return render(request, 'job_details.html')

def contact(request):
    return render(request, 'contact.html')

def elements(request):
    return render(request, 'elements.html')

def main(request):
    return render(request, 'main.html')

def doc_index(request):
    return render(request, 'doc/index.html')

def fonts_flaticon(request):
    return render(request, 'fonts/flaticon.html')


# ==========================================
# PART 2: AUTHENTICATION (Register/Login/Logout)
# ==========================================

def register_view(request):
    if request.method == 'POST':
        form = CustomRegisterForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.set_password(form.cleaned_data['password'])
            user.save()

            # Save User Profile
            user_type = form.cleaned_data['user_type']
            UserProfile.objects.create(user=user, user_type=user_type)

            login(request, user)
            messages.success(request, f"Welcome, {user.first_name}!")
            return redirect('dashboard')
        else:
            # Send errors to the template to be shown as alerts
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{error}")
    else:
        form = CustomRegisterForm()
    return render(request, 'register.html', {'form': form})

def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST) # Pass request here
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            # Optional: Success message
            messages.success(request, f"Welcome back, {user.first_name}!")
            return redirect('dashboard')
        else:
            # 👇 THIS IS THE FIX: Send an error message if login fails
            messages.error(request, "Invalid Username or Password. Please try again.")
    else:
        form = AuthenticationForm()
    return render(request, 'login.html', {'form': form})

def custom_logout(request):
    logout(request)
    return redirect('index')


# ==========================================
# PART 3: DASHBOARDS
# ==========================================

@login_required
def dashboard(request):
    """
    Traffic Cop: Redirects users based on their role.
    """
    try:
        profile = request.user.userprofile
        if profile.user_type == 'recruiter':
            return redirect('recruiter_dashboard')
        else:
            return redirect('seeker_dashboard')
    except:
        return redirect('index')

@login_required
def recruiter_dashboard(request):
    # Show jobs posted by THIS recruiter, newest first
    my_jobs = Job.objects.filter(recruiter=request.user).order_by('-posted_at')
    return render(request, 'dashboard_recruiter.html', {'jobs': my_jobs})

@login_required
def seeker_dashboard(request):
    # Show ALL jobs, newest first
    jobs = Job.objects.all().order_by('-posted_at')
    return render(request, 'dashboard_seeker.html', {'jobs': jobs})


# ==========================================
# PART 4: JOB & APPLICATION FEATURES
# ==========================================

@login_required
def add_job(request):
    if request.method == 'POST':
        form = JobPostForm(request.POST)
        if form.is_valid():
            job = form.save(commit=False)
            job.recruiter = request.user
            job.save()
            messages.success(request, "Job posted successfully.")
            print("--- SUCCESS: Job Saved Successfully! ---")
            return redirect('recruiter_dashboard')
        else:
            messages.error(request, "There was a problem with the job form. Please check the fields.")
            print("--- ERROR: Job Form Invalid ---")
            print(form.errors)
    else:
        form = JobPostForm()
    return render(request, 'add_job.html', {'form': form})


@login_required
def edit_job(request, job_id):
    """
    Allow the recruiter who posted the job to edit it.
    Reuses JobPostForm and add_job.html template. The template receives 'edit' flag.
    """
    job = get_object_or_404(Job, id=job_id)

    # Permission check: only the recruiter who posted the job can edit
    if job.recruiter != request.user:
        return HttpResponseForbidden("You are not allowed to edit this job.")

    if request.method == 'POST':
        form = JobPostForm(request.POST, instance=job)
        if form.is_valid():
            form.save()
            messages.success(request, "Job updated successfully.")
            return redirect('recruiter_dashboard')
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = JobPostForm(instance=job)

    return render(request, 'add_job.html', {'form': form, 'edit': True, 'job': job})


@login_required
def delete_job(request, job_id):
    """
    Allow the recruiter who posted the job to delete it after confirmation.
    Renders 'confirm_delete.html' for GET and deletes on POST.
    """
    job = get_object_or_404(Job, id=job_id)

    # Permission check: only the recruiter who posted the job can delete
    if job.recruiter != request.user:
        return HttpResponseForbidden("You are not allowed to delete this job.")

    if request.method == 'POST':
        job.delete()
        messages.success(request, "Job deleted successfully.")
        return redirect('recruiter_dashboard')

    return render(request, 'confirm_delete.html', {'job': job})


@login_required
def view_applicants(request, job_id):
    job = get_object_or_404(Job, id=job_id, recruiter=request.user)
    applicants = Application.objects.filter(job=job).order_by('-applied_at')
    return render(request, 'view_applicants.html', {'job': job, 'applicants': applicants})

@login_required
def apply_job(request, job_id):
    job = get_object_or_404(Job, id=job_id)
    if request.method == 'POST':
        form = ApplicationForm(request.POST, request.FILES)
        if form.is_valid():
            app = form.save(commit=False)
            app.job = job
            app.applicant = request.user
            app.save()
            messages.success(request, "Application sent successfully.")
            return redirect('seeker_dashboard')
        else:
            messages.error(request, "There was an error with your application form.")
    else:
        form = ApplicationForm()
    return render(request, 'apply_job.html', {'form': form, 'job': job})

@login_required
def my_applications(request):
    # Only for Seekers
    applications = Application.objects.filter(applicant=request.user).order_by('-applied_at')
    return render(request, 'my_applications.html', {'applications': applications})


# ==========================================
# PART 5: PROFILE SYSTEM
# ==========================================

@login_required
def profile_view(request, user_id=None):
    if user_id:
        # Viewing someone else's profile (e.g. Recruiter viewing Applicant)
        user_obj = get_object_or_404(User, id=user_id)
    else:
        # Viewing my own profile
        user_obj = request.user

    return render(request, 'profile.html', {'user_obj': user_obj})

@login_required
def edit_profile(request):
    if request.method == 'POST':
        # Update User (Name, Email)
        u_form = UserUpdateForm(request.POST, instance=request.user)
        # Update Profile (Image, Gender, Bio)
        p_form = ProfileUpdateForm(request.POST, request.FILES, instance=request.user.userprofile)

        if u_form.is_valid() and p_form.is_valid():
            u_form.save()
            p_form.save()
            messages.success(request, 'Your profile has been updated!')
            return redirect('profile')
    else:
        u_form = UserUpdateForm(instance=request.user)
        p_form = ProfileUpdateForm(instance=request.user.userprofile)

    context = {
        'u_form': u_form,
        'p_form': p_form
    }
    return render(request, 'edit_profile.html', context)
