import requests
import time
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync
from .models import APIEndpoint, APILog, Alert


def check_api(endpoint):
    """یه API رو چک کن"""
    
    start_time = time.time()
    
    try:
        response = requests.get(endpoint.url, timeout=10)
        response_time = (time.time() - start_time) * 1000
        
        log = APILog.objects.create(
            endpoint=endpoint,
            status='success' if response.ok else 'error',
            status_code=response.status_code,
            response_time=response_time,
        )
        
        print(f"✓ {endpoint.name}: {response.status_code} - {response_time:.0f}ms")
        
        # ارسال به WebSocket
        send_to_websocket(endpoint, log)
        
        if not response.ok:
            Alert.objects.create(
                endpoint=endpoint,
                level='warning',
                message=f"API {endpoint.name} returned {response.status_code}"
            )
        
        return log
        
    except requests.Timeout:
        response_time = (time.time() - start_time) * 1000
        
        log = APILog.objects.create(
            endpoint=endpoint,
            status='timeout',
            response_time=response_time,
            error_message='Request timed out'
        )
        
        send_to_websocket(endpoint, log)
        
        Alert.objects.create(
            endpoint=endpoint,
            level='critical',
            message=f"API {endpoint.name} timed out"
        )
        
        print(f"✗ {endpoint.name}: Timeout")
        return log
        
    except Exception as e:
        response_time = (time.time() - start_time) * 1000
        
        log = APILog.objects.create(
            endpoint=endpoint,
            status='error',
            response_time=response_time,
            error_message=str(e)
        )
        
        send_to_websocket(endpoint, log)
        
        Alert.objects.create(
            endpoint=endpoint,
            level='critical',
            message=f"API {endpoint.name} error: {str(e)}"
        )
        
        print(f"✗ {endpoint.name}: {e}")
        return log


def send_to_websocket(endpoint, log):
    """ارسال لاگ به WebSocket"""
    channel_layer = get_channel_layer()
    
    async_to_sync(channel_layer.group_send)(
        'monitor',
        {
            'type': 'send_log',
            'data': {
                'endpoint': endpoint.name,
                'status': log.status,
                'status_code': log.status_code,
                'response_time': round(log.response_time, 0),
                'time': log.checked_at.strftime('%H:%M:%S'),
            }
        }
    )


def check_all_apis():
    """همه API ها رو چک کن"""
    
    endpoints = APIEndpoint.objects.filter(is_active=True)
    
    print(f"\n{'='*50}")
    print(f"Checking {endpoints.count()} APIs...")
    print('='*50)
    
    for endpoint in endpoints:
        check_api(endpoint)
    
    print(f"{'='*50}\n")