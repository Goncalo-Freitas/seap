from backend.entities.concrect.doctor import Doctor
from django.utils import timezone
from .user import create_person, update_user, update_person, hidden_user, hidden_person
from django.core.exceptions import ValidationError

def find_by_id(id):
    data = Doctor.objects.filter(id = id, deleted_at__isnull=True, deleted_by__isnull=True)
    return data.first()

def doctor_request(request, person):
    doctor = Doctor(person = person)
    return doctor

def create_doctor(request):
    person = create_person(request)
    doctor = doctor_request(request, person)

    order_number = request.POST.get('order_number', '').strip()

    # Validação: campo obrigatório
    if not order_number:
        raise ValidationError("O número de ordem do médico é obrigatório.")

    # Validação: verificar duplicidade
    if Doctor.objects.filter(order_number=order_number, deleted_at__isnull=True).exists():
        raise ValidationError("Já existe um médico com este número de ordem.")
    
    doctor = Doctor(
        person=person,
        order_number=request.POST.get('order_number')
    )
    doctor.concat_values_fields()
    doctor.save()
    return doctor

def update_doctor(request):
    id = request.POST.get('model')
    doctor = find_by_id(id)

    new_order_number = request.POST.get('order_number', '').strip()

    if not new_order_number:
        raise ValidationError("O número de ordem do médico é obrigatório.")

    if Doctor.objects.filter(order_number=new_order_number).exclude(id=doctor.id).exists():
        raise ValidationError("Já existe outro médico com este número de ordem.")
    
    doctor.person.user = update_user(request, doctor.person.user)
    doctor.person = update_person(request, doctor.person)
    doctor.order_number = new_order_number
    doctor.concat_values_fields()
    Doctor.objects.filter(id = id).update(
        concat_fields = doctor.concat_fields,
        order_number=doctor.order_number,  
        updated_at = timezone.now()
    )
    return doctor

def hidden_doctor(request):
    id = request.POST.get('model')
    doctor = find_by_id(id)
    hidden_user(doctor.person.user)
    hidden_person(doctor.person)
    Doctor.objects.filter(id = id).update(deleted_at = timezone.now())
    return doctor
