import threading
import time
from backend.entities.concrect.sincronizacao import sincronizar_notificacoes

def start_sincronizacao_periodica(intervalo_segundos=60):
    def tarefa():
        while True:
            print("⏳ Verificando notificações para sincronizar...")
            sincronizar_notificacoes()
            time.sleep(intervalo_segundos)

    thread = threading.Thread(target=tarefa, daemon=True)
    thread.start()
