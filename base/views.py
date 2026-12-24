from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse
from django.db.models import Q
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from .models import Room, Topic, Message, User
from .forms import RoomForm, UserForm, MyUserCreationForm


def health(request):
    return HttpResponse('ok', content_type='text/plain')


def loginPage(request):
    if request.user.is_authenticated:
        return redirect('home')

    email = ''
    if request.method == 'POST':
        email = (request.POST.get('email') or '').strip().lower()
        password = request.POST.get('password') or ''

        if not email or not password:
            messages.error(request, 'Please enter both email and password.')
        else:
            user = authenticate(request, email=email, password=password)
            if user is not None:
                login(request, user)
                return redirect('home')
            else:
                messages.error(request, 'Invalid email or password.')

    context = {'page': 'login', 'email': email}
    return render(request, 'base/login_register.html', context)


def logoutUser(request):
    logout(request)
    return redirect('home')


def registerUser(request):
    if request.user.is_authenticated:
        return redirect('home')

    form = MyUserCreationForm()

    if request.method == 'POST':
        form = MyUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.username = user.username.strip().lower()
            if user.email:
                user.email = user.email.strip().lower()
            user.save()
            login(request, user)
            messages.success(request, 'Account created successfully.')
            return redirect('home')
        else:
            messages.error(request, 'Please correct the errors below.')

    context = {'page': 'register', 'form': form}
    return render(request, 'base/login_register.html', context)


def home(request):
    q = (request.GET.get('q') or '').strip()

    rooms = Room.objects.filter(
        Q(topic__name__icontains=q) | Q(name__icontains=q) | Q(description__icontains=q)
    )
    topics = Topic.objects.all()[0:5]
    total_topic_count = Topic.objects.count()
    room_count = rooms.count()
    if q:
        activities = Message.objects.filter(
            Q(room__topic__name__icontains=q)
            | Q(room__name__icontains=q)
            | Q(body__icontains=q)
        ).order_by('-updated')
    else:
        activities = Message.objects.all().order_by('-updated')

    context = {
        'rooms': rooms,
        'topics': topics,
        'total_topic_count': total_topic_count,
        'room_count': room_count,
        'activities': activities,
        'q': q,
    }
    return render(request, 'base/home.html', context)


def room(request, pk):
    room = get_object_or_404(Room, id=pk)
    room_messages = room.message_set.all().order_by('-created')

    if request.method == 'POST':
        if not request.user.is_authenticated:
            messages.error(request, 'Please log in to post a message.')
            return redirect('login')

        body = (request.POST.get('body') or '').strip()
        if not body:
            messages.error(request, 'Message cannot be empty.')
            return redirect('room', pk=room.id)

        Message.objects.create(
            user=request.user,
            room=room,
            body=body,
        )
        room.participants.add(request.user)
        return redirect('room', pk=room.id)

    context = {'room': room, 'room_messages': room_messages}
    return render(request, 'base/room.html', context)


def userProfile(request, pk):
    user = get_object_or_404(User, id=pk)
    rooms = user.room_set.all()
    topics = Topic.objects.all()
    total_topic_count = topics.count()
    activities = user.message_set.all().order_by('-updated')

    context = {
        'user': user,
        'rooms': rooms,
        'topics': topics,
        'total_topic_count': total_topic_count,
        'activities': activities,
    }
    return render(request, 'base/profile.html', context)


@login_required(login_url='login')
def createRoom(request):
    form = RoomForm()
    topic_name = ''
    topic_error = ''

    if request.method == 'POST':
        topic_name = (request.POST.get('topic') or '').strip()
        form = RoomForm(request.POST)

        if not topic_name:
            topic_error = 'Topic is required.'
            messages.error(request, 'Please enter a topic for the room.')
        elif form.is_valid():
            topic, _ = Topic.objects.get_or_create(name=topic_name)
            room = form.save(commit=False)
            room.host = request.user
            room.topic = topic
            room.save()
            messages.success(request, 'Room created successfully.')
            return redirect('room', pk=room.id)
        else:
            messages.error(request, 'Please correct the errors below.')

    topics = Topic.objects.all()
    context = {
        'form': form,
        'topics': topics,
        'topic_name': topic_name,
        'topic_error': topic_error,
    }
    return render(request, 'base/room_form.html', context)


@login_required(login_url='login')
def updateRoom(request, pk):
    room = get_object_or_404(Room, id=pk)

    if request.user != room.host:
        return HttpResponse('You are not allowed here!!', status=403)

    form = RoomForm(instance=room)
    topic_name = room.topic.name if room.topic else ''
    topic_error = ''

    if request.method == 'POST':
        topic_name = (request.POST.get('topic') or '').strip()
        form = RoomForm(request.POST, instance=room)

        if not topic_name:
            topic_error = 'Topic is required.'
            messages.error(request, 'Please enter a topic for the room.')
        elif form.is_valid():
            topic, _ = Topic.objects.get_or_create(name=topic_name)
            updated_room = form.save(commit=False)
            updated_room.topic = topic
            updated_room.save()
            messages.success(request, 'Room updated successfully.')
            return redirect('room', pk=room.id)
        else:
            messages.error(request, 'Please correct the errors below.')

    topics = Topic.objects.all()
    context = {
        'form': form,
        'topics': topics,
        'room': room,
        'topic_name': topic_name,
        'topic_error': topic_error,
        'page': 'update',
    }
    return render(request, 'base/room_form.html', context)


@login_required(login_url='login')
def deleteRoom(request, pk):
    room = get_object_or_404(Room, id=pk)

    if request.user != room.host:
        return HttpResponse('You are not allowed here!!', status=403)

    if request.method == 'POST':
        room.delete()
        messages.success(request, 'Room deleted successfully.')
        return redirect('home')

    context = {'obj': room}
    return render(request, 'base/delete.html', context)


@login_required(login_url='login')
def deleteMessage(request, pk):
    message = get_object_or_404(Message, id=pk)

    if request.user != message.user:
        return HttpResponse('You are not allowed to delete this message!!', status=403)

    if request.method == 'POST':
        room_id = message.room.id
        message.delete()
        messages.success(request, 'Message deleted successfully.')
        return redirect('room', pk=room_id)

    context = {'obj': message}
    return render(request, 'base/delete.html', context)


@login_required(login_url='login')
def updateUser(request):
    user = request.user
    form = UserForm(instance=user)

    if request.method == 'POST':
        form = UserForm(request.POST, request.FILES, instance=user)
        if form.is_valid():
            updated_user = form.save(commit=False)
            updated_user.username = updated_user.username.strip().lower()
            if updated_user.email:
                updated_user.email = updated_user.email.strip().lower()
            updated_user.save()
            messages.success(request, 'Profile updated successfully.')
            return redirect('user-profile', pk=user.id)
        else:
            messages.error(request, 'Please correct the errors below.')

    context = {'form': form}
    return render(request, 'base/update-user.html', context)


def topicsPage(request):
    q = (request.GET.get('q') or '').strip()
    topics = Topic.objects.filter(name__icontains=q)
    context = {'topics': topics, 'q': q}
    return render(request, 'base/topics.html', context)


def activitiesPage(request):
    activities = Message.objects.all().order_by('-updated')
    context = {'activities': activities}
    return render(request, 'base/activity.html', context)
