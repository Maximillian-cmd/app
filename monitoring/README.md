# Monitoring relocation for demo

Цель: увести Grafana и Alertmanager с `worker-1` на `worker-2`, где больше
свободного места. Prometheus и kube-state-metrics можно не трогать.

## 1. Найти release kube-prometheus-stack

На `master`:

```bash
export KUBECONFIG=/etc/kubernetes/admin.conf
helm list -n monitoring
```

Обычно release называется `kube-prometheus-stack`, но если имя другое — взять его
из вывода `helm list`.

## 2. Применить override

```bash
export RELEASE=kube-prometheus-stack
helm repo add prometheus-community https://prometheus-community.github.io/helm-charts || true
helm repo update
helm upgrade "$RELEASE" prometheus-community/kube-prometheus-stack \
  -n monitoring \
  --reuse-values \
  -f monitoring/kube-prometheus-stack-worker2-values.yaml
```

Если в кластере chart ставился из локального OCI/кэша, заменить chart reference
на тот, который показывает `helm list -n monitoring`.

## 3. Проверка

```bash
kubectl -n monitoring rollout status deploy/${RELEASE}-grafana --timeout=180s || true
kubectl -n monitoring rollout status statefulset/alertmanager-${RELEASE}-alertmanager --timeout=180s || true
kubectl -n monitoring get pods -o wide | grep -E 'grafana|alertmanager'
kubectl describe node worker-1 | grep -A5 'Allocated resources'
kubectl describe node worker-2 | grep -A5 'Allocated resources'
```

Ожидаемо: Pod `grafana` и `alertmanager` находятся на `worker-2`.
