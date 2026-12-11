# MiniTunes

Mini music streaming service built with Docker microservices. Course project (Cloud Computing, Basic level: Docker).
Team: Cloud Beats (Mark, Marian).

## Architecture

```
Browser --> gateway (Nginx :8080) --+--> catalog (Flask) --> db (PostgreSQL, volume db_data)
                                    +--> audio x N (Flask) --> ./music (read-only volume)
```

| Service | Role | Network |
|---|---|---|
| gateway | Nginx: serves the website, routes /api/ and /audio/, balances load | frontend |
| catalog | Flask API: GET /api/tracks, GET /health | frontend, backend |
| audio | Flask: GET /audio/<file>, GET /health, GET /audio/_whoami | frontend |
| db | PostgreSQL 16, data in a named volume | backend only |

Cloud concepts shown: compute (containers), networking (two isolated Docker networks, one open port),
storage (named volume + read-only bind mount), scalability (`--scale`), reliability (health checks, restart policy, failover),
security (credentials in `.env`, database not reachable from outside, only port 8080 exposed).

## Run

Requires Docker Desktop.

```bash
docker compose up --build -d
```

Open http://localhost:8080 and press play. Stop with `docker compose down` (add `-v` to also delete the database).

## Demo script (5 minutes)

```bash
docker compose up --build -d                 # 1. start everything with one command
docker compose ps                            # 2. show all services healthy
docker compose up -d --scale audio=3         # 3. scale the audio service to 3 copies
docker compose ps audio                      # 4. show the 3 containers
```
5. In the browser press play, then click "Which server answers?" several times: the container name changes (load balancing).
6. Failure test: while a track plays, stop one copy:
```bash
docker stop $(docker compose ps -q audio | head -1)
```
Click "Which server answers?" again: the service keeps working through the other copies.
7. `docker compose ps` shows the stopped copy; `docker compose up -d --scale audio=3` brings it back.

## Add your own music and covers

1. Put an mp3 into `music/` (royalty-free only, for example from Pixabay Music or Incompetech).
2. Put a square cover (jpg or png) into `frontend/covers/`. The cover is optional.
3. Add one line to `catalog/tracks.json`:
   `{"title": "My Song", "artist": "Me", "file": "my_song.mp3", "cover": "my_song.jpg"}`
4. Run `docker compose restart catalog` and refresh the page.

The three included tracks are generated test tones with generated covers, not real songs.

## Files

```
docker-compose.yml   all services, networks, volumes, health checks
catalog/             catalog API (Flask + PostgreSQL)
audio/               audio file service (Flask)
nginx/nginx.conf     gateway: routing, load balancing, failover
frontend/index.html  website with player
music/               audio files
frontend/covers/     cover images
catalog/tracks.json  the track list
.env                 database credentials (demo values)
```
