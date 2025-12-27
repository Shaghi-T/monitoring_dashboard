# Real-time API & Log Monitoring Dashboard

A real-time monitoring system using Django Channels and WebSocket. Live dashboard with Chart.js for visualizing API performance metrics.

## Features

- Real-time log streaming via WebSocket
- Live dashboard with Chart.js visualizations
- API response time tracking
- Error rate monitoring
- Automated alerts for API failures
- Background log aggregation with Celery

## Tech Stack

- Python 3.11
- Django 5
- Django Channels
- WebSocket
- Celery
- Redis
- Chart.js

## Installation

1. Clone the repository:
```bash
git clone https://github.com/Shaghi-T/monitoring-dashboard.git
cd monitoring-dashboard
```

2. Create virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Start Redis (using Docker):
```bash
docker-compose up -d
```

5. Run migrations:
```bash
python manage.py migrate
```

6. Start Django server:
```bash
python manage.py runserver
```

7. Start Celery worker (new terminal):
```bash
celery -A config worker -l info
```

8. Open dashboard:
```
http://localhost:8000/dashboard/
```

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | /logs/ | List all API logs |
| GET | /logs/stats/ | Get statistics (total, errors, avg time) |
| GET | /alerts/ | List all alerts |
| POST | /alerts/mark_all_read/ | Mark all alerts as read |
| WS | /ws/dashboard/ | WebSocket for live updates |

## Project Structure

```
monitoring-dashboard/
├── config/
│   ├── settings.py
│   ├── urls.py
│   ├── celery.py
│   └── asgi.py          # ASGI config for WebSocket
├── monitor/
│   ├── models.py        # APILog, Alert
│   ├── serializers.py
│   ├── views.py
│   ├── urls.py
│   ├── tasks.py         # Celery tasks
│   ├── consumers.py     # WebSocket handlers
│   └── routing.py       # WebSocket URLs
├── templates/
│   └── dashboard.html   # Chart.js dashboard
├── docker-compose.yml
├── manage.py
└── requirements.txt
```

## WebSocket Connection

```javascript
const socket = new WebSocket('ws://localhost:8000/ws/dashboard/');

socket.onmessage = function(event) {
    const data = JSON.parse(event.data);
    // Update dashboard with new data
};
```

## Configuration

### Django Channels Settings (settings.py)
```python
ASGI_APPLICATION = 'config.asgi.application'

CHANNEL_LAYERS = {
    'default': {
        'BACKEND': 'channels_redis.core.RedisChannelLayer',
        'CONFIG': {
            'hosts': [('localhost', 6379)],
        },
    },
}
```

## Author

Shaghayegh Tamouk
