# Быстрый внешний доступ для демо

Цель: на `master` поднять постоянный `kubectl port-forward`, который слушает
`0.0.0.0:8000` и прокидывает запросы в Service приложения в namespace `currency`.
Это обходит проблему с недоступным `10.184.0.241` из другой сети.

## Установка на master

```bash
sudo mkdir -p /opt/currency-app
sudo cp ops/port-forward/currency-port-forward.sh /opt/currency-app/
sudo cp ops/port-forward/README.md /opt/currency-app/
sudo cp ops/port-forward/currency-app-port-forward.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now currency-app-port-forward.service
```

## Проверка на master

```bash
sudo systemctl status currency-app-port-forward.service --no-pager
sudo journalctl -u currency-app-port-forward.service -n 50 --no-pager
curl -fsS 'http://127.0.0.1:8000/info'
curl -fsS 'http://127.0.0.1:8000/info/convert?amount=100&from=USD&to=RUB'
```

## Проверка с ноутбука

Заменить `<MASTER_IP>` на IP master-ноды, доступный с ноутбука:

```bash
curl -fsS 'http://<MASTER_IP>:8000/info'
curl -fsS 'http://<MASTER_IP>:8000/info/convert?amount=100&from=USD&to=RUB'
```

Если Service был назван не стандартно, переопредели имя в unit-файле:

```ini
Environment=SERVICE_NAME=<real-service-name>
```

Затем перезапусти сервис:

```bash
sudo systemctl daemon-reload
sudo systemctl restart currency-app-port-forward.service
```
