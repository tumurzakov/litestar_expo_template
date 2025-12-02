# Development Mode with Hot Reload

## Flutter Hot Reload Setup

Для ускорения разработки настроен Flutter dev server с hot reload.

### Запуск в dev режиме

```bash
docker-compose up -d
```

Flutter dev server автоматически запустится с hot reload. Изменения в файлах `client/lib/` будут автоматически применяться без пересборки образа.

### Как это работает

1. **Flutter Dev Server** (`flutter-dev` service):
   - Запускает `flutter run -d web-server --web-port=8080 --hot`
   - Исходники монтируются как volumes: `./client/lib:/app/lib`
   - Изменения в Dart коде автоматически триггерят hot reload

2. **Nginx Reverse Proxy** (`frontend` service):
   - Проксирует `/api/` запросы к `backend:8000`
   - Проксирует все остальные запросы к `flutter-dev:8080`
   - Поддерживает WebSocket для hot reload

### Проверка работы

1. Откройте `http://localhost:8080` в браузере
2. Измените любой файл в `client/lib/`
3. Сохраните файл
4. Flutter автоматически перезагрузит изменения (hot reload)

### Логи

Просмотр логов Flutter dev server:
```bash
docker-compose logs -f flutter-dev
```

### Production режим

Для production используйте обычную сборку:
```bash
./build_frontend_docker.sh
docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d
```

(или просто используйте обычный `frontend` service с nginx и собранными файлами)

