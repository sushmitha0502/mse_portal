from django.shortcuts import render, redirect
from django.contrib import messages
from django.core.mail import send_mail
from .forms import ContactForm


def contact(request):
    if request.method == 'POST':
        form = ContactForm(request.POST)
        if form.is_valid():
            message = form.save()
            # Send an email notification (console backend by default)
            send_mail(
                subject=f'[MSE Portal] Contact: {message.subject}',
                message=message.message,
                from_email=message.email,
                recipient_list=['admin@example.com'],
                fail_silently=True,
            )
            messages.success(request, 'Message sent successfully.')
            return redirect('contact:contact')
    else:
        form = ContactForm()
    return render(request, 'contact/contact.html', {'form': form})

# Create your views here.
