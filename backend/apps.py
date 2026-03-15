from django.apps import AppConfig


class BackendConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'backend'
    
    def ready(self):
        from backend.service.tasks.sync_task import start_sincronizacao_periodica
        start_sincronizacao_periodica(intervalo_segundos=60)  # ou outro valor
