# ParkBuddy AI

ParkBuddy AI is a Flask-based application that helps users find parking availability information and manage parking lot data using AI capabilities.

## Quick Start

```bash
# 1. Configure secrets
cp .env.example .env
# then edit .env and fill in real values (OPENAI_API_KEY, JWT_SECRET, VALID_USERS_JSON, OCI_*)

# 2. Run locally
pip install -r requirements.txt
python app.py

# Or with Docker
docker build -t parkbuddy-ai .
docker run --env-file .env -p 5000:5000 parkbuddy-ai
```

## Documentation

📚 **[Complete Documentation](docs/README.md)** - Detailed setup, features, and API documentation

🤖 **[Development Guide](docs/CLAUDE.md)** - Development guidance for Claude Code

## Environment Configuration

### Logging
- `LOG_LEVEL`: DEBUG, INFO, WARNING, ERROR, CRITICAL (default: INFO)
- `LOG_FORMAT`: standard, detailed (default: standard)
- `LOG_FILE`: Optional file logging path

### Application
- `OPENAI_API_KEY` *(required)*: API key for OpenAI Vision (sign analysis).
- `JWT_SECRET` *(required)*: Secret used to sign JWTs. Generate with `python -c "import secrets; print(secrets.token_urlsafe(48))"`.
- `VALID_USERS_JSON` *(required)*: JSON map of `{username: werkzeug-pbkdf2-hash}`. Generate hashes with `python -c "from werkzeug.security import generate_password_hash; print(generate_password_hash('your-password'))"`.
- `OCI_NAMESPACE`: Oracle Cloud Infrastructure namespace.
- `OCI_BUCKET_NAME`: OCI Object Storage bucket name.

See [.env.example](.env.example) for the full template. **Never commit `.env`.**

## API Documentation

Once running, visit `/apidocs` for interactive Swagger documentation.

## Key Features

- 🚗 AI-powered parking sign analysis using OpenAI GPT-4 Vision
- 🌏 Melbourne-specific timezone handling
- 🔐 JWT authentication
- ☁️ Oracle Cloud Infrastructure integration
- 📊 Real-time parking bay status from Melbourne Open Data

---

*For detailed information, please see the [complete documentation](docs/README.md).*