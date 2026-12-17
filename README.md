# f25_team_20

Repository for the Sippin project (f25 Team 20).

## Features

- Café discovery with custom user profiles and onboarding quiz.
- Google Places integration for café data, photos, and live status updates.
- Collaborative real-time chat lounge powered by Django Channels.



## Installation Steps

### 1. Clone & Enter Directory
```bash
git clone https://github.com/[your-username]/f25_team_20.git
cd f25_team_20
```

### 2. Virtual Environment
```bash
python3 -m venv venv
source venv/bin/activate  # Mac/Linux
# or: venv\Scripts\activate  # Windows
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Database Setup
```bash
python manage.py migrate
```

### 5. Run Server
```bash
python manage.py runserver
```

### 6. Open Browser
Visit: http://127.0.0.1:8000/
