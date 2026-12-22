FROM python:3.12-slim
WORKDIR /app
RUN pip install --no-cache-dir pdm
COPY pyproject.toml pdm.lock ./
RUN pdm export --prod --no-hashes -o requirments.txt && \
    pip install --no-cache-dir -r requirments.txt
COPY src ./src
ENV PYTHONPATH=/app/src
EXPOSE 8080
CMD ["python", "-m", "user_backend"]
