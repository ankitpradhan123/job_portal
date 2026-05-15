from django.contrib.auth.models import AbstractBaseUser, BaseUserManager
from django.db import models

from core.base_models import TimeStampedModel


class CustomUserManager(BaseUserManager):
    def create_user(self, email, **extra_fields):
        if not email:
            raise ValueError('Email is required')
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_unusable_password()
        user.save(using=self._db)
        return user


class CustomUser(AbstractBaseUser, TimeStampedModel):
    email = models.EmailField(unique=True)
    first_name = models.CharField(max_length=150, blank=True)
    last_name = models.CharField(max_length=150, blank=True)
    google_id = models.CharField(max_length=255, blank=True, null=True, db_index=True, unique=True)
    is_active = models.BooleanField(default=True)
    country_code = models.CharField(default='+91', max_length=3)
    phone_no = models.CharField(max_length=15, null=True)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = []

    objects = CustomUserManager()

    class Meta:
        db_table = '"accounts"."user"'

    def __str__(self):
        return self.email


class UserProfile(models.Model):
    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE, related_name='profile')
    headline = models.CharField(max_length=255, blank=True)
    bio = models.TextField(blank=True)
    location = models.CharField(max_length=255, blank=True)
    experience_years = models.PositiveSmallIntegerField(null=True, blank=True)
    current_company = models.CharField(max_length=255, blank=True)
    linkedin_url = models.URLField(blank=True)
    preferred_locations = models.JSONField(default=list)
    preferred_roles = models.JSONField(default=list)

    class Meta:
        db_table = '"accounts"."user_profile"'

    def __str__(self):
        return f'Profile({self.user.email})'


class UserPreference(models.Model):
    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE, related_name='preference')
    email_alerts_enabled = models.BooleanField(default=False)
    alert_frequency = models.CharField(max_length=20, default='weekly')
    preferred_job_types = models.JSONField(default=list)
    min_salary = models.PositiveIntegerField(null=True, blank=True)
    dark_mode = models.BooleanField(default=False)

    class Meta:
        db_table = '"accounts"."user_preference"'

    def __str__(self):
        return f'Preference({self.user.email})'
