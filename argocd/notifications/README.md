# ArgoCD notifications for currency-app

Настройка рассчитана на быстрый demo webhook. Самый быстрый вариант — открыть
webhook.site, скопировать URL и положить его в `argocd-notifications-secret`.

## 1. Подготовить Secret на master

```bash
export KUBECONFIG=/etc/kubernetes/admin.conf
export WEBHOOK_URL='https://webhook.site/<uuid>'

kubectl -n argocd create secret generic argocd-notifications-secret \
  --from-literal=currency_webhook_url="$WEBHOOK_URL" \
  --dry-run=client -o yaml > /tmp/argocd-notifications-secret.yaml
```

Если нужно хранить Secret в Git, запечатать его через sealed-secrets:

```bash
kubeseal --format=yaml \
  --controller-name=sealed-secrets \
  --controller-namespace=kube-system \
  < /tmp/argocd-notifications-secret.yaml \
  > argocd/notifications/argocd-notifications-secret.sealed.yaml
```

Для самого быстрого демо можно применить обычный Secret без коммита:

```bash
kubectl apply -f /tmp/argocd-notifications-secret.yaml
```

## 2. Применить ConfigMap и Application

```bash
kubectl apply -f argocd/notifications/currency-app-notifications-cm.yaml
kubectl apply -f argocd/currency-app-application.yaml
kubectl -n argocd rollout restart deploy/argocd-notifications-controller
kubectl -n argocd rollout status deploy/argocd-notifications-controller --timeout=120s
```

## 3. Проверить отправку

```bash
kubectl -n argocd logs deploy/argocd-notifications-controller --tail=100 -f
```

В другом терминале вызвать sync или refresh приложения:

```bash
argocd app sync currency-app || true
kubectl -n argocd annotate application currency-app demo-refresh="$(date +%s)" --overwrite
```

Ожидаемо: запросы появляются на странице webhook.site, а в логах
`argocd-notifications-controller` видно обработку триггера.
