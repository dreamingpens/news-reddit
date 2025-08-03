docker stop reddit-dev-env
docker rm reddit-dev-env
docker run -d -p 8003:8003 -v $(pwd):/app --name reddit-dev-env reddit-dev-env:latest 
