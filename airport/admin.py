from django.contrib import admin
from .models import Flight, Ticket  

@admin.register(Flight)
class FlightAdmin(admin.ModelAdmin):
    list_display = ('id','departure','destination','date','departure_time','arrival_time','gate','status')
    list_filter = ('departure','destination','status','date')

@admin.register(Ticket)
class TicketAdmin(admin.ModelAdmin):
    list_display = ('user','flight','date','seat_number','seat_class','price')
    list_filter = ('seat_class','date')