FROM python:3.15-slim-trixie@sha256:0f67aa500f18586fe4e9bb124c4431661e28e5254fddab76027fc8b8fc751b8a
RUN python -m pip uninstall -y pip
WORKDIR /app
COPY src src
ENV PYTHONPATH=/app/src PYTHONUNBUFFERED=1
USER nobody
CMD ["python", "-m", "sample_app"]
