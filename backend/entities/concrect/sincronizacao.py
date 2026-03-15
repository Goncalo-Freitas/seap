import requests
import socket
from .notification import Notification  # ajuste se necessário

def internet_disponivel():
    try:
        socket.create_connection(("127.0.0.1", 8001), timeout=2)  # IP e porta do servidor
        return True
    except OSError:
        return False
    
def sincronizar_notificacoes():
    if not internet_disponivel():
        print("Sem internet. Sincronização adiada.")
        return

    notificacoes = Notification.objects.filter(sincronizado=False)
    for n in notificacoes:
        data = {
            "institution": n.institution.name,
            "patient": n.patient.person.fullname,
            "laboratoryTechnician": n.laboratoryTechnician.person.fullname,
            "sickness": n.sickness.name,
            "observationDate": n.observationDate.isoformat(),
            "situation": n.situation,
            "manifestationDate": n.manifestationDate.isoformat(),
            "classification": n.classification,
            "notificationDate": n.notificationDate.isoformat(),
            "numberOfVaccines": n.numberOfVaccines,
            "vaccinationDate": n.vaccinationDate.isoformat(),
        }

        try:
            response = requests.post("http://127.0.0.1:8001/api/alertas/", json=data, timeout=10)
            if response.status_code == 201:
                n.sincronizado = True
                n.save()
                print(f"✅ Sincronizado: Notificação {n.id}")
            else:
                print(f"❌ Erro [{response.status_code}]: {response.text}")
        except Exception as e:
            print(f"⚠️ Erro de conexão: {e}")