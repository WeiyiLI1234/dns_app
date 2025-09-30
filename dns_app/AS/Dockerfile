
FROM python:3.11-slim
WORKDIR /app
COPY dns_util.py as_server.py ./
EXPOSE 53533/udp
CMD ["python", "as_server.py"]
