from django.db import models
from django.contrib.auth.models import User
import random
from django.db import models
from django.contrib.auth.models import User
import random
from datetime import datetime, date, timedelta



class Passenger(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    phone = models.CharField(max_length=20, blank=True)
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True)

    def __str__(self):
        return self.user.username


class Flight(models.Model):
    departure = models.CharField(max_length=100, default="Lviv")
    destination = models.CharField(max_length=100, default="Kyiv")
    date = models.DateField(null=True, blank=True)  # окрема дата
    departure_time = models.TimeField(null=True, blank=True)
    arrival_time = models.TimeField(null=True, blank=True)
    flight_number = models.CharField(max_length=10, blank=True)
    gate = models.CharField(max_length=5, blank=True)
    status = models.CharField(max_length=20, choices=(
        ('BOARDING','BOARDING'),
        ('DELAYED','DELAYED'),
        ('CANCELED','CANCELED'),
    ), default='BOARDING')

    def save(self, *args, **kwargs):
        if not self.flight_number:
            self.flight_number = f"AC {random.randint(1000, 9999)}"
        if not self.gate:
            self.gate = f"{random.choice('ABCDEFGH')}{random.randint(1,30)}"
        super().save(*args, **kwargs)

    def duration(self):
        if self.departure_time and self.arrival_time:
            dt = datetime.combine(date.today(), self.arrival_time) - datetime.combine(date.today(), self.departure_time)
            hours = dt.seconds // 3600
            minutes = (dt.seconds % 3600) // 60
            return f"{hours}h {minutes}m"
        return "N/A"

    def __str__(self):
        return f"{self.departure} → {self.destination} ({self.date})"


class Ticket(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    flight = models.ForeignKey(Flight, on_delete=models.CASCADE)
    date = models.DateField(default=date.today)
    seat_number = models.CharField(max_length=5, default='A1')
    seat_class = models.CharField(max_length=20)
    price = models.IntegerField(default=0)

    def __str__(self):
        return f"{self.user.username} - {self.flight}"
