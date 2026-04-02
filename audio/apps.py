from django.apps import AppConfig

class AudioConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'audio'
    verbose_name = "AudioClean AI"

    def ready(self):
        # DeepFilterNet modelini bir marta yuklaymiz
        from .utils import load_model
        load_model()  # global model yuklanadi