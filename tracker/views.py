from django.shortcuts import render, get_object_or_404
from rest_framework import status, permissions, renderers
from rest_framework.response import Response
from rest_framework.decorators import api_view, permission_classes, renderer_classes
from django.contrib.auth.decorators import login_required
from .models import Vehicle, Refuel, Trip
from .serializers import VehicleSerializer
from django.db.models import Sum, Avg, Count
from django.db.models.functions import TruncWeek, TruncMonth, TruncYear
from django.utils import timezone
from .forms import RefuelForm, VehicleForm
from django.shortcuts import redirect

def get_period_stats(all_refuels, selected_refuels):
    if not selected_refuels.exists():
        return None, 0, 0
    first_refuel = selected_refuels.first()
    last_refuel = selected_refuels.last()
    prev_refuel = all_refuels.filter(odo__lt=first_refuel.odo).last()

    if prev_refuel:
         total_distance = last_refuel.odo - prev_refuel.odo
         used_fuel = float(selected_refuels.aggregate(Sum('quantity'))['quantity__sum'] or 0)
         cost = selected_refuels.aggregate(Sum('cost'))['cost__sum'] or 0

    else:
        if selected_refuels.count() < 2:
            return None, 0, 0
        else:
            total_distance = last_refuel.odo - first_refuel.odo
            total_fuel = selected_refuels.aggregate(Sum('quantity'))['quantity__sum'] or 0
            used_fuel = float(total_fuel) - float(first_refuel.quantity) #first refuel should be deleted as this was for the previous ride
            first_refuel_cost = first_refuel.cost or 0
            selected_fuel_sum = selected_refuels.aggregate(Sum('cost'))['cost__sum'] or 0
            cost = selected_fuel_sum - first_refuel_cost
    if total_distance <= 0 or used_fuel <= 0:
         return None, 0, 0
    avg_consumption = total_distance / used_fuel
    return round(avg_consumption, 2), total_distance, round(cost, 2)

def get_refuel_interval(all_refuels, selected_refuels):
    x_axis = []
    y_axis = []
    if not selected_refuels.exists():
         return x_axis, y_axis
    list_selected_refuels = list(selected_refuels)
    first_refuel = list_selected_refuels[0]
    prev_refuel = all_refuels.filter(odo__lt=first_refuel.odo).last()

    if prev_refuel:
        x_axis.append(list_selected_refuels[0].date.strftime('%d-%m'))
        distance = list_selected_refuels[0].odo - prev_refuel.odo
        quantity = float(list_selected_refuels[0].quantity)
        if distance <= 0 or quantity <= 0:
            y_axis.append(0)
        else:
            y_axis.append(round(distance / quantity, 2))

    for r in range(len(list_selected_refuels) - 1):
         last_odo = list_selected_refuels[r].odo
         distance = list_selected_refuels[r+1].odo - last_odo
         quantity = float(list_selected_refuels[r+1].quantity)
         if distance <= 0 or quantity <= 0:
            y_axis.append(0)
         else:
            y_axis.append(round(distance / quantity, 2))

         x_axis.append(list_selected_refuels[r+1].date.strftime('%d-%m'))
         
    return x_axis, y_axis

# Create your views here.
@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def rest_get_vehicle(request, vehicle_id):
    try:
        vehicle = Vehicle.objects.get(pk=vehicle_id)
        if vehicle.owner != request.user:
                    return Response({'error': 'You do not have permission to view this vehicle!'}, status=status.HTTP_403_FORBIDDEN)
        serializer = VehicleSerializer(vehicle)
        return Response(serializer.data)
    except Vehicle.DoesNotExist:
        return Response({'error': 'Vehicle not found.'}, status=status.HTTP_404_NOT_FOUND)

def home(request):
      return render(request, 'index.html')

@login_required
def dashboard(request):
    vehicles = Vehicle.objects.filter(owner=request.user)
    vehicle_form = VehicleForm()
    vehicle_id = request.GET.get('vehicle_id')
    period = request.GET.get('period') or 'year'
    view_mode = request.GET.get('view_mode') or 'trip'
    if vehicle_id:
        selected_vehicle = get_object_or_404(Vehicle, pk=vehicle_id, owner=request.user)
    else:
         selected_vehicle = vehicles.first()
    all_refuels = Refuel.objects.filter(vehicle=selected_vehicle).order_by('odo')
    today = timezone.now().date()
    if period == 'year':
        selected_refuels = Refuel.objects.filter(vehicle=selected_vehicle, date__year=today.year).order_by('odo')
        selected_trips = Trip.objects.filter(vehicle=selected_vehicle, datetime_end__year=today.year).order_by('odo_end')
    elif period == 'month':
        selected_refuels = Refuel.objects.filter(vehicle=selected_vehicle, date__year=today.year, date__month=today.month).order_by('odo')
        selected_trips = Trip.objects.filter(vehicle=selected_vehicle, datetime_end__year=today.year, datetime_end__month=today.month).order_by('odo_end')
    else:
        iso_year, iso_week, _ = today.isocalendar()
        selected_refuels = Refuel.objects.filter(vehicle=selected_vehicle, date__iso_year=iso_year, date__week=iso_week).order_by('odo')
        selected_trips = Trip.objects.filter(vehicle=selected_vehicle, datetime_end__iso_year=iso_year, datetime_end__week=iso_week).order_by('odo_end')

    if view_mode == 'trip':
        x_axis = [t.datetime_end.strftime('%d-%m') for t in selected_trips]
        y_axis = [float(t.odo_end - t.odo_start) for t in selected_trips]
    else:
        refuel_results = get_refuel_interval(all_refuels, selected_refuels)
        x_axis = refuel_results[0]
        y_axis = refuel_results[1]

    if request.method == 'POST' and selected_vehicle:
        form=RefuelForm(request.POST)
        if form.is_valid():
            new_refuel = form.save(commit=False)
            new_refuel.vehicle = selected_vehicle
            new_refuel.save()
            return redirect(f'/dashboard/?vehicle_id={selected_vehicle.id}')
    else: form=RefuelForm()


    last_refuel = Refuel.objects.filter(vehicle=selected_vehicle).order_by('odo').last()
    last_fuel_cost = 0
    if last_refuel and last_refuel.quantity > 0:
        last_fuel_cost = last_refuel.cost / last_refuel.quantity
    total_stats = get_period_stats(all_refuels, all_refuels)
    selected_stats = get_period_stats(all_refuels, selected_refuels)
    vehicle_data = {
        'vehicles': vehicles,
        'selected_vehicle': selected_vehicle,
        'all_avg_consumption': total_stats[0],
        'total_distance': total_stats[1],
        'total_cost': total_stats[2],
        'selected_avg_consumption': selected_stats[0],
        'selected_total_distance': selected_stats[1],
        'selected_total_cost': selected_stats[2],
        'period': period,
        'view_mode': view_mode,
        'x_axis': x_axis,
        'y_axis': y_axis,
        'last_fuel_cost': last_fuel_cost,
        'form': form,
        'vehicle_form': vehicle_form,
    }
    return render(request, 'dashboard.html', vehicle_data)

@login_required
def add_vehicle(request):
    if request.method == "POST":
        form=VehicleForm(request.POST)
        if form.is_valid():
            new_vehicle = form.save(commit=False)
            new_vehicle.owner = request.user
            new_vehicle.save()
            return redirect(f'/dashboard/?vehicle_id={new_vehicle.id}')
        else:
            vehicles = Vehicle.objects.filter(owner=request.user)
            return render(request, 'dashboard.html', {
                'vehicles': vehicles,
                'vehicle_form': form,
            })
    else:
        return redirect('dashboard')
