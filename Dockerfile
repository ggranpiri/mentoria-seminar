FROM python:3.13-slim
WORKDIR /app
COPY mentoria_api/*.py ./mentoria_api/
USER 10001:10001
ENTRYPOINT ["python", "-B", "-m", "mentoria_api"]
CMD ["x в квадрате плюс 1"]
