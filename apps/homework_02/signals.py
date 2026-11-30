from django.db import transaction
from django.db.models.signals import pre_save, post_save
from django.dispatch import receiver
from django.core.mail import send_mail
from django.conf import settings

from .models import Task


@receiver(pre_save, sender=Task)
def remember_old_status(sender, instance, **kwargs):
    instance.old_status = None

    if instance.pk:
        instance.old_status = (
            Task.objects.filter(pk=instance.pk)
            .values_list('status', flat=True)
            .first()
        )


@receiver(post_save, sender=Task)
def notify_status_change(sender, instance, created, **kwargs):
    if created or kwargs.get('raw'):
        return

    update_fields = kwargs.get('update_fields')

    if update_fields is not None and 'status' not in update_fields:
        return

    old_status = getattr(instance, 'old_status', None)

    if old_status == instance.status:
        return

    if instance.owner.email:
        transaction.on_commit(
            lambda: send_mail(
                subject='Task status changed',
                message=(
                    f'Task: {instance.title}\n'
                    f'Old status: {old_status}\n'
                    f'New status: {instance.status}'
                ),
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[instance.owner.email],
            )
        )
