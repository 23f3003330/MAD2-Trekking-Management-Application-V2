# Trekking Management Application - V2

a trek booking app with 3 roles - admin, trek staff and trekker.
backend is flask api, frontend is vue 3. celery + redis for background jobs and caching.

## requirements
- python 3.12
- node 20+
- redis
- mailhog

## setup

```
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

```
cd frontend
npm install
```

## run

open 6 terminals:

```
redis-server
mailhog
```

backend folder (with venv active):
```
python app.py
celery -A tasks.celery worker --pool=solo -l info
celery -A tasks.celery beat -l info
```

frontend folder:
```
npm run dev
```

app: http://localhost:5173
mails: http://localhost:8025

## admin login
- email: admin@trek.com
- password: admin123

admin is created automatically when the app starts. staff are added by admin, trekkers register themselves.
