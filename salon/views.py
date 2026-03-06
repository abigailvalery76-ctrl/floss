from django.shortcuts import render, redirect
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django_daraja.mpesa.core import MpesaClient
from .models import Service, Appointment, Payment
import json

def home(request):
    services = Service.objects.all()
    return render(request, 'salon/home.html', {'services': services})

def book_appointment(request):
    if request.method == 'POST':
        customer_name = request.POST['customer_name']
        phone = request.POST['phone']
        service_id = request.POST['service']
        date = request.POST['date']
        service = Service.objects.get(id=service_id)
        appointment = Appointment.objects.create(
            customer_name=customer_name,
            phone=phone,
            service=service,
            date=date
        )
        # Create payment
        payment = Payment.objects.create(
            appointment=appointment,
            amount=service.price
        )
        # Initiate STK Push
        cl = MpesaClient()
        phone_number = phone  # assuming format 254...
        amount = int(service.price)
        account_reference = f"Appointment {appointment.id}"
        transaction_desc = f"Payment for {service.name}"
        callback_url = request.build_absolute_uri('/mpesa/callback/')
        response = cl.stk_push(phone_number, amount, account_reference, transaction_desc, callback_url)
        payment.transaction_id = response['CheckoutRequestID']
        payment.save()
        return JsonResponse({'message': 'STK Push initiated', 'checkout_request_id': response['CheckoutRequestID']})
    services = Service.objects.all()
    return render(request, 'salon/book.html', {'services': services})

@csrf_exempt
def mpesa_callback(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        # Process the callback
        # Assuming the callback has stkCallback
        stk_callback = data.get('stkCallback', {})
        checkout_request_id = stk_callback.get('CheckoutRequestID')
        result_code = stk_callback.get('ResultCode')
        if result_code == 0:
            # Success
            callback_metadata = stk_callback.get('CallbackMetadata', {}).get('Item', [])
            transaction_id = None
            for item in callback_metadata:
                if item['Name'] == 'MpesaReceiptNumber':
                    transaction_id = item['Value']
                    break
            if transaction_id:
                payment = Payment.objects.get(transaction_id=checkout_request_id)
                payment.status = 'completed'
                payment.transaction_id = transaction_id
                payment.save()
        else:
            # Failed
            payment = Payment.objects.get(transaction_id=checkout_request_id)
            payment.status = 'failed'
            payment.save()
        return JsonResponse({'ResultCode': 0, 'ResultDesc': 'Accepted'})
    return JsonResponse({'error': 'Invalid request'})
