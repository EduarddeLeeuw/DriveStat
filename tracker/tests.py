from django.test import TestCase
from django.contrib.auth.models import User
from .models import Vehicle, Refuel
from .views import get_period_stats

class DriveStatTests(TestCase):
    def setUp(self):#create two users and one vehicle
        self.user_one = User.objects.create_user(username='userone', password='userone')
        self.user_two = User.objects.create_user(username='usertwo', password='usertwo')
        self.vehicle_user_one = Vehicle.objects.create(owner=self.user_one, model_name='BMW 1 series', vehicle_type='CAR', year=2020, engine_type='GAS')

    def testIdor(self):#somebody should not be able to view vehicles from other users
        self.client.login(username='usertwo', password='usertwo')
        response = self.client.get(f'/dashboard/?vehicle_id={self.vehicle_user_one.id}')
        self.assertEqual(response.status_code, 404)

    def testUserAddVehicle(self):#if you add a vehicle it should store it correctly
        self.client.login(username='usertwo', password='usertwo')
        response = self.client.post('/add-vehicle/', {
            'model_name': 'Fiat Multipla',
            'vehicle_type': 'CAR',
            'year': 2020,
            'engine_type': 'GAS'
        }, follow=True)
        self.assertEqual(Vehicle.objects.filter(owner=self.user_two).count(), 1)
