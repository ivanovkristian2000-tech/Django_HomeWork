from django.apps import AppConfig


class Homework02Config(AppConfig):
    name = 'apps.homework_02'

    def ready(self):
        from . import signals