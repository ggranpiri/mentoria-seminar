# Mentoria · групповые видеозвонки

[![Mentoria CI](https://github.com/ggranpiri/mentoria-seminar/actions/workflows/ci.yml/badge.svg)](https://github.com/ggranpiri/mentoria-seminar/actions/workflows/ci.yml)

Учебная версия двух модулей Mentoria. Клиент на Vue подключается к комнате LiveKit, показывает видео участников и позволяет включать и выключать камеру и микрофон. Компонент CallMediaTrack управляет воспроизведением медиапотоков. Python выдаёт временные токены для одной комнаты. Второй модуль переводит описания формул в MathML.

## Запуск видеозвонка

Нужны Docker и отдельный тестовый сервер LiveKit. В контейнере работает локальный клиент, сам медиасервер в образ не входит.

```bash
docker build -t mentoria-seminar .
docker run --rm -p 127.0.0.1:8000:8000 mentoria-seminar
```

Откройте http://localhost:8000. Для проверки вдвоём откройте два окна и используйте разные токены одной комнаты. Введите адрес своего сервера wss:// и токен участника. Камера и микрофон включаются отдельно. Для доступа с другого устройства нужен HTTPS.

### Токены

На доверенном компьютере задайте LIVEKIT_API_KEY и LIVEKIT_API_SECRET через менеджер секретов или окружение процесса. Не передавайте ключи в клиент и не сохраняйте их в Git. Каждый вызов создаёт новый идентификатор участника. Токен для входа действует 15 минут.

```bash
docker run --rm -e LIVEKIT_API_KEY -e LIVEKIT_API_SECRET mentoria-seminar python -m mentoria_api.calls seminar Alice
docker run --rm -e LIVEKIT_API_KEY -e LIVEKIT_API_SECRET mentoria-seminar python -m mentoria_api.calls seminar Bob
```

### Формулы и тесты

В Python 3.13 с активным виртуальным окружением выполните

```bash
python -m pip install -r requirements-dev.txt
python -m mentoria_api "x в квадрате плюс 1"
ruff check .
ruff format --check .
python -m pytest --cov=mentoria_api --junitxml=report.xml --cov-report=term --cov-report=xml:coverage.xml
```

## CI/CD

Для слияния в main обязательны lint, test и build-image. GitHub Actions сохраняет JUnit и Cobertura на 7 дней. После проверок Docker собирает Vue-клиент и Python-модули. CI открывает главную страницу контейнера и проверяет результат преобразования формулы. После слияния в main задание publish отправляет проверенный образ в [GHCR](https://github.com/ggranpiri/mentoria-seminar/pkgs/container/mentoria-seminar) с полным SHA коммита. Серверы Mentoria в этом процессе не участвуют.

[Пример неудачного запуска](https://github.com/ggranpiri/mentoria-seminar/actions/runs/50031863617/job/154231449667). Ruff обнаружил две неиспользуемые переменные (F841). Тесты прошли, сборка была пропущена, а GitHub заблокировал слияние. Исправление удаляет лишние присваивания.
