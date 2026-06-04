# AI Resume Analyzer

An AI-powered resume analysis platform built with Django, Natural Language Processing (NLP), and Machine Learning.

GitHub Repository:
https://github.com/Atsehzenubiambu/ai-resume-analyzer

## Features

* Resume parsing and analysis
* ATS compatibility scoring
* Skill matching and gap detection
* AI-powered feedback and recommendations
* Job description comparison
* Semantic similarity analysis
* Real-time progress updates via WebSockets
* User profile management
* Modern responsive dashboard

## Project Structure

```text
ai-resume-analyzer/
├── ai_resume_analyzer/
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
│
├── resume_analyzer/
│   ├── ai_engine.py
│   ├── file_processor.py
│   ├── consumers.py
│   ├── routing.py
│   ├── models.py
│   ├── views.py
│   ├── urls.py
│   ├── serializers/
│   ├── services/
│   └── migrations/
│
├── templates/
│   └── resume_analyzer/
│
├── media/
│   └── resumes/
│
├── manage.py
├── requirements.txt
├── README.md
└── .gitignore
```
# Installation

## Step 1: Clone the Repository

```bash
git clone https://github.com/Atsehzenubiambu/ai-resume-analyzer.git
cd ai-resume-analyzer
```

## Step 2: Create a Virtual Environment

```bash
python3 -m venv venv
```

## Step 3: Activate the Virtual Environment

### Linux/macOS

```bash
source venv/bin/activate
```

### Windows

```bash
venv\Scripts\activate
```

## Step 4: Upgrade pip

```bash
pip install --upgrade pip
```

## Step 5: Install Dependencies

```bash
pip install -r requirements.txt
```

## Step 6: Download spaCy Language Model

```bash
python -m spacy download en_core_web_sm
```

## Step 7: Download NLTK Resources

```bash
python -m nltk.downloader punkt
python -m nltk.downloader stopwords
python -m nltk.downloader wordnet
```

## Step 8: Configure Environment Variables if any is required

Create a `.env` file in the project root:

```env
DEBUG=True
SECRET_KEY=your-secret-key
ALLOWED_HOSTS=localhost,127.0.0.1
REDIS_URL=redis://localhost:6379/0
```

## Step 9: Apply Database Migrations

```bash
python manage.py migrate
```

## Step 10: Create an Admin User (Optional) to acces django admin panel

```bash
python manage.py createsuperuser
```

## Step 11: Run the Development Server

```bash
python manage.py runserver
```

Open:

```
http://127.0.0.1:8000
```
# ai-resume-analyzer
