from django.conf import settings
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth.signals import user_logged_in, user_logged_out

from .models import CustomerProfile, UserActivity


# Automatically create a customer profile when a user registers
@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def create_customer_profile(sender, instance, created, raw=False, **kwargs):

    if created and not raw:
        CustomerProfile.objects.get_or_create(user=instance)

        UserActivity.objects.create(
            user=instance,
            activity_type='REGISTER',
            description='Customer registered an epal account.'
        )


# Automatically record login activity
@receiver(user_logged_in)
def record_user_login(sender, request, user, **kwargs):

    CustomerProfile.objects.get_or_create(user=user)

    UserActivity.objects.create(
        user=user,
        activity_type='LOGIN',
        description='Customer logged into epal.'
    )


# Automatically record logout activity
@receiver(user_logged_out)
def record_user_logout(sender, request, user, **kwargs):

    if user is not None:
        UserActivity.objects.create(
            user=user,
            activity_type='LOGOUT',
            description='Customer logged out of epal.'
        )