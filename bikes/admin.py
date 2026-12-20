from django.contrib import admin
from .models import Bike, BikePhoto


class BikePhotoInline(admin.TabularInline):
    model = BikePhoto
    extra = 1
    fields = ('image', 'thumb', 'caption', 'order')


@admin.register(Bike)
class BikeAdmin(admin.ModelAdmin):
    list_display = ('name', 'code', 'years')
    prepopulated_fields = {'slug': ('name',)}
    inlines = [BikePhotoInline]
