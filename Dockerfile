# Use official Python image
FROM python:3.11-slim

# Set the working directory inside the container
WORKDIR /app

# Build-time Arguments
# These can be passed during the 'docker build' command (e.g., --build-arg OCI_BUCKET_NAME={{ secrets.OCI_BUCKET_NAME }})
ARG OCI_BUCKET_NAME_ARG
ARG OCI_NAMESPACE_ARG

# Set runtime Environment Variables for the application
# These will take values from the _ARG variables if provided at build time.
# They can be overridden when running the container (e.g., docker run -e PARKBUDDY_AI_URL=...)
ENV OCI_BUCKET_NAME=${OCI_BUCKET_NAME_ARG}
ENV OCI_NAMESPACE=${OCI_NAMESPACE_ARG}

# Install system dependencies (optional if needed for packages)
RUN apt-get update && apt-get install -y gcc libffi-dev git

# Copy only the requirements first to leverage Docker cache
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the app
COPY . .

# Expose Flask's default port
EXPOSE 5000

# Set environment variable if needed
ENV FLASK_ENV=production

# Add these environment variables for debug build
ENV LOG_LEVEL=DEBUG
ENV LOG_FORMAT=detailed

# Command to run the app
CMD ["python", "app.py"]
