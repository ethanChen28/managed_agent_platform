FROM python:3.12-slim

WORKDIR /app
COPY mock_agent_runtime /app/mock_agent_runtime
ENV PYTHONPATH=/app

ENTRYPOINT ["python", "-m", "mock_agent_runtime.runner"]
