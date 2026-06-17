from django.shortcuts import render
from .models import Room

roomslist = [
    {'id': 1, 'name': 'Room 1', 'description': 'A nice room in Bole'},
    {'id': 2, 'name': 'Room 2', 'description': 'A studio in Addis'},
    {'id': 3, 'name': 'Room 3', 'description': 'An apartment in Kazanchis'},
]

def home(request):
    rooms = Room.objects.all()
    return render(request, 'base/home.html', {'rooms': rooms})

def room(request, pk):
    singleroom = Room.objects.get(id=pk)
    return render(request, 'base/room.html', {'room': singleroom})