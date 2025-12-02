# Development Mode with Hot Reload

## Expo Hot Reload Setup

Для ускорения разработки настроен Expo dev server с hot reload.

### Запуск в dev режиме

```bash
docker-compose up -d
```

Expo dev server автоматически запустится с hot reload. Изменения в файлах `client/src/` будут автоматически применяться без пересборки образа.

### Как это работает

1. **Expo Dev Server** (`expo-dev` service):
   - Запускает `expo start --web --port 8081`
   - Исходники монтируются как volumes: `./client/src:/app/src`
   - Изменения в TypeScript/React коде автоматически триггерят hot reload

2. **Nginx Reverse Proxy** (`frontend` service):
   - Проксирует `/api/` запросы к `backend:8000`
   - Проксирует все остальные запросы к `expo-dev:8081`
   - Поддерживает WebSocket для hot reload

### Проверка работы

1. Откройте `http://localhost:8080` в браузере
2. Измените любой файл в `client/src/`
3. Сохраните файл
4. Expo автоматически перезагрузит изменения (hot reload)

### Логи

Просмотр логов Expo dev server:
```bash
docker-compose logs -f expo-dev
```

### Генерация TypeScript клиента

Для генерации TypeScript клиента из OpenAPI:
```bash
cd backend/openapi
./generate_typescript_client.sh
```

### Production режим

Для production используйте обычную сборку:
```bash
docker-compose up frontend
```

(или соберите статические файлы и используйте обычный `frontend` service с nginx)
