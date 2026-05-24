# Local-Lense-BE

## Overview
Local-Lense-BE is a **backend service** that provides AI‑powered local search capabilities for various services. It leverages natural language processing to understand queries and retrieve relevant results from your local data sources.

## Features
- **AI‑driven search**: Understands natural language queries.
- **Modular architecture**: Easily extendable with new data providers.
- **Docker support**: Run the service in an isolated container.
- **RESTful API**: Simple HTTP endpoints for integration.

## Getting Started
### Prerequisites
- Python 3.10+
- Docker (optional, for containerized deployment)
- Git

### Installation
```bash
# Clone the repository
git clone https://github.com/Duranta19/Local-Lense-BE.git
cd Local-Lense-BE

# Create a virtual environment
python -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Running the Service
#### Locally (development)
```bash
uvicorn app.main:app --reload
```
The API will be available at `http://127.0.0.1:8000`.

#### With Docker
```bash
# Build the image
docker build -t local-lense-be .

# Run the container
docker run -p 8000:8000 local-lense-be
```

## API Documentation
Once the service is running, navigate to `http://127.0.0.1:8000/docs` for the automatically generated Swagger UI.

## Contributing
Contributions are welcome! Please follow these steps:
1. Fork the repository.
2. Create a feature branch (`git checkout -b feature/your-feature`).
3. Commit your changes and push to your fork.
4. Open a pull request describing your changes.

## License
This project is licensed under the MIT License – see the [LICENSE](LICENSE) file for details.

## Contact
For questions or suggestions, open an issue or contact the maintainer at `mailto:your.email@example.com`.
