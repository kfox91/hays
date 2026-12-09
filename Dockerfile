FROM python:3.14-slim

COPY --from=ghcr.io/astral-sh/uv:0.13.6 /uv /bin/uv

WORKDIR /app

# install dependencies first so code changes don't redo this layer
COPY pyproject.toml .
RUN uv pip install --system --no-cache -r pyproject.toml

COPY .dlt/config.toml .dlt/config.toml
COPY stripe_source.py run.py ./

# secrets come in as env vars at runtime, never baked into the image
CMD ["python", "run.py"]
