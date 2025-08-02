# todo_app/views.py
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from .models import Todo
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from django.contrib import messages

def register_view(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        User.objects.create_user(username=username, password=password)
        return redirect('login')
    return render(request, 'register.html')

def login_view(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect('home')
        else:
            messages.error(request, "Invalid credentials! You may need to register first.")
            return redirect('login')
    return render(request, 'login.html')

def logout_view(request):
    logout(request)
    return redirect('login')


@login_required
def home(request):
    todos = Todo.objects.filter(user=request.user).order_by('due_date')

    # Get filter from query params
    status = request.GET.get('status')
    priority = request.GET.get('priority')

    if status == 'completed':
        todos = todos.filter(completed=True)
    elif status == 'pending':
        todos = todos.filter(completed=False)

    if priority in ['Low', 'Medium', 'High']:
        todos = todos.filter(priority=priority)

    return render(request, 'home.html', {'todos': todos})

@login_required
def add_todo(request):
    if request.method == 'POST':
        title = request.POST['title']
        description = request.POST['description']
        due_date = request.POST['due_date']
        priority = request.POST['priority']
        Todo.objects.create(
            user=request.user,
            title=title,
            description=description,
            due_date=due_date,
            priority=priority
        )
    return redirect('home')
@login_required
def edit_todo(request, id):
    todo = Todo.objects.get(id=id, user=request.user)
    if request.method == 'POST':
        todo.title = request.POST['title']
        todo.description = request.POST['description']
        todo.due_date = request.POST['due_date']
        todo.priority = request.POST['priority']
        todo.completed = 'completed' in request.POST
        todo.save()
        return redirect('home')
    return render(request, 'edit.html', {'todo': todo})

@login_required
def delete_todo(request, id):
    todo = Todo.objects.get(id=id, user=request.user)
    todo.delete()
    return redirect('home')

