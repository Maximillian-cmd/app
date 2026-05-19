# Self-healing demo runbook

Выполнять команды `kubectl` и `helm` на `master` с kubeconfig
`/etc/kubernetes/admin.conf`. Redis оставляем отключенным.

## 1. Включить demo overlay

```bash
export KUBECONFIG=/etc/kubernetes/admin.conf
helm upgrade --install currency-app ./my-currency-app-helm \
  -n currency --create-namespace \
  -f ./my-currency-app-helm/values.yaml \
  -f ./my-currency-app-helm/values.demo-self-healing.yaml
kubectl -n currency rollout status deploy/currency-app-my-currency-app-helm --timeout=180s
kubectl -n currency get pods -o wide
```

Ожидаемо: 2 Pod приложения лежат на разных worker-нодах.

## 2. Запустить наблюдение

В первом терминале на `master`:

```bash
export KUBECONFIG=/etc/kubernetes/admin.conf
APP_URL=http://127.0.0.1:8000 ./ops/demo/watch-currency-demo.sh
```

`APP_URL` указывает на systemd port-forward из `ops/port-forward`.

## 3. Сымитировать отказ worker-ноды

Во втором терминале подключиться к `worker-1` и остановить runtime:

```bash
sudo systemctl stop kubelet
sudo systemctl stop crio
```

На `master` видно, что `worker-1` становится `NotReady`, но запросы к API должны
продолжать отвечать через Pod на `worker-2`.

## 4. Вернуть worker-ноду

На `worker-1`:

```bash
sudo systemctl start crio
sudo systemctl start kubelet
```

На `master`:

```bash
kubectl get nodes -o wide
kubectl -n currency get pods -o wide
kubectl -n currency rollout status deploy/currency-app-my-currency-app-helm --timeout=180s
```

## 5. Быстрая проверка перед демо

```bash
curl -fsS 'http://127.0.0.1:8000/info'
curl -fsS 'http://127.0.0.1:8000/live'
curl -fsS 'http://127.0.0.1:8000/ready'
curl -fsS 'http://127.0.0.1:8000/info/convert?amount=100&from=USD&to=RUB'
```
