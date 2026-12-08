from django.test import TestCase
from django.contrib.auth.models import User
from .models import Vehicle, Refuel
from .views import get_period_stats
from datetime import date

class DriveStatTests(TestCase):
    def setUp(self):#create two users and one vehicle
        self.user_one = User.objects.create_user(username='userone', password='userone')
        self.user_two = User.objects.create_user(username='usertwo', password='usertwo')
        self.user_three = User.objects.create_user(username='userthree', password='userthree')
        self.vehicle_user_one = Vehicle.objects.create(owner=self.user_one, model_name='BMW 1 series', vehicle_type='CAR', year=2020, engine_type='GAS')
        self.vehicle_user_three = Vehicle.objects.create(owner=self.user_three, model_name='BMW 3 series', vehicle_type='CAR', year=2021, engine_type='GAS')
        
    def testNoLogin(self):#if somebody is logged in and wants to see the dashboard he is redirected to login
        response = self.client.get(f'/dashboard/')
        self.assertRedirects(response, '/accounts/login/?next=/dashboard/')
    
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

    def testUserAddWrongVehicle(self):#if you add a vehicle but forget parts it should give an error. In this case it misses the engine type and the year is below 1800, which is not possible for a car
        self.client.login(username='userthree', password='userthree')
        response = self.client.post('/add-vehicle/', {
            'model_name': 'Volkswagen Beetle',
            'vehicle_type': 'CAR',
            'year': 1700,
        }, follow=True)
        self.assertEqual(response.status_code, 200)
        form = response.context['vehicle_form']
        self.assertTrue(form.errors)
        self.assertIn('engine_type', form.errors)
        self.assertIn('year', form.errors)
        self.assertEqual(Vehicle.objects.filter(owner=self.user_three).count(), 1)

    def testNoRefuels(self):#if you dont enter refuels it should give 0 values
        empty_refuels = Refuel.objects.filter(vehicle=self.vehicle_user_one)
        avg, distance, cost = get_period_stats(empty_refuels, empty_refuels)
        self.assertEqual(avg, None)
        self.assertEqual(distance, 0)
        self.assertEqual(cost, 0)

    def testRealRefuels(self):#if you add refuels it should calculate the correct values
        Refuel.objects.create(vehicle=self.vehicle_user_three, odo=0, quantity=10, cost=10, date = date(2026, 10, 10))
        Refuel.objects.create(vehicle=self.vehicle_user_three, odo=100, quantity=10, cost=10, date = date(2026, 11, 10))
        Refuel.objects.create(vehicle=self.vehicle_user_three, odo=200, quantity=10, cost=10, date = date(2026, 12, 10))
        refuels = Refuel.objects.filter(vehicle=self.vehicle_user_three).order_by('odo')
        avg, distance, cost = get_period_stats(refuels, refuels)
        self.assertEqual(avg, 10)
        self.assertEqual(distance, 200)
        self.assertEqual(cost, 20)