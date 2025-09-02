#!/bin/bash

# Change these if needed
CONTAINER_NAME="homeassistant"
IMAGE_NAME="linuxserver/homeassistant:latest"
CONFIG_DIR="$(dirname "$(realpath "$0")")/config"
TZ="Europe/London"
PUID=1000
PGID=1000

case "$1" in
  start)
    echo "Starting Home Assistant container..."
    # Create config directory if it doesn't exist
    if [ ! -d "$CONFIG_DIR" ]; then
      mkdir -p "$CONFIG_DIR"
    fi

    docker run -d \
      --name=$CONTAINER_NAME \
      --network=host \
      -e PUID=$PUID -e PGID=$PGID \
      -e TZ=$TZ \
      -v $CONFIG_DIR:/config \
      -v /run/dbus:/run/dbus:ro \
      --cap-add=NET_ADMIN \
      --cap-add=SYS_ADMIN \
      --security-opt apparmor=unconfined \
      $IMAGE_NAME
    ;;
      
  start-mcp)
    echo "Building and running MCP server..."
    cd hass-mcp || exit
    docker build -t mcp_server:latest .
    docker run -i --rm --network=host --env-file .env mcp_server:latest
    ;;
  
  stop)
    echo "Stopping Home Assistant container..."
    docker stop $CONTAINER_NAME
    ;;
  
  restart)
    echo "Restarting Home Assistant container..."
    docker restart $CONTAINER_NAME
    ;;
  
  remove)
    echo "Stopping and removing Home Assistant container..."
    docker stop $CONTAINER_NAME
    docker rm $CONTAINER_NAME
    ;;
  
  logs)
    echo "Showing logs for Home Assistant container..."
    docker logs -f $CONTAINER_NAME
    ;;
  
  status)
    echo "Checking Home Assistant container status..."
    docker ps -a | grep $CONTAINER_NAME
    ;;
  
  *)
    echo "Usage: $0 {start|stop|restart|remove|logs|status}"
    exit 1
    ;;
esac
