@echo off
echo Running tests in Docker container...
docker-compose exec backend pytest tests/ -v
echo.
echo Test complete!
