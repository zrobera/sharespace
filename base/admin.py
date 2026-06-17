from tkinter import Message

from django.contrib import admin

from .models import Room, Topic

# Register your models here.
admin.site.register(Room)
admin.site.register(Topic)
admin.site.register(Message)
