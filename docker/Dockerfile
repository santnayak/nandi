FROM python:3.10-slim
WORKDIR /app
COPY ./src /app/src
COPY pyproject.toml .
RUN pip install --upgrade pip && pip install -e ./src
CMD ["python", "-m", "nandi.app"]
