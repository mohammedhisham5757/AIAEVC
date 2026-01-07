from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib import messages
from .forms import CustomUserCreationForm
from auditlog.utils import log_action  # ✅ Import audit logging

def register_view(request):
    """
    User registration view - redirects to dashboard after successful registration
    """
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            
            # ✅ LOG: User registration
            log_action(user, 'LOGIN', {'event': 'New user registration'}, request)
            
            messages.success(request, 'Registration successful! Welcome to AuditBot.')
            return redirect('dashboard:home')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = CustomUserCreationForm()
    
    return render(request, 'accounts/register.html', {'form': form})

def login_view(request):
    """
    User login view - redirects to dashboard after successful login
    """
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            
            if user is not None:
                login(request, user)
                
                # ✅ LOG: Successful login
                log_action(user, 'LOGIN', {'username': username}, request)
                
                messages.success(request, f'Welcome back, {user.username}!')
                
                # Check if there's a 'next' parameter (for protected pages)
                next_url = request.GET.get('next', '/dashboard/')
                return redirect(next_url)
            else:
                # ✅ LOG: Failed login attempt
                log_action(None, 'LOGIN', {'username': username, 'status': 'FAILED'}, request)
                
                messages.error(request, 'Invalid username or password.')
        else:
            messages.error(request, 'Invalid login details. Please try again.')
    else:
        form = AuthenticationForm()
    
    return render(request, 'accounts/login.html', {'form': form})

def logout_view(request):
    """
    User logout view - redirects to login page
    """
    user = request.user
    username = user.username if user.is_authenticated else 'Anonymous'
    
    # ✅ LOG: User logout
    if user.is_authenticated:
        log_action(user, 'LOGOUT', {'username': username}, request)
    
    logout(request)
    messages.info(request, f'Goodbye, {username}! You have been logged out.')
    return redirect('login')