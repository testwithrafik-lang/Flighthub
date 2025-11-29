from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from .models import Flight, Ticket, Passenger 
from django.http import HttpResponse
from django.utils.timezone import now, localtime, localdate
from reportlab.pdfgen import canvas
import random
from django.contrib.auth.decorators import login_required
from datetime import datetime, date, timedelta
from django.contrib import messages
import re 


EMAIL_REGEX = re.compile(r'^[a-zA-Z0-9._-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,6}$')


def home(request):
    today = localdate()
    flights = Flight.objects.filter(date=today).order_by('date', 'departure_time')
    
    tickets_count = Ticket.objects.filter(user=request.user).count() if request.user.is_authenticated else 0

    context = {
        'flights': flights,
        'today': today,
        'tickets_count': tickets_count
    }
    return render(request, 'airport/home.html', context)



def login_view(request):
    if request.method == 'POST':

        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect('home')
        else:
            messages.error(request, "Невірний логін або пароль")
    return render(request, 'airport/login.html')



def logout_view(request):
    logout(request)
    return redirect('home')



def register_view(request):
    if request.method == 'POST':
        first_name = request.POST.get('first_name', '').strip()
        last_name = request.POST.get('last_name', '').strip()
        middle_name = request.POST.get('middle_name', '').strip()
        username = request.POST.get('username', '').strip() 
        email = request.POST.get('email', '').strip() 
        phone = request.POST.get('phone', '').strip()
        password = request.POST.get('password')
        password2 = request.POST.get('password2')
        
       
        if not all([username, email, password, password2, first_name, last_name]):
            messages.error(request, "Будь ласка, заповніть всі обов'язкові поля.")
        elif password != password2:
            messages.error(request, "Паролі не співпадають.")
        
       
        elif not EMAIL_REGEX.match(email):
            messages.error(request, "Невірний формат Email. Дозволені лише англійські літери, цифри, '-', '_' та '.'.")
        
        
        elif User.objects.filter(username=username).exists():
            messages.error(request, "Користувач з таким нікнеймом вже існує.")
        
        elif User.objects.filter(email=email).exists():
            messages.error(request, "Користувач з цією поштою вже зареєстрований.")
            
        else:
            
            user = User.objects.create_user(
                username=username, 
                password=password,
                first_name=first_name,
                last_name=last_name,
                email=email 
            )
            user.save()
           
            login(request, user)
            messages.success(request, "Ви успішно зареєструвалися!")
            return redirect('home')
            
    return render(request, 'airport/registration.html')



@login_required 
def buy_step1(request):
    if request.method == 'POST':
        request.session['departure'] = request.POST['departure']
        request.session['destination'] = request.POST['destination']
        return redirect('buy_step2')
    return render(request, 'airport/step1.html')



@login_required 
def buy_step2(request):
    if request.method == 'POST':
        request.session['date'] = request.POST['date']
        return redirect('buy_step3')
    return render(request, 'airport/step2.html')



@login_required
def buy_step3(request):
    departure = request.session.get('departure')
    destination = request.session.get('destination')
    date_str = request.session.get('date')

    if not all([departure, destination, date_str]):
        messages.error(request, "Необхідно обрати маршрут і дату.")
        return redirect('buy_step1')
    
    try:
        flight_date = datetime.strptime(date_str, '%Y-%m-%d').date()
    except ValueError:
        messages.error(request, "Невірний формат дати.")
        return redirect('buy_step2')

    flights = Flight.objects.filter(
        departure__icontains=departure,
        destination__icontains=destination,
        date=flight_date
    ).order_by('departure_time')

    context = {
        'departure': departure,
        'destination': destination,
        'date': flight_date,
        'flights': flights
    }
    return render(request, 'airport/step3_select_flight.html', context)


@login_required
def seats1(request, flight_id): 
    flight = get_object_or_404(Flight, id=flight_id)
   

    if request.method == 'POST':
        seat_number = request.POST['seat']
        seat_class = request.POST['class']
        price = int(request.POST.get('price', 0))
        
        Ticket.objects.create(
            user=request.user,
            flight=flight,
            date=flight.date,
            seat_number=seat_number,
            seat_class=seat_class,
            price=price
        )
        request.session.pop('departure', None)
        request.session.pop('destination', None)
        request.session.pop('date', None)
        messages.success(request, "Квиток успішно куплено!")
        return redirect('purchase_success')
        
    return render(request, 'airport/seats1.html', {'flight': flight})


def purchase_success(request):
    return render(request, 'airport/purchase_success.html')


@login_required
def my_tickets(request):
    tickets = Ticket.objects.filter(user=request.user).order_by('-id')
    
    for ticket in tickets:
        flight = ticket.flight
        if flight.departure_time and flight.arrival_time:
            dep = flight.departure_time
            arr = flight.arrival_time
            
            delta = datetime.combine(date.today(), arr) - datetime.combine(date.today(), dep)
            hours = delta.seconds // 3600
            minutes = (delta.seconds % 3600) // 60
            ticket.duration = f"{hours} год. {minutes} хв."
            
            boarding_dt = datetime.combine(date.today(), dep) - timedelta(minutes=30)
            ticket.boarding_time = boarding_dt.strftime("%H:%M")
        else:
            ticket.duration = "N/A"
            ticket.boarding_time = "N/A"

    context = {'tickets': tickets}
    return render(request, 'airport/my_tickets.html', context)


@login_required
def download_ticket(request, ticket_id):
    ticket = Ticket.objects.get(id=ticket_id, user=request.user)
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="ticket_{ticket.id}.pdf"'
    p = canvas.Canvas(response)
    p.drawString(100, 800, f"Flight: {ticket.flight.departure} → {ticket.flight.destination}")
    p.drawString(100, 780, f"Seat: {ticket.seat_number}")
    p.drawString(100, 760, f"Class: {ticket.seat_class}")
    p.drawString(100, 740, f"Price: {ticket.price} грн")
    p.drawString(100, 720, f"Date: {ticket.date}")
    p.showPage()
    p.save()
    return response


@login_required 
def search_flight(request):
    today = now().date()
    departure = request.GET.get('departure', '').strip()
    destination = request.GET.get('destination', '').strip()
    date_ = request.GET.get('date', '')

    flights = Flight.objects.all()
    if departure:
        flights = flights.filter(departure__icontains=departure)
    if destination:
        flights = flights.filter(destination__icontains=destination)
    if date_:
        flights = flights.filter(date=date_)

    context = {
        'flights': flights,
        'today': today
    }
    return render(request, 'airport/search_flight.html', context)


def flights(request):
    today = localdate()
    all_flights = Flight.objects.filter(date__gte=today).order_by('date', 'departure_time')
    tickets_count = Ticket.objects.filter(user=request.user).count() if request.user.is_authenticated else 0

    context = {
        'flights': all_flights,
        'today': today,
        'tickets_count': tickets_count
    }
    return render(request, "airport/flights.html", context)
