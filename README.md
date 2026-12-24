# Forsgren — наблюдаемость и надёжность

Политех, магистратура (DevOps), 2026. Команда: Елисеев Владислав Витальевич, Пасечко Иван Андреевич.

## Архитектура
FastAPI → Prometheus → Grafana; Prometheus → Alertmanager.
JSON-журнал FastAPI → Logstash → Elasticsearch → Kibana.
Terraform и Ansible предназначены для развёртывания на Proxmox.

## Локальный запуск
Требуется Docker Compose v2, рекомендуется 8 ГБ памяти для Docker.
```sh
docker compose up -d --build
python -m pip install -r requirements-dev.txt
python -m pytest -q
```
Все опубликованные порты привязаны к loopback. Стенд учебный, без TLS и аутентификации ELK; не открывать в интернет.

| Компонент | Адрес |
|---|---|
| API | http://localhost:8000/docs |
| Prometheus | http://localhost:9090 |
| Grafana | http://localhost:3000 (admin / local-demo-only) |
| Alertmanager | http://localhost:9093 |
| Kibana | http://localhost:5601 |

## SLI/SLO
Доступность: доля 2xx среди запросов /api/work, цель 99%.
Задержка: доля запросов до 250 мс, цель 95%.
Целевое окно для оценки SLO — 30 дней; в демонстрации используется скользящее окно 5 минут.
Бюджет ошибок доступности — 1% запросов; burn rate = доля ошибок / 0.01.
При отсутствии запросов SLI не определён, а не равен 100%.
Alertmanager отображает оповещения в UI, внешние уведомления не настроены.

## Демонстрация
В PowerShell:
```powershell
1..100 | ForEach-Object { curl.exe -s http://localhost:8000/api/work | Out-Null }
Start-Sleep -Seconds 15
1..60 | ForEach-Object { curl.exe -s "http://localhost:8000/api/work?fail=true" | Out-Null; Start-Sleep -Milliseconds 500 }
```
Для задержки используйте /api/work?delay_ms=500. В Kibana создайте data view forsgren-logs-* с полем @timestamp.
Для проверки ServiceDown выполните docker compose stop app, затем docker compose start app.
Остановить стенд: docker compose down (данные сохраняются).

## Статус
Первичная реализация; фактическое выполнение CI и развёртывание Proxmox требуют проверки.
