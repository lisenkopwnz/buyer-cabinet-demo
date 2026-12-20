ARG PYTHON_BASE_IMAGE=python:3.13-slim
FROM ${PYTHON_BASE_IMAGE}

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PATH="/opt/buyer-venv/bin:${PATH}"

WORKDIR /app

COPY requirements.txt .
RUN /usr/local/bin/python -m venv /opt/buyer-venv && \
    /opt/buyer-venv/bin/python -m pip install --no-cache-dir -r requirements.txt

COPY . .

ENTRYPOINT ["/bin/sh", "/app/entrypoint.sh"]
CMD ["gunicorn", "buyer_cabinet.wsgi:application", "--bind", "0.0.0.0:8000"]
