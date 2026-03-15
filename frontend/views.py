from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import authenticate, login as login_user, logout
from django.contrib.auth.decorators import login_required


def index(request):
    """Página inicial pública"""
    return render(request, "index.html")


def login(request):
    """Login de utilizador"""
    if request.method == "GET":
        return render(request, "login.html")

    username = request.POST.get("username")
    password = request.POST.get("password")

    user = authenticate(username=username, password=password)

    if not user:
        messages.error(request, "Falha no processo de autenticação")
        return redirect("login")

    login_user(request, user)
    return redirect("dashboard")


def register(request):
    """Página de registo (por enquanto apenas mostra o template)"""
    return render(request, "register.html")


@login_required
def dashboard(request):
    """Dashboard analítico"""
    return render(request, "dashboard.html")


@login_required
def logaut_auth(request):
    """Logout do utilizador"""
    logout(request)
    return redirect("login")

