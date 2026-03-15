from django.contrib.auth.decorators import login_required
from django.shortcuts import render, get_object_or_404
from backend.entities.concrect.person import Person
from backend.entities.concrect.doctor import Doctor
from backend.entities.concrect.laboratory_technician import LaboratoryTechnician

@login_required
def profile(request):
    person = Person.objects.filter(user=request.user).first()
    doctor = Doctor.objects.filter(person=person).first() if person else None
    laboratoryTechnician = LaboratoryTechnician.objects.filter(person=person).first() if person else None

    return render(request, "layouts/profile.html", {
        "user": request.user,
        "person": person,
        "doctor": doctor,
        "laboratoryTechnician": laboratoryTechnician,
    })
