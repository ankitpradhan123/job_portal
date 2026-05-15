# from django.db import models
#
#
# class Category(models.Model):
#     name = models.CharField(max_length=100, unique=True)
#     slug = models.SlugField(unique=True)
#     description = models.TextField(blank=True)
#
#     class Meta:
#         db_table = '"app"."category"'
#         verbose_name_plural = 'categories'
#         ordering = ['name']
#
#     def __str__(self):
#         return self.name
#
#
# class Tag(models.Model):
#     name = models.CharField(max_length=100, unique=True)
#     slug = models.SlugField(unique=True)
#
#     class Meta:
#         db_table = '"app"."tag"'
#         ordering = ['name']
#
#     def __str__(self):
#         return self.name
