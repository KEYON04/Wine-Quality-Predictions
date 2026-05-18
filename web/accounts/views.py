from __future__ import annotations

from django.contrib.auth import login
from django.contrib.auth.views import LoginView
from django.shortcuts import redirect, render
from django.urls import reverse

from .forms import EmailAuthenticationForm, SignUpForm


class EmailLoginView(LoginView):
    authentication_form = EmailAuthenticationForm
    template_name = "registration/login.html"


def signup(request):
    if request.user.is_authenticated:
        return redirect("predict")

    form = SignUpForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        return redirect(reverse("predict"))

    return render(request, "accounts/signup.html", {"form": form})

