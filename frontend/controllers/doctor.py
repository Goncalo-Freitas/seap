from django.shortcuts import render, redirect
from django.contrib import messages
from django.urls import reverse
from django.db import transaction
from django.contrib.auth.decorators import login_required
from backend.entities.concrect.person import genders, maritalStatus
from backend.service.concrect.doctor import DoctorService
from backend.service.concrect.institution import InstitutionService
import re
from django.contrib.auth.models import User
from backend.entities.concrect.doctor import Doctor


doctorService = DoctorService()
institutionService = InstitutionService()

# Create your views here.
@login_required
def index(request):
    institutions = institutionService.findAll()
    data = doctorService.findAllPage(request)
    return render(request, "pages/doctor.html", {  
    'data': data,
    'title': 'Médico',
    'genders': genders(),
    'maritalStatus': maritalStatus(),
    'institutions': institutions,
    'store': reverse('doctor.store'),
    'update': reverse('doctor.update'),
    'delete': reverse('doctor.delete'),
    'is_doctor': True,
})


@login_required
def store(request):
  
    if request.method != "POST": 
        return redirect('doctor.index')

    try:
        with transaction.atomic():
            identity_card = request.POST.get('identityCardNumber', '').strip()
            password = identity_card
            confirm_password = identity_card
  


            username = request.POST.get('username')

            # Verifica se o nome de usuário já existe
            if User.objects.filter(username=username).exists():
                messages.error(request, 'Nome de usuário já existe. Escolha outro.')
                return redirect('doctor.index')
            
             # Validação do número de telefone
            phone = request.POST.get('phone', '').strip()
            if not phone.isdigit():
                messages.error(request, 'O número de telefone deve conter apenas dígitos.')
                return redirect('doctor.index')
            if len(phone) != 9:
                messages.error(request, 'O número de telefone deve conter exatamente 9 dígitos.')
                return redirect('doctor.index')
            
            # Validação do nome completo
            fullname = request.POST.get('fullname', '').strip()
            if not re.match(r'^[A-Za-zÀ-ÿ\s]+$', fullname):
                messages.error(request, 'O nome completo deve conter apenas letras e espaços (sem números ou símbolos).')
                return redirect('doctor.index')
            # Nome de usuário (apenas letras)
            username = request.POST.get('username', '')
            if not re.match(r'^[A-Za-zÀ-ÿ\s]+$', username):
                messages.error(request, 'O nome de usuário deve conter apenas letras.')
                return redirect('doctor.index')
            
           


            # Validar bilhete: 9 números + 2 letras + 3 números
            identity_card = request.POST.get('identityCardNumber', '')
            if not re.match(r'^\d{9}[A-Za-z]{2}\d{3}$', identity_card):
                messages.error(request, 'O Bilhete deve conter 9 números, 2 letras e 3 números no final. Ex: 123456789AB123')
                return redirect('doctor.index')
           
            # Validar se o número já existe (único)
            order_number = request.POST.get('order_number', '').strip()

            
            
            if Doctor.objects.filter(order_number=order_number).exists():
                messages.error(request, 'Este número de ordem já está em uso. Por favor, verifique.')
                return redirect('doctor.index')
            # Validar número de ordem: obrigatório, apenas números
            if not order_number:
                messages.error(request, 'O número de ordem do médico é obrigatório.')
                return redirect('doctor.index')

            if not order_number.isdigit():
                messages.error(request, 'O número de ordem deve conter apenas dígitos.')
                return redirect('doctor.index')

    
            doctorService.save(request)
            messages.success(request, 'Médico cadastrada com sucesso!')
    except Exception as e:
        print(f"Erro ao salvar médico: {str(e)}")
        messages.error(request, f'Não foi possível realizar o cadastramento! Erro: {str(e)}')
    print("Finalizando função store.")
    return redirect('doctor.index')


@login_required
def update(request):
    if request.method != "POST": return redirect('doctor.index')
    try:
        with transaction.atomic():
            doctorService.update(request)
            messages.success(request, 'Médico editada com successo!')
    except Exception:
        messages.error(request, 'Não foi possível realizar o edição!')
    return redirect('doctor.index')

@login_required   
def delete(request):
    if request.method != "POST": return redirect('doctor.index')
    try:
        with transaction.atomic():
            doctorService.hidden(request)
            messages.success(request, 'Médico eliminada com successo!')
    except Exception:
        messages.error(request, 'Não foi possível realizar o eliminação!')
    return redirect('doctor.index')