from django.shortcuts import render
from django.http import JsonResponse
from .models import APIEndpoint, APILog, Alert
from .consumers import MonitorConsumer
import requests
import time
import asyncio


def dashboard(request):
    endpoints = APIEndpoint.objects.filter(is_active=True)
    alerts = Alert.objects.filter(is_read=False)[:5]
    
    return render(request, 'monitor/dashboard.html', {
        'endpoints': endpoints,
        'alerts': alerts,
    })


def api_stats(request):
    logs = APILog.objects.order_by('-checked_at')[:50]
    
    data = {
        'labels': [],
        'response_times': [],
        'statuses': [],
    }
    
    for log in reversed(logs):
        data['labels'].append(log.checked_at.strftime('%H:%M:%S'))
        data['response_times'].append(log.response_time)
        data['statuses'].append(log.status)
    
    return JsonResponse(data)


def check_now(request):
    """چک کردن API و ارسال به WebSocket"""
    
    endpoints = APIEndpoint.objects.filter(is_active=True)
    results = []
    
    for endpoint in endpoints:
        start_time = time.time()
        
        try:
            response = requests.get(endpoint.url, timeout=10)
            response_time = (time.time() - start_time) * 1000
            status = 'success' if response.ok else 'error'
            status_code = response.status_code
            error_message = ''
        except requests.Timeout:
            response_time = (time.time() - start_time) * 1000
            status = 'timeout'
            status_code = None
            error_message = 'Timeout'
        except Exception as e:
            response_time = (time.time() - start_time) * 1000
            status = 'error'
            status_code = None
            error_message = str(e)
        
        # ذخیره لاگ
        log = APILog.objects.create(
            endpoint=endpoint,
            status=status,
            status_code=status_code,
            response_time=response_time,
            error_message=error_message
        )
        
        # ارسال به WebSocket
        data = {
            'endpoint': endpoint.name,
            'status': status,
            'status_code': status_code,
            'response_time': round(response_time, 0),
            'time': log.checked_at.strftime('%H:%M:%S'),
        }
        
        # ارسال به همه کاربران متصل
        for conn in MonitorConsumer.connections:
            asyncio.run(conn.send(text_data=__import__('json').dumps(data)))
        
        results.append({
            'endpoint': endpoint.name,
            'status': status,
            'response_time': round(response_time, 0)
        })
    
    return JsonResponse({'results': results})