FROM python:3.12-slim

# Set working directory
WORKDIR /app

# Copy all files to the container
COPY . .

# Keep the container running with bash
CMD ["/bin/bash"]