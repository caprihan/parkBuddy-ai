# ParkBuddy AI

ParkBuddy AI is a Flask-based application that helps users find parking availability information and manage parking lot data. It utilizes AI capabilities, likely through Langchain and OpenAI, to provide intelligent parking assistance.

## Features

-   **Parking Availability:** Check real-time or predicted parking availability.
-   **Parking Lot Management:** (Assumed based on typical parking app features - to be confirmed by API endpoints)
    -   Add new parking lots.
    -   Update parking lot information.
    -   Retrieve details for specific parking lots.
-   **User Authentication:** Secure access using JWT for certain operations.
-   **Caching:** Improves performance by caching responses.

## Technologies Used

-   **Backend:** Python, Flask
-   **API Documentation:** Flasgger (Swagger UI)
-   **AI/Machine Learning:** Langchain, Langchain OpenAI
-   **Database:** SQLAlchemy (specific database not specified, configured via `DATABASE_URI`)
-   **Containerization:** Docker
-   **Other Libraries:**
    -   `requests`: For making HTTP requests.
    -   `flask-cors`: For handling Cross-Origin Resource Sharing.
    -   `PyJwt`: For JSON Web Token authentication.
    -   `python-dotenv`: For managing environment variables.
    -   `Flask-Caching`: For response caching.

## Setup and Installation

### Prerequisites

-   Python 3.x
-   Docker (recommended for easy setup)
-   Pip (Python package installer)

### Option 1: Running with Docker (Recommended)

1.  **Build the Docker image:**
    ```bash
    docker build -t parkbuddy-ai .
    ```

2.  **Run the Docker container:**
    ```bash
    docker run -p 5000:5000 -v $(pwd):/app parkbuddy-ai
    ```
    *(Note: The Dockerfile exposes port 5000. Adjust if your application runs on a different port internally. The volume mount `-v $(pwd):/app` is for development to reflect code changes without rebuilding; remove for production if not needed.)*

### Option 2: Running Locally (without Docker)

1.  **Clone the repository (if you haven't already):**
    ```bash
    git clone git@github.com:caprihan/parkBuddy-ai.git
    cd parkbuddy-ai
    ```

2.  **Create a virtual environment (recommended):**
    ```bash
    python -m venv venv
    source venv/bin/activate  # On Windows use `venv\Scripts\activate`
    ```

3.  **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

4.  **Set up environment variables:**
    Create a `.env` file in the root directory and add the necessary configurations (see [Configuration](#configuration) section).
    Example `.env` file:
    ```env
    FLASK_APP=app.py
    FLASK_ENV=development
    SECRET_KEY=your_very_secret_key
    DATABASE_URI=your_database_connection_string
    OPENAI_API_KEY=your_openai_api_key
    # Add other necessary environment variables from config.py
    ```

5.  **Run the application:**
    ```bash
    flask run
    ```
    The application should be accessible at `http://127.0.0.1:5000/`.

## API Endpoints

The application uses Flasgger to provide a Swagger UI for API documentation. Once the application is running, you can access the API documentation at:

-   `http://127.0.0.1:5000/apidocs`

Key endpoints likely include (based on `app.py` structure):

-   `/health`: Health check for the application.
-   `/chat`: Endpoint for interacting with the AI chat functionality.
-   `/login`: User login to obtain a JWT token.
-   `/protected`: Example of a protected route requiring JWT authentication.
-   Endpoints for managing parking lots and availability (e.g., `/parking_lots`, `/parking_lots/<id>`, `/availability`). *(These are inferred and should be confirmed from the Swagger documentation or `app.py` route definitions.)*

## Configuration

The application's configuration is managed through environment variables and the `config.py` file.

Key environment variables to set (typically in a `.env` file):

-   `SECRET_KEY`: A secret key for Flask session management and security features.
-   `DATABASE_URI`: The connection string for the SQLAlchemy database.
-   `OPENAI_API_KEY`: Your API key for OpenAI services.
-   `CACHE_TYPE`: Type of caching to use (e.g., 'SimpleCache', 'RedisCache').
-   `CACHE_DEFAULT_TIMEOUT`: Default timeout for cached items.
-   Other variables as defined in `config.py` (e.g., `JWT_SECRET_KEY`, `LANGCHAIN_API_KEY` if different from OpenAI).

The `config.py` file defines how these environment variables are loaded and used within the application.

## Contributing

(Details on how to contribute to the project, if applicable - e.g., coding standards, pull request process.)

## License

(Specify the license for the project - e.g., MIT, Apache 2.0.)
