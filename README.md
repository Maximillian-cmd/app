<a id="top"></a>

# Привет! 👋

Меня зовут **Голиков Антон Павлович**, я учусь в **МТУСИ** на 3 курсе по направлению **«Информатика и вычислительная техника»**.

В свободное время я немного увлекаюсь настольными ролевыми играми, видеоиграми и готовкой.

---

## Быстрые переходы

- [Обо мне](#about)
- [Домашнее задание 1](#hw1)
- [Домашнее задание 5 — Ansible](#hw5)
- [Домашнее задание 6 — Kubernetes-кластер](#hw6)
- [Домашнее задание 7 — Развертывание приложения в Kubernetes](#hw7)
- [Этапы выполнения работы](#steps)
- [Структура Ansible-проекта](#structure)
- [Playbook](#playbook)
- [Роль `cri_o`](#role-crio)
- [Роль `kubelet`](#role-kubelet)
- [Роль `kubeadm`](#role-kubeadm)
- [Проверка через Molecule](#molecule)
- [Итог](#result)

---

<a id="about"></a>

## Обо мне

Немного личного для знакомства:

- люблю настольные ролевые игры;
- иногда играю в видеоигры;
- люблю готовить что-то вкусное к чаю или кофе.

[Наверх](#top)

---

<a id="hw1"></a>

## Домашнее задание 1

### DevOps: мем дня

![мем дня](/images/1ttcizf4mgn51.jpg)

### Вместо плова — эклеры

Вам уже кидали рецепт плова, поэтому вот **рецепт эклеров**.  
Отправьте потом рецепт плова :D

#### Ингредиенты

**Для теста:**
- Молоко — 150 мл
- Вода — 100 мл
- Масло сливочное — 100 г
- Сахар — 50 г
- Соль — щепотка по вкусу
- Мука — 110 г
- Яйца — 3–4 шт. (смотрите по консистенции)

**Для заварного крема:**
- Молоко — 250 мл
- Желтки — 3 шт.
- Сахар — 50 г
- Кукурузный крахмал — 12 г
- Ванильный сахар — 5 г
- Масло сливочное — 60 г

**Для шоколадной глазури:**
- Сливки 33% — 150 мл
- Шоколад — 50 г

#### Приготовление

##### Тесто
1. В кастрюле смешайте молоко, воду, масло, сахар и соль. Доведите до кипения.
2. Сразу всыпьте всю муку и активно мешайте лопаткой, пока тесто не соберётся в ком.
3. Переложите в миску и дайте немного остыть.
4. По одному вмешивайте яйца. Тесто должно стать гладким и блестящим.
5. Переложите тесто в кондитерский мешок и уберите в холодильник на 30 минут.
6. Отсадите полоски на противень с пергаментом.
7. Выпекайте при 180 градусах 25–30 минут. Первые 20 минут духовку не открывать.

##### Крем
1. Отделите желтки от белков.
2. Желтки разотрите с сахаром, крахмалом и ванильным сахаром.
3. Молоко нагрейте почти до кипения.
4. Тонкой струйкой влейте его в желтковую смесь, постоянно помешивая.
5. Верните смесь в кастрюлю и варите до загустения.
6. Снимите с огня, добавьте сливочное масло и размешайте до гладкости.
7. Накройте плёнкой и уберите в холодильник до полного остывания.

##### Глазурь
1. Нагрейте сливки, но не доводите до кипения.
2. Залейте ими поломанный шоколад.
3. Размешайте до полного растворения.

##### Сборка
1. У остывших эклеров сделайте снизу 2–3 небольших отверстия.
2. Наполните эклеры кремом через кондитерский мешок.
3. Окуните верхушки в глазурь.

Дайте эклерам немного постоять в холодильнике — и можно подавать.

Получился немного толстеньким. Самое то к кофе или чаю.

![Свои эклеры и чаек :3](/images/20260307_104413.jpg)

[Наверх](#top)

---

<a id="hw5"></a>

## Домашнее задание 5 — Ansible

В этом домашнем задании я подготовил Ansible-проект для автоматизации установки базовых компонентов Kubernetes на виртуальные машины.

### Что нужно было сделать

Нужно было:
- написать роли для установки `cri-o`, `kubelet` и `kubeadm`;
- написать ansible playbook для запуска ролей;
- создать inventory-файл для своих виртуальных машин;
- подготовить README;
- оформить тестирование ролей через Molecule.

### Что я сделал

Я подготовил Ansible-проект, который позволяет автоматически устанавливать нужные компоненты на Kubernetes-узлы.

В работе использовались 3 виртуальные машины:
- `master`
- `worker-1`
- `worker-2`

Сначала я настроил SSH-доступ и подключил SSH-ключи к трем серверам, чтобы Ansible мог подключаться к ним без ручного ввода пароля.  
После этого я создал inventory, playbook и три отдельные роли:
- `cri_o`
- `kubelet`
- `kubeadm`

Каждая роль оформлена отдельно и содержит:
- `defaults/main.yml`
- `tasks/main.yml`
- `handlers/main.yml`
- `requirements.yml`
- `README.md`
- сценарий тестирования через Molecule

[Наверх](#top)

---

<a id="steps"></a>

## Этапы выполнения работы

### 1. Подготовка Ansible-окружения
Сначала я установил Ansible и создал отдельную структуру проекта в папке `ansible`.

### 2. Настройка подключения к серверам
Я настроил inventory в формате `ini`, указал IP-адреса виртуальных машин и пользователей для подключения.  
Далее я подключил SSH-ключи к серверам `master`, `worker-1` и `worker-2`.

### 3. Проверка подключения
После настройки inventory и SSH я проверил подключение к серверам через:
- `ansible all -m ping`
- `ansible all -m command -a "whoami"`
- `ansible all -m command -a "python3 --version"`

Это позволило убедиться, что Ansible видит все машины и может выполнять на них команды.

### 4. Создание ролей
После этого я создал три роли:
- `cri_o`
- `kubelet`
- `kubeadm`

Каждая роль отвечает за установку одного конкретного компонента.

### 5. Создание общего playbook
Я сделал отдельный playbook, который запускает все три роли на группе `k8s_cluster`.

### 6. Тестирование ролей через Molecule
После написания ролей я проверил их через Molecule в Docker-контейнерах.  
Для каждой роли был создан отдельный сценарий тестирования:
- `dependency`
- `create`
- `converge`
- `idempotence`
- `verify`
- `destroy`

Это позволило убедиться, что роли:
- применяются без ошибок;
- идемпотентны;
- действительно устанавливают нужные пакеты и создают нужные файлы.

[Наверх](#top)

---

<a id="structure"></a>

## Структура Ansible-проекта

```text
ansible/
├── ansible.cfg
├── inventory/
│   └── hosts.ini
├── playbooks/
│   └── install_k8s.yml
└── roles/
    ├── cri_o/
    ├── kubelet/
    └── kubeadm/
```

### Что находится в проекте

- `ansible.cfg` — основной конфигурационный файл Ansible;
- `inventory/hosts.ini` — список серверов и групп;
- `playbooks/install_k8s.yml` — общий playbook для запуска ролей;
- `roles/cri_o` — роль для установки CRI-O;
- `roles/kubelet` — роль для установки kubelet;
- `roles/kubeadm` — роль для установки kubeadm.

[Наверх](#top)

---

<a id="playbook"></a>

## Playbook

Основной playbook:

```yaml
- name: Подготовим Kubernetes-узлы
  hosts: k8s_cluster
  become: true
  gather_facts: true

  roles:
    - role: cri_o
    - role: kubelet
    - role: kubeadm
```

### Что делает этот playbook

Этот playbook запускается на группе `k8s_cluster` и последовательно применяет три роли:
1. устанавливает `cri-o`;
2. устанавливает `kubelet`;
3. устанавливает `kubeadm`.

`become: true` нужен для выполнения задач с правами `sudo`.  
`gather_facts: true` нужен для сбора информации о системе, которая используется внутри ролей.

[Наверх](#top)

---

<a id="role-crio"></a>

## Роль `cri_o`

Эта роль устанавливает `CRI-O` на Ubuntu или Debian.

### Что делает роль

- создает папку для ключей apt;
- скачивает ключ репозитория CRI-O;
- добавляет репозиторий CRI-O;
- устанавливает пакет `cri-o`;
- включает и запускает сервис `crio`.

### Зависимости

Внешние коллекции не нужны.  
Используются только модули `ansible.builtin`.

### Переменные

| Переменная | Тип | Значение по умолчанию | Описание |
|---|---|---|---|
| `cri_o_version` | `string` | `"v1.32"` | Версия репозитория CRI-O |
| `cri_o_packages` | `list` | `["cri-o"]` | Пакеты для установки |
| `cri_o_keyring_dir` | `string` | `"/etc/apt/keyrings"` | Папка для ключей apt |
| `cri_o_key_path` | `string` | `"{{ cri_o_keyring_dir }}/cri-o-apt-keyring.asc"` | Путь до ключа |
| `cri_o_repo_key_url` | `string` | URL | Ссылка на ключ репозитория |
| `cri_o_repo` | `string` | `deb [signed-by=...] ...` | Строка репозитория |
| `cri_o_repo_filename` | `string` | `"cri-o"` | Имя файла репозитория |
| `cri_o_service_name` | `string` | `"crio"` | Имя сервиса |
| `cri_o_service_enabled` | `bool` | `true` | Включать ли сервис автоматически |
| `cri_o_service_state` | `string` | `"started"` | Состояние сервиса |
| `cri_o_manage_service` | `bool` | `true` | Нужно ли управлять сервисом |

### Пример использования

```yaml
- name: Установим CRI-O
  hosts: k8s_cluster
  become: true
  roles:
    - cri_o
```

### Что получилось в итоге

После выполнения этой роли на узле устанавливается контейнерный runtime `CRI-O`, который нужен Kubernetes для запуска контейнеров.

[Наверх](#top)

---

<a id="role-kubelet"></a>

## Роль `kubelet`

Эта роль устанавливает `kubelet` на Ubuntu или Debian.

### Что делает роль

- создает папку для ключей apt;
- скачивает ключ репозитория Kubernetes;
- добавляет репозиторий Kubernetes;
- устанавливает пакет `kubelet`;
- при необходимости включает и запускает сервис `kubelet`.

### Зависимости

Внешние коллекции не нужны.  
Используются только модули `ansible.builtin`.

### Переменные

| Переменная | Тип | Значение по умолчанию | Описание |
|---|---|---|---|
| `kubelet_version` | `string` | `"v1.32"` | Версия репозитория Kubernetes |
| `kubelet_packages` | `list` | `["kubelet"]` | Пакеты для установки |
| `kubelet_keyring_dir` | `string` | `"/etc/apt/keyrings"` | Папка для ключей apt |
| `kubelet_key_path` | `string` | `"{{ kubelet_keyring_dir }}/kubernetes-apt-keyring.asc"` | Путь до ключа |
| `kubelet_repo_key_url` | `string` | URL | Ссылка на ключ репозитория |
| `kubelet_repo` | `string` | `deb [signed-by=...] ...` | Строка репозитория |
| `kubelet_repo_filename` | `string` | `"kubernetes"` | Имя файла репозитория |
| `kubelet_service_name` | `string` | `"kubelet"` | Имя сервиса |
| `kubelet_service_enabled` | `bool` | `true` | Включать ли сервис автоматически |
| `kubelet_service_state` | `string` | `"started"` | Состояние сервиса |
| `kubelet_manage_service` | `bool` | `false` | Нужно ли управлять сервисом |

### Пример использования

```yaml
- name: Установим kubelet
  hosts: k8s_cluster
  become: true
  roles:
    - kubelet
```

### Что получилось в итоге

После выполнения этой роли на узле устанавливается `kubelet` — основной агент Kubernetes-ноды.

[Наверх](#top)

---

<a id="role-kubeadm"></a>

## Роль `kubeadm`

Эта роль устанавливает `kubeadm` на Ubuntu или Debian.

### Что делает роль

- создает папку для ключей apt;
- скачивает ключ репозитория Kubernetes;
- добавляет репозиторий Kubernetes;
- устанавливает пакет `kubeadm`.

### Зависимости

Внешние коллекции не нужны.  
Используются только модули `ansible.builtin`.

### Переменные

| Переменная | Тип | Значение по умолчанию | Описание |
|---|---|---|---|
| `kubeadm_version` | `string` | `"v1.32"` | Версия репозитория Kubernetes |
| `kubeadm_packages` | `list` | `["kubeadm"]` | Пакеты для установки |
| `kubeadm_keyring_dir` | `string` | `"/etc/apt/keyrings"` | Папка для ключей apt |
| `kubeadm_key_path` | `string` | `"{{ kubeadm_keyring_dir }}/kubernetes-apt-keyring.asc"` | Путь до ключа |
| `kubeadm_repo_key_url` | `string` | URL | Ссылка на ключ репозитория |
| `kubeadm_repo` | `string` | `deb [signed-by=...] ...` | Строка репозитория |
| `kubeadm_repo_filename` | `string` | `"kubernetes"` | Имя файла репозитория |

### Пример использования

```yaml
- name: Установим kubeadm
  hosts: k8s_cluster
  become: true
  roles:
    - kubeadm
```

### Что получилось в итоге

После выполнения этой роли на узле устанавливается `kubeadm`, который потом используется для инициализации Kubernetes-кластера и подключения worker-узлов.

[Наверх](#top)

---

<a id="molecule"></a>

## Проверка через Molecule

Для каждой роли я подготовил сценарий тестирования через Molecule.

Проверка проходила в Docker-контейнерах и включала несколько этапов:
- `dependency`
- `create`
- `converge`
- `idempotence`
- `verify`
- `destroy`

### Что проверялось

#### Для `cri_o`
Проверялось:
- что пакет `cri-o` устанавливается;
- что создается файл репозитория;
- что скачивается ключ репозитория;
- что повторный запуск не вносит лишних изменений.

#### Для `kubelet`
Проверялось:
- что пакет `kubelet` устанавливается;
- что создается файл репозитория Kubernetes;
- что скачивается ключ репозитория;
- что повторный запуск не вносит лишних изменений.

#### Для `kubeadm`
Проверялось:
- что пакет `kubeadm` устанавливается;
- что создается файл репозитория Kubernetes;
- что скачивается ключ репозитория;
- что повторный запуск не вносит лишних изменений.

### Результат тестирования

Все три роли успешно прошли тестирование в Molecule:
- `cri_o`
- `kubelet`
- `kubeadm`

Это подтверждает, что роли написаны корректно и могут использоваться дальше в playbook.

[Наверх](#top)

---

<a id="result"></a>

## Итог

В рамках домашнего задания я:
- настроил Ansible-проект;
- подключил SSH-ключи к трем виртуальным машинам;
- создал inventory в формате `ini`;
- написал playbook для подготовки Kubernetes-узлов;
- реализовал роли `cri_o`, `kubelet`, `kubeadm`;
- добавил документацию;
- протестировал роли через Molecule.

В результате получился Ansible-проект для автоматизированной подготовки узлов Kubernetes.

[Наверх](#top)

---

<a id="hw6"></a>

## Домашнее задание 6 — Kubernetes-кластер

В этом домашнем задании я организовал Kubernetes-кластер на трех виртуальных машинах с помощью `kubeadm`, `kubectl`, `CRI-O` и CNI-плагина `Calico`.

Дополнительно я сделал установку через Ansible playbook, чтобы не выполнять все команды вручную на каждой машине.

Общую последовательность установки я сверял с лекционными ссылками, в первую очередь со статьей ["Гайд для новичков по установке Kubernetes"](https://habr.com/ru/articles/725640/). Оттуда я позаимствовал общий порядок действий: подготовить узлы, поставить container runtime, установить `kubelet/kubeadm/kubectl`, выполнить `kubeadm init`, поставить сетевой плагин и уже потом проверять кластер тестовыми Pod'ами. В моем варианте это было переложено на Ansible и CRI-O.


### Что нужно было сделать

По заданию нужно было:

- организовать k8s-кластер с помощью `kubeadm` и `kubectl`;
- использовать container runtime `CRI-O` версии `1.28+`;
- использовать CNI-плагин `Calico`;
- описать этапы создания кластера;
- описать проблемы, которые возникли во время работы, и способы их решения;
- проверить, что кластер доступен через `kubectl`;
- проверить, что из Pod'а с образом `busybox` можно выполнить `ping 8.8.8.8`.

Задание со звездочкой - организовать кластер через Ansible playbook.

### Машины

В работе использовались три виртуальные машины:

| Машина | IP | Роль в Ansible | Роль в k8s |
|---|---|---|---|
| `master` | `10.184.0.125` | `masters` | control-plane |
| `worker-1` | `10.184.0.103` | `workers` | worker |
| `worker-2` | `10.184.0.126` | `workers` | worker |

Схема кластера:

```text
                    kubectl
                       |
                       v
        +------------------------------+
        | master / control-plane       |
        | - kube-apiserver             |
        | - etcd                       |
        | - kube-scheduler             |
        | - controller-manager         |
        | - kubelet                    |
        | - CRI-O                      |
        | - Calico                     |
        +------------------------------+
             |                    |
             v                    v
+---------------------+    +---------------------+
| worker-1            |    | worker-2            |
| - kubelet           |    | - CRI-O             |
| - CRI-O             |    | - kubelet           |
| - workload Pods     |    | - workload Pods     |
+---------------------+    +---------------------+
```

### Что я добавил в проект

Для этого задания я добавил новую Ansible-роль:

```text
ansible/roles/k8s_cluster/
```

Также добавлены playbook'и:

```text
ansible/playbooks/install_k8s_cluster.yml
ansible/playbooks/check_k8s_cluster.yml
```

И общие переменные:

```text
ansible/group_vars/all.yml
```

### Структура новой роли

```text
ansible/roles/k8s_cluster/
├── README.md
├── defaults/
│   └── main.yml
├── handlers/
│   └── main.yml
├── molecule/
│   └── default/
│       ├── converge.yml
│       ├── molecule.yml
│       └── verify.yml
└── tasks/
    ├── main.yml
    ├── preflight.yml
    ├── repositories.yml
    ├── crio.yml
    ├── kube_packages.yml
    ├── control_plane.yml
    ├── calico.yml
    ├── workers.yml
    └── verify.yml
```

### Основные переменные

Основные настройки вынесены в `ansible/group_vars/all.yml`:

```yaml
k8s_version: "v1.32"
cri_o_version: "v1.32"
calico_version: "v3.31.5"

k8s_pod_network_cidr: "192.168.0.0/16"
k8s_service_cidr: "10.96.0.0/12"
k8s_cluster_name: "homework-k8s"
k8s_cri_socket: "unix:///var/run/crio/crio.sock"
```

### Что делает роль `k8s_cluster`

Роль разбита на несколько этапов.

#### 1. Предварительные проверки

На всех машинах проверяется:

- тип ОС;
- свободное место на диске;
- наличие нужных системных возможностей;
- состояние swap.

Также подготавливаются kernel-модули и sysctl-настройки:

```text
overlay
br_netfilter
```

```text
net.bridge.bridge-nf-call-iptables = 1
net.bridge.bridge-nf-call-ip6tables = 1
net.ipv4.ip_forward = 1
```

#### 2. Репозитории

Роль добавляет apt-репозитории Kubernetes и CRI-O.

#### 3. Установка пакетов

На всех нодах устанавливаются:

```text
cri-o
kubelet
kubeadm
kubectl
```

После установки пакеты фиксируются через `apt-mark hold`, чтобы случайное обновление системы не поменяло версии Kubernetes-компонентов.

#### 4. Инициализация master

На машине `master` выполняется `kubeadm init`.

После этого роль:

- создает kubeconfig для пользователя;
- генерирует join-команду;
- сохраняет join-команду для подключения worker-нод.

#### 5. Установка Calico

На `master` устанавливается Calico. Для этого применяются CRD Calico operator, Tigera operator и custom resources.



#### 6. Подключение worker-нод

На `worker-1` и `worker-2` выполняется `kubeadm join`.

После этого они подключаются к кластеру как worker-ноды.

#### 7. Проверка

В конце роль проверяет:

```bash
kubectl get nodes -o wide
kubectl get pods -A
```

Также создается тестовый Pod с образом `busybox`, из которого выполняется проверка:

```bash
ping -c 3 8.8.8.8
```

### Проверка роли через Molecule

Перед запуском на реальных машинах я проверил роль через Molecule.

Molecule поднимает тестовые контейнеры:

```text
molecule-master
molecule-worker-1
molecule-worker-2
```

Molecule не запускается настоящий `kubeadm init`. Тут проверяются подготовительные шаги роли, установка пакетов, создание файлов и идемпотентность.

Запуск Molecule:

```bash
cd ansible/roles/k8s_cluster
molecule test
```

### Проверки перед установкой на реальные машины

Перед запуском установки я проверил, что inventory видит все машины:

```bash
cd ansible
ansible-inventory --graph
ansible all --list-hosts
```

Проверил доступность машин по сети:

```bash
ping -c 3 10.184.0.125
ping -c 3 10.184.0.103
ping -c 3 10.184.0.126
```

Проверил SSH-доступ через Ansible:

```bash
ansible all -m ping
```

Проверил `sudo`:

```bash
ansible all -b -m command -a "whoami" -K
```

Проверил ресурсы на машинах:

```bash
ansible all -m shell -a "echo HOST=$(hostname); df -h / /var; free -h; nproc; swapon --show || true"
```

Проверил DNS до нужных репозиториев:

```bash
ansible all -m shell -a "getent hosts pkgs.k8s.io download.opensuse.org raw.githubusercontent.com"
```

### Команды установки

Установка запускается с управляющей машины из папки `ansible`:

```bash
cd ansible
mkdir -p ../logs

ANSIBLE_STDOUT_CALLBACK=default \
ansible-playbook playbooks/install_k8s_cluster.yml -K -f 1 2>&1 | tee ../logs/install_k8s_cluster_$(date +%Y-%m-%d_%H-%M-%S).log
```

Флаг `-K` нужен для ввода sudo-пароля. Флаг `-f 1` я использовал, чтобы Ansible выполнял задачи последовательно по одной машине. Это удобнее для небольших виртуальных машин и нестабильной загрузки пакетов.

### Проверка после установки

После установки можно запустить отдельный проверочный playbook:

```bash
ANSIBLE_STDOUT_CALLBACK=default \
ansible-playbook playbooks/check_k8s_cluster.yml -K 2>&1 | tee ../logs/check_k8s_cluster_$(date +%Y-%m-%d_%H-%M-%S).log
```

Также можно проверить вручную на `master`:

```bash
ssh master@10.184.0.125
```

```bash
kubectl cluster-info
kubectl get nodes -o wide
kubectl get pods -A
```

Проверка `busybox`:

```bash
kubectl run k8s-egress-test \
  --image=busybox:1.36 \
  --restart=Never \
  --rm -i \
  --command -- sh -c "ping -c 3 8.8.8.8"
```

### Что должно выйти

После успешного выполнения playbook получился кластер из 3 машин:

```text
master    Ready    control-plane
worker-1  Ready    <none>
worker-2  Ready    <none>
```

Также должны быть доступны команды:

```bash
kubectl cluster-info
kubectl get nodes -o wide
kubectl get pods -A
```

И должна проходить проверка выхода из Pod'а наружу:

```bash
ping -c 3 8.8.8.8
```

### Скриншоты

На скриншотах ниже я фиксирую результат выполнения задания и основные проверки после установки.

Первый скриншот показывает, что Ansible видит все три машины из inventory и что до них есть сетевой доступ. Второй скриншот подтверждает, что Ansible может подключаться к узлам, выполнять команды и что на машинах достаточно ресурсов для работы кластера.

Следующие скриншоты подтверждают уже сам Kubernetes-кластер: `kubectl get nodes` показывает, что `master`, `worker-1` и `worker-2` подключены к кластеру и находятся в состоянии `Ready`. Финальный скриншот с `busybox` показывает, что из Pod'а можно выполнить `ping 8.8.8.8`, то есть Pod-сеть и выход наружу работают.

Таким образом, этими проверками подтверждается, что кластер создан через Ansible, доступен через `kubectl`, использует worker-ноды и проходит требуемую проверку с `busybox`.

![Inventory и ping до машин](images/hw6_inventory_and_ping.png)

![Ansible ping и проверка ресурсов](images/hw6_ansible_ping_and_resources.png)

![kubectl get nodes](images/hw6_kubectl_get_nodes.png)

![busybox ping 8.8.8.8](images/hw6_busybox_ping.png)

### Проблемы при подготовке машин

#### Ansible сначала не видел роль

Первую проверку playbook я запустил из корня проекта:

```bash
ansible-playbook --syntax-check ansible/playbooks/install_k8s_cluster.yml
```

Ansible не увидел локальный `ansible.cfg`, поэтому не подхватил `roles_path = ./roles` и не смог найти роль `k8s_cluster`.

Решение — запускать Ansible-команды из папки `ansible`:

```bash
cd ansible
ansible-playbook --syntax-check playbooks/install_k8s_cluster.yml
ansible-playbook --syntax-check playbooks/check_k8s_cluster.yml
```

#### Molecule нашел ошибки до запуска на ВМ

Molecule помог поймать несколько проблем до запуска на настоящих машинах:

- команда `df -Pm / --output=avail` была неправильной, потому что эти флаги конфликтуют;
- в проверке свободного места сначала использовались старые имена переменных;
- после исправления я стал сохранять значения через `set_fact` и проверять уже их.

Исправленная логика стала такой:

```yaml
- name: Запоминаем свободное место
  ansible.builtin.set_fact:
    k8s_root_free_mb: "{{ k8s_df_root.stdout_lines[-1] | trim | int }}"
    k8s_var_free_mb: "{{ k8s_df_var.stdout_lines[-1] | trim | int }}"
```

#### На worker-1 было мало места

Перед установкой я проверил ресурсы:

```bash
ansible all -m shell -a "echo HOST=$(hostname); df -h / /var; free -h; nproc; swapon --show || true"
```

На `worker-1` сначала было занято почти всё место. Проверка показала, что основная часть лежала в `/var/lib`, где остались Docker-данные от старого приложения и GitLab Runner.

Я остановил старые контейнеры и почистил Docker:

```bash
sudo docker stop app redis
sudo docker rm app redis
sudo docker system prune -f
sudo apt-get clean
sudo journalctl --vacuum-time=2d
```

После этого на `worker-1` стало около 3.9G свободного места, и установку стало безопаснее продолжать.

#### Hostname у всех машин был одинаковый

Перед установкой все машины отдавали одинаковый hostname. Для Kubernetes это неудобно, поэтому я явно задал имена:

```bash
ansible master -b -m hostname -a "name=master" -K
ansible worker-1 -b -m hostname -a "name=worker-1" -K
ansible worker-2 -b -m hostname -a "name=worker-2" -K
```

Потом проверил:

```bash
ansible all -m shell -a 'echo HOST=$(hostname)'
```



### Проблема с загрузкой Kubernetes-пакетов

Во время установки возникла проблема с загрузкой пакета `kubernetes-cni` из Kubernetes-репозитория. На виртуальных машинах `apt` несколько раз зависал или падал по timeout при скачивании `.deb` с CDN.

Сначала я пробовал обычный вариант:

```bash
ansible all -b -f 1 -m shell -a "DEBIAN_FRONTEND=noninteractive apt-get install -y --fix-missing kubernetes-cni" -K
```

Но загрузка продолжала зависать. После этого я скачал `.deb` на управляющую машину, скопировал его на узлы и установил локально через `dpkg`.

На управляющей машине:

```bash
mkdir -p tmp-debs

curl -L \
  --retry 20 \
  --retry-delay 5 \
  --connect-timeout 30 \
  --max-time 900 \
  -o tmp-debs/kubernetes-cni_1.6.0-1.1_amd64.deb \
  'https://prod-cdn.packages.k8s.io/repositories/isv:/kubernetes:/core:/stable:/v1.32/deb/amd64/kubernetes-cni_1.6.0-1.1_amd64.deb'
```

Потом я скопировал пакет на все машины:

```bash
ansible all -b -m copy \
  -a "src=../tmp-debs/kubernetes-cni_1.6.0-1.1_amd64.deb dest=/tmp/kubernetes-cni_1.6.0-1.1_amd64.deb mode=0644" \
  -K
```

И установил его низкоуровневым пакетным менеджером:

```bash
ansible all -b -f 1 -m shell \
  -a "DEBIAN_FRONTEND=noninteractive dpkg -i /tmp/kubernetes-cni_1.6.0-1.1_amd64.deb" \
  -K
```

Когда похожая проблема начала проявляться для остальных Kubernetes-пакетов, я сделал локальный каталог с `.deb`:

```bash
ansible all -b -m file -a "path=/tmp/k8s-debs state=directory mode=0755" -K

ansible all -b -m copy \
  -a "src=tmp-debs/k8s/ dest=/tmp/k8s-debs/" \
  -K

ansible all -b -f 1 -m shell \
  -a "DEBIAN_FRONTEND=noninteractive dpkg -i /tmp/k8s-debs/*.deb" \
  -K
```

После прерванных `apt`-процессов я приводил пакетную базу в нормальное состояние:

```bash
ansible all -b -m shell -a "dpkg --configure -a || true; apt-get clean; rm -rf /var/cache/apt/archives/partial/*" -K
```



### Проблема с Calico CRD

После успешного `kubeadm init` установка дошла до Calico и упала на применении CRD с ошибкой про слишком большую annotation:

```text
metadata.annotations: Too long: may not be more than 262144 bytes
```

Причина была в обычном client-side `kubectl apply`: он пытается сохранить большой исходный манифест в annotation `kubectl.kubernetes.io/last-applied-configuration`.

Я исправил задачу установки Calico CRD и стал применять CRD через server-side apply:

```yaml
- name: Ставим CRD Calico operator
  ansible.builtin.command: >-
    kubectl --kubeconfig=/etc/kubernetes/admin.conf
    apply --server-side=true --force-conflicts
    -f https://raw.githubusercontent.com/projectcalico/calico/{{ calico_version }}/manifests/operator-crds.yaml
```

После этого Calico установился, а Pod'ы `calico-system` перешли в `Running`.


### Проблема с busybox ping

Финальная проверка создавала Pod с `busybox`, но команда `ping` завершалась с ошибкой:

```text
ping: permission denied (are you root?)
```

При этом сам Pod создавался, получал IP и запускался на worker-ноде. Значит проблема была не в Calico, а в правах контейнера. Для ICMP нужен Linux capability `NET_RAW`.

Поэтому проверку я перевел с простого `kubectl run` на Pod-манифест с `securityContext` (решение "позаимствовал со статьи Почему не работает ping внутри пода в Kubernetes?"):

```yaml
securityContext:
  runAsUser: 0
  allowPrivilegeEscalation: false
  capabilities:
    add:
      - NET_RAW
```

После этого проверка `ping -c 3 8.8.8.8` из Pod'а стала корректной частью Ansible-проверки.



### Итоговая проверка

После исправлений кластер проверяется так:

```bash
kubectl --kubeconfig=/etc/kubernetes/admin.conf cluster-info
kubectl --kubeconfig=/etc/kubernetes/admin.conf get nodes -o wide
kubectl --kubeconfig=/etc/kubernetes/admin.conf get pods -A
```

Ожидаемая структура нод:

```text
master     Ready    control-plane
worker-1   Ready    <none>
worker-2   Ready    <none>
```

Для проверки выхода из Pod'а наружу используется Pod с образом `busybox:1.36`, командой `ping -c 3 8.8.8.8` и capability `NET_RAW`.

### Соответствие условиям задания

| Условие | Как выполнено |
|---|---|
| Кластер создан через `kubeadm` | На `master` выполняется `kubeadm init`, worker-ноды подключаются через `kubeadm join` |
| Есть доступ через `kubectl` | Проверяется `cluster-info`, `get nodes`, `get pods -A` |
| Используется CRI-O `1.28+` | На узлах установлен `cri-o 1.32.13` |
| Используется CNI-плагин | Установлен Calico |
| Можно выполнить ping `8.8.8.8` из `busybox` | Проверяется отдельным Pod'ом с `NET_RAW` |
| Задание со звездочкой | Установка описана и автоматизирована через Ansible role/playbook |

### Итог по заданию 6

В итоге получился кластер из трех машин:

```text
master    — control-plane
worker-1  — worker node
worker-2  — worker node
```

Установка выполняется через Ansible playbook. Ручные действия понадобились только для обхода сетевой проблемы с загрузкой `.deb`-пакетов, и этот обход описан как часть реального хода работы.


### Промежуточный итог

К этому моменту в проекте подготовлена Ansible-роль для создания Kubernetes-кластера, добавлены playbook'и установки и проверки, а также описаны команды для запуска и проверки результата.

[Наверх](#top)


---

<a id="hw7"></a>

## Домашнее задание 7 — Развертывание приложения в Kubernetes

В этом этапе приложение разворачивается в Kubernetes-кластере из трех ВМ:

| Машина | IP | Роль |
|---|---:|---|
| `master` | `10.184.0.125` | control-plane |
| `worker-1` | `10.184.0.103` | worker |
| `worker-2` | `10.184.0.126` | worker |

На прошлом этапе кластер был собран с Calico. Для этого задания bootstrap переключен на Cilium: он используется как CNI, Ingress Controller, kube-proxy replacement и механизм выдачи внешнего LoadBalancer IP. `calico.yml` оставлен в репозитории как предыдущий этап, а основной сценарий теперь импортирует `cilium.yml`.

Для этого кластера Cilium был переведен в `native routing mode`, потому что все ВМ находятся в одной сети `10.184.0.0/24`. Такой режим оказался проще и надежнее для межнодового pod-to-pod трафика, DNS, ClusterIP Service и Ingress.

Схема доступа:

```text
                         External client
                               |
                               | HTTPS / HTTP
                               v
        +------------------------------------------------+
        | Cilium Ingress / LoadBalancer IP 10.184.0.241 |
        | Host: currency.local                          |
        +------------------------------------------------+
                               |
                               v
        +------------------------------------------------+
        | Service/currency-app                          |
        | type: ClusterIP, port: 80 -> targetPort: 8000 |
        +------------------------------------------------+
                               |
                               v
        +------------------------------------------------+
        | Deployment/currency-app                       |
        | replicas: 2, readiness/liveness probes        |
        +------------------------------------------------+
                               |
                               v
        +------------------------------------------------+
        | Service/redis                                 |
        | type: ClusterIP, port: 6379                   |
        +------------------------------------------------+
                               |
                               v
        +------------------------------------------------+
        | StatefulSet/redis                             |
        | PVC redis-data-pvc -> PV redis-data-pv        |
        +------------------------------------------------+
```

Что добавлено:

- Redis переведен с `Pod` на `StatefulSet` с `PVC`.
- Для Redis добавлен `Service/redis` и статический `PersistentVolume`.
- Приложение запущено как `Deployment` в 2 репликах.
- Для приложения добавлены `ConfigMap`, `ClusterIP Service`, probes, resource limits, rolling update и `PodDisruptionBudget`.
- Добавлен Cilium `Ingress` с HTTPS через secret `currency-tls`.
- Добавлены `CiliumLoadBalancerIPPool` и `CiliumL2AnnouncementPolicy` для внешнего IP `10.184.0.241`.
- Cilium настроен в режиме `kube-proxy replacement`.
- Для стабильной работы pod-сети Cilium переведен с tunnel routing на native routing.

### Проверка работы приложения

Основная проверка внешнего доступа:

```bash
curl -k --resolve currency.local:443:10.184.0.241 https://currency.local/health
```

Ожидаемый результат — `HTTP 200` и JSON-ответ приложения.

Проверка HTTP с переходом на HTTPS:

```bash
curl -k -L --resolve currency.local:80:10.184.0.241 --resolve currency.local:443:10.184.0.241 http://currency.local/health
```

Проверка внутри кластера через `Service/currency-app`:

```bash
ansible masters -b -m shell -a 'kubectl --kubeconfig=/etc/kubernetes/admin.conf -n currency run curl-test --image=curlimages/curl:8.7.1 --restart=Never --rm -i -- curl -s --max-time 10 http://currency-app/health' -K
```

Проверка Cilium routing mode:

```bash
ansible masters -b -m shell -a 'cilium --kubeconfig /etc/kubernetes/admin.conf config view | grep -E "routing-mode|auto-direct-node-routes|kube-proxy-replacement"' -K
```

Ожидаемо:

```text
auto-direct-node-routes   true
kube-proxy-replacement    true
routing-mode              native
```

### Проблемы, с которыми я столкнулся

#### Старый Calico конфликтовал с Cilium

Кластер изначально был собран с Calico. После перехода на Cilium часть старого состояния Calico осталась на нодах: `vxlan.calico`, `tunl0`, `cali-*` iptables-цепочки и `blackhole` маршруты для старых pod CIDR-блоков.
Из-за этого pod'ы запускались, но DNS и ClusterIP Service работали некорректно. Например, приложение отвечало внутри своего контейнера:

```bash
kubectl -n currency exec deploy/currency-app -- wget -qO- http://127.0.0.1:8000/health
```

Но временный pod не мог обратиться к `kube-dns`:

```text
nslookup kubernetes.default.svc.cluster.local 10.96.0.10
;; connection timed out; no servers could be reached
```

Я проверил старые правила и маршруты:

```bash
ansible all -b -m shell -a 'hostname; iptables-save | grep -E "KUBE-|cali-" | head -80 || true' -K
ansible all -b -m shell -a 'hostname; ip -br link | grep -E "cali|vxlan.calico|tunl0" || true; ip route | grep -E "192\\.168\\..*/26|proto 80|vxlan.calico|cali" || true' -K
```

После этого старые Calico-следы были удалены, а Cilium и CoreDNS перезапущены.

#### Cilium tunnel mode не подошел для текущей схемы ВМ

После удаления старых Calico-правил DNS все еще не работал. При проверке Cilium было видно, что он работает в режиме:

```text
routing-mode      tunnel
tunnel-protocol   vxlan
```

Для моего кластера все ВМ находятся в одной сети `10.184.0.0/24`, поэтому я перевел Cilium в native routing:

```bash
cilium upgrade \
  --version 1.19.3 \
  --set kubeProxyReplacement=true \
  --set routingMode=native \
  --set autoDirectNodeRoutes=true \
  --set ipv4NativeRoutingCIDR=192.168.0.0/16
```

После этого DNS стал работать:

```text
Name:   kubernetes.default.svc.cluster.local
Address: 10.96.0.1
```

А приложение стало доступно через `Service/currency-app` и через внешний Cilium Ingress.

#### LoadBalancer IP изменился с `10.184.0.240` на `10.184.0.241`

Сначала в манифестах использовался IP `10.184.0.240`. После включения Cilium оказалось, что этот IP занял общий service `kube-system/cilium-ingress`, а отдельный ingress приложения получил `10.184.0.241`.

Поэтому манифесты и команды проверки были обновлены на:

```text
10.184.0.241
```

Финальная внешняя проверка:

```bash
curl -k --resolve currency.local:443:10.184.0.241 https://currency.local/health
```

вернула `HTTP/1.1 200 OK`.

#### Redis PVC зависал в `Pending`

В кластере не было dynamic storage provisioner, поэтому `redis-data-pvc` сначала зависал в `Pending`. Для учебного кластера был добавлен статический `PersistentVolume` с `storageClassName: redis-local`.

Также во время повторных применений `PV` переходил в состояние `Released`, потому что для него использовалась политика `Retain`. В таком случае нужно удалить старые `StatefulSet`, `PVC` и `PV`, подготовить директорию на worker-ноде и применить манифесты заново.

#### Локальный `kubectl` не настраивался

Локальный `kubectl` на управляющей машине не использовался. Все Kubernetes-команды выполнялись через Ansible на `master` с явным kubeconfig:

```bash
ansible masters -b -m shell -a 'kubectl --kubeconfig=/etc/kubernetes/admin.conf get nodes -o wide' -K
```

Подробные команды установки и проверки находятся в `k8s/README.md`.

[Наверх](#top)
