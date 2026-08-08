from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.db.models import Q
from django.http import HttpResponse
from django.shortcuts import redirect, render

from .form import RoomForm, UserForm
from .models import Message, Room, Topic


def loginPage(request):
    page = "login"
    context = {"page": page}

    if request.user.is_authenticated:
        return redirect("home")

    if request.method == "POST":
        username = request.POST.get("username").lower()
        password = request.POST.get("password")

        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect("home")
        else:
            context["error"] = "Username or password is incorrect"

    return render(request, "base/login_register.html", context)


def logoutUser(request):
    logout(request)
    return redirect("home")


def registerPage(request):
    page = "register"
    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.username = user.username.lower()
            user.save()
            login(request, user)
            return redirect("home")
        else:
            messages.error(request, "An error occurred during registration")
    else:
        form = UserCreationForm()
    context = {"page": page, "form": form}
    return render(request, "base/login_register.html", context)


def home(request):
    q = request.GET.get("q") if request.GET.get("q") is not None else ""
    rooms = Room.objects.all()
    topics = Topic.objects.all()[:5]
    rooms = Room.objects.filter(
        Q(topic__name__icontains=q) | Q(name__icontains=q) | Q(description__icontains=q)
    )
    room_messages = Message.objects.filter(Q(room__topic__name__icontains=q))
    context = {"rooms": rooms, "topics": topics, "room_messages": room_messages}
    return render(request, "base/home.html", context)


def room(request, pk):
    singleroom = Room.objects.get(id=pk)
    room_messages = singleroom.message_set.all().order_by("-created")
    participants = singleroom.participants.all()

    if request.method == "POST":
        message = Message.objects.create(
            user=request.user, room=singleroom, body=request.POST.get("body")
        )
        singleroom.participants.add(request.user)
        return redirect("room", pk=singleroom.id)

    return render(
        request,
        "base/room.html",
        {
            "room": singleroom,
            "room_messages": room_messages,
            "participants": participants,
        },
    )


@login_required(login_url="login")
def createRoom(request):
    form = RoomForm()
    topics = Topic.objects.all()
    if request.method == "POST":
        form = RoomForm(request.POST)
        if form.is_valid():
            topic, _ = Topic.objects.get_or_create(name=request.POST.get("topic"))
            room = form.save(commit=False)
            room.host = request.user
            room.topic = topic
            room.save()
            return redirect("home")
    context = {"form": form, "topics": topics}
    return render(request, "base/room_form.html", context)


@login_required(login_url="login")
def updateRoom(request, pk):
    room = Room.objects.get(id=pk)
    form = RoomForm(instance=room)
    topics = Topic.objects.all()
    if request.method == "POST":
        form = RoomForm(request.POST, instance=room)
        if form.is_valid():
            topic, _ = Topic.objects.get_or_create(name=request.POST.get("topic"))
            room = form.save(commit=False)
            room.topic = topic
            room.save()
            return redirect("home")
    context = {"form": form, "topics": topics, "room": room}
    return render(request, "base/room_form.html", context)


@login_required(login_url="login")
def deleteRoom(request, pk):
    room = Room.objects.get(id=pk)

    if request.user != room.host:
        return HttpResponse("You are not allowed to perform this action.")
    if request.method == "POST":
        room.delete()
        return redirect("home")
    context = {"obj": room}
    return render(request, "base/delete.html", context)


@login_required(login_url="login")
def deleteMessage(request, pk):
    message = Message.objects.get(id=pk)
    if request.user != message.user:
        return HttpResponse("You are not allowed to perform this action.")

    if request.method == "POST":
        message.delete()
        return redirect("home")
    context = {"obj": message}
    return render(request, "base/delete.html", context)


def userProfile(request, pk):
    user = User.objects.get(id=pk)
    rooms = user.room_set.all()
    room_messages = user.message_set.all()
    topics = Topic.objects.all()
    context = {
        "user": user,
        "rooms": rooms,
        "room_messages": room_messages,
        "topics": topics,
    }
    return render(request, "base/profile.html", context)

@login_required(login_url="login")
def updateUser(request):
    user = request.user
    form = UserForm(instance=user)
    if request.method == "POST":
        form = UserForm(request.POST, instance=user)
        if form.is_valid():
            form.save()
            return redirect('user-profile', pk=user.id)

    return render(request, "base/update-user.html", {"form": form})

def topicsPage(request):
    q = request.GET.get("q") if request.GET.get("q") is not None else ""
    topics = Topic.objects.filter(name__icontains=q)
    return render(request, "base/topics.html", {"topics": topics})

def activitiesPage(request):
    room_messages = Message.objects.all()
    return render(request, 'base/activity.html', {"room_messages": room_messages})
