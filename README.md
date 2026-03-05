
# Renewable Energy Systems - Greece

## Requirements

* Python 3.10 or later
* To set up the environment and install the necessary packages, run:
```bash
python -m venv venv
source venv/bin/activate    # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## Data preparation

- The PPC data (folders "HPP", "PV", "Wind") are expected to be found under `data/PPC/` directory. They need to be obtained from the project data source.

execute:
```bash
python preprocessing/prepare_datasets.py
```

## Dashboard - streamlit (run locally)

```bash
streamlit run dashboard/app.py
```

- http://localhost:8501


## Deployment instructions

### Production Deployment

```bash
# On the server
docker-compose -f docker-compose.prod.yml up -d --build

# View logs
docker-compose -f docker-compose.prod.yml logs -f

# Stop
docker-compose -f docker-compose.prod.yml down
```

### Local Development with Docker Compose (Recommended)

The easiest way to run the application locally:

```bash
# Build and start
docker-compose up -d

# View logs
docker-compose logs -f

# Stop
docker-compose down

# Rebuild and restart
docker-compose up -d --build
```

The application will be available at `http://localhost:8501`

### Local Development with Docker (Manual)

If you prefer not to use Docker Compose:

```bash
# Build the image
docker build -t res-dashboard .

# Run the container
docker run -d \
  --name res-dashboard \
  -p 8501:8501 \
  -v $(pwd)/data:/app/data:ro \
  -e STREAMLIT_SERVER_PORT=8501 \
  -e STREAMLIT_SERVER_ADDRESS=0.0.0.0 \
  -e STREAMLIT_SERVER_HEADLESS=true \
  --restart unless-stopped \
  res-dashboard

# View logs
docker logs -f res-dashboard

# Stop and remove
docker stop res-dashboard
docker rm res-dashboard
```

### Port Configuration

- **Development (Local)**: Port **8501** exposed
  - Access via: `http://localhost:8501`
  
- **Production (with Nginx Proxy Manager)**: Port **8501** NOT exposed externally for security
  - Container communicates internally on port 8501 within Docker network
  - External access ONLY via reverse proxy subdomain


### Volume Mounts

- `./data:/app/data:ro` - Read-only mount of data directory for dashboard content


### Troubleshooting

**Check if container is running:**
```bash
docker ps | grep res-dashboard
```

**View logs:**
```bash
docker logs -f res-dashboard
```

**Check health:**
```bash
curl http://localhost:8501/_stcore/health
```

**Restart container:**
```bash
docker restart res-dashboard
```