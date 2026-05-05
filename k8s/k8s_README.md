# Kubernetes deployment

## Кластер

Приложение разворачивается в Kubernetes-кластере из трех виртуальных машин.

| Узел | IP | Роль |
|---|---:|---|
| `master` | `10.184.0.125` | control-plane |
| `worker-1` | `10.184.0.103` | worker |
| `worker-2` | `10.184.0.126` | worker |

Кластер поднят через Ansible. В качестве container runtime используется CRI-O.

На прошлом этапе кластер был собран с Calico. Для текущего задания bootstrap переключен на Cilium. Cilium используется как CNI, kube-proxy replacement, Ingress Controller, LB IPAM и L2 announcements.

## Архитектура приложения

```text
external client
    |
    | HTTP/HTTPS
    v
Cilium Ingress / 10.184.0.240
    |
    v
Service/currency-app
    |
    v
Deployment/currency-app, 2 replicas
    |
    v
Service/redis
    |
    v
StatefulSet/redis + PVC redis-data-pvc
```

Приложение запущено как `Deployment`, потому что оно stateless. Redis запущен как `StatefulSet`, потому что использует постоянное хранилище. Внутри кластера компоненты общаются через `ClusterIP Service`. Внешний доступ сделан через Cilium Ingress.

## Деплой приложения

Локальный `kubectl` не требуется. Все команды выполняются через Ansible на `master`.

Из корня проекта:

```bash
tar czf /tmp/k8s-manifests.tar.gz k8s
ansible masters -b -m copy -a 'src=/tmp/k8s-manifests.tar.gz dest=/tmp/k8s-manifests.tar.gz mode=0644' -K
ansible masters -b -m shell -a 'rm -rf /root/app-k8s && mkdir -p /root/app-k8s && tar xzf /tmp/k8s-manifests.tar.gz -C /root/app-k8s' -K
```

Создать namespace:

```bash
ansible masters -b -m shell -a 'kubectl --kubeconfig=/etc/kubernetes/admin.conf apply -f /root/app-k8s/k8s/namespace.yaml' -K
```

Создать TLS secret:

```bash
ansible masters -b -m shell -a 'openssl req -x509 -nodes -days 365 -newkey rsa:2048 -keyout /tmp/currency.local.key -out /tmp/currency.local.crt -subj "/CN=currency.local" -addext "subjectAltName=DNS:currency.local"' -K
```

```bash
ansible masters -b -m shell -a 'kubectl --kubeconfig=/etc/kubernetes/admin.conf -n currency create secret tls currency-tls --key /tmp/currency.local.key --cert /tmp/currency.local.crt --dry-run=client -o yaml | kubectl --kubeconfig=/etc/kubernetes/admin.conf apply -f -' -K
```

Запустить приложение в кластере:

```bash
ansible masters -b -m shell -a 'kubectl --kubeconfig=/etc/kubernetes/admin.conf apply -k /root/app-k8s/k8s' -K
```

Дождаться запуска pod'ов:

```bash
ansible masters -b -m shell -a 'kubectl --kubeconfig=/etc/kubernetes/admin.conf -n currency rollout status deployment/currency-app' -K
```

## Проверка снаружи кластера

Внешний IP:

```text
10.184.0.240
```

Hostname:

```text
currency.local
```

Проверка HTTPS:

```bash
curl -k --resolve currency.local:443:10.184.0.240 https://currency.local/health
```

Проверка endpoint приложения:

```bash
curl -k --resolve currency.local:443:10.184.0.240 "https://currency.local/info/currency?currency=USD"
```

Проверка HTTP:

```bash
curl -v --resolve currency.local:80:10.184.0.240 http://currency.local/health
```

Если HTTP перенаправляется на HTTPS:

```bash
curl -k -L --resolve currency.local:80:10.184.0.240 --resolve currency.local:443:10.184.0.240 http://currency.local/health
```

Если эти команды возвращают ответ приложения, значит приложение доступно извне кластера.
