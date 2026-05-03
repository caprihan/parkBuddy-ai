# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Development Commands

### Running the Application
```bash
# Local development with Flask
flask run
# Or run directly with Python
python app.py

# Using Docker (recommended)
docker build -t parkbuddy-ai .
docker run -p 5000:5000 -v $(pwd):/app parkbuddy-ai
```

### Dependencies
```bash
# Install dependencies
pip install -r requirements.txt

# Create virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

## Application Architecture

### Core Structure
- **Flask App**: Main application in `app.py` with blueprint-based routing
- **Blueprints**: Organized into `routes/` directory:
  - `auth.py`: Authentication and JWT handling
  - `parking.py`: Parking lot management endpoints
  - `signs.py`: AI-powered parking sign analysis using OpenAI Vision API
- **Services**: Business logic in `services/` directory matching route structure
- **Models**: SQLAlchemy models in `models/` directory
- **Database**: SQLAlchemy session management in `db/session.py`

### Key Features
- **AI Sign Analysis**: Uses OpenAI GPT-4 Vision API to analyze parking signs with timezone-aware Melbourne time handling
- **OCI Integration**: Downloads images from Oracle Cloud Infrastructure Object Storage using Instance Principals authentication
- **JWT Authentication**: Protected routes with JWT token validation
- **Caching**: Flask-Caching with simple in-memory cache
- **Swagger Documentation**: Auto-generated API docs at `/apidocs`

### Configuration
- **Environment Variables**: Loaded via `python-dotenv` from `.env` file
- **Config Files**: JSON configuration in `config.json`
- **Key Variables**: 
  - `OPENAI_API_KEY`: Required for AI sign analysis
  - `OCI_NAMESPACE`, `OCI_BUCKET_NAME`: For OCI Object Storage
  - `DATABASE_URI`: SQLAlchemy database connection
  - `SECRET_KEY`: Flask security

### API Endpoints
- `/health`: Application health check
- `/signs/read_sign`: AI-powered parking sign analysis (requires auth)
- `/login`: JWT authentication
- `/protected`: Example protected route
- `/apidocs`: Swagger UI documentation

### Time Handling
The application is specifically designed for Melbourne, Australia and uses `pytz` for timezone-aware datetime handling with `Australia/Melbourne` timezone.

### Dependencies
Key libraries: Flask, OpenAI (langchain_openai), OCI SDK, SQLAlchemy, PyJWT, Flask-CORS, Flasgger (Swagger), Flask-Caching, pytz

## Additional Instructions
1. First think through the problem, read the codebase for relevant files, and write a plan to tasks/todo.md.
2. The plan should have a list of todo items that you can check off as you complete them
3. Before you begin working, check in with me and I will verify the plan.
4. Then, begin working on the todo items, marking them as complete as you go.
5. Please every step of the way just give me a high level explanation of what changes you made
6. Make every task and code change you do as simple as possible. We want to avoid making any massive or complex changes. Every change should impact as little code as possible. Everything is about simplicity.
7. Finally, add a review section to the [todo.md](http://todo.md/) file with a summary of the changes you made and any other relevant information.
8. Always think like a Senior Developer when debugging or coding.
9. Always think like a Senior Python developer.
10. Always think like an experienced Cloud Architect when addressing anything relating to the design or architecture of the application
11. Always refer to the official sources of information for each library on the internet.
12. Cite your sources in your analysis.
13. Do not assume anything. Always seek clarifications if needed.