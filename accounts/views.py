from django.shortcuts import render, redirect
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView
from .forms import SignupForm, UserProfileForm, StyledAuthenticationForm
from .models import UserProfile


def signup(request):
    if request.method == 'POST':
        form = SignupForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.email = form.cleaned_data['email']
            user.save()
            UserProfile.objects.create(
                user=user,
                mse_name=form.cleaned_data['mse_name'],
                registration_number=form.cleaned_data['registration_number'],
                contact_number=form.cleaned_data['contact_number'],
            )
            login(request, user)
            return redirect('dashboard:home')
    else:
        form = SignupForm()
    return render(request, 'accounts/signup.html', {'form': form})


@login_required
def profile(request):
    try:
        profile = request.user.profile
    except UserProfile.DoesNotExist:
        # Redirect to signup if profile doesn't exist (shouldn't happen in normal flow)
        from django.contrib import messages
        messages.error(request, 'Please complete your profile setup.')
        return redirect('accounts:signup')
    
    if request.method == 'POST':
        form = UserProfileForm(request.POST, instance=profile)
        if form.is_valid():
            form.save()
            return redirect('accounts:profile')
    else:
        form = UserProfileForm(instance=profile)
    return render(request, 'accounts/profile.html', {'form': form})


class CustomLoginView(LoginView):
    """Custom login view using styled authentication form."""
    authentication_form = StyledAuthenticationForm
    template_name = 'registration/login.html'
    redirect_authenticated_user = True

# Create your views here.
