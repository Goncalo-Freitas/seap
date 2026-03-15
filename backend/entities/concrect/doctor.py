from django.db import models
from backend.entity import EntityCommon
from.person import Person

class Doctor(EntityCommon):
    person = models.OneToOneField(Person, on_delete = models.CASCADE)
   # order_number = models.CharField(max_length=20, null=False, blank=False)
    order_number = models.CharField(max_length=20, null=True, blank=True)

    def concat_values_fields(self):
        super().concat_values_fields([
            self.person.fullname, 
            self.person.identityCardNumber, 
            self.person.phone, 
            self.person.gender,
            self.person.maritalStatus, 
            self.person.birthday,
            self.order_number,  # Adicione aqui também
        ])

