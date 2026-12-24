# Развёртывание в университете

Предпосылки: выделенный VM ID, существующая сеть и cloud-init шаблон Ubuntu 24.04 с qemu-guest-agent и диском не менее 40 ГБ; доступ к Proxmox API, SSH, разрешённый адрес и datastore. Terraform создаёт VM и её сетевой интерфейс в существующей сети, не создаёт общую сеть университета. Использовать только выделенные ресурсы.

1. Скопировать terraform/terraform.tfvars.example в terraform/terraform.tfvars и заполнить фактическими параметрами.
2. Установить переменную окружения PROXMOX_VE_API_TOKEN локально, не передавать её в Git.
3. Выполнить terraform -chdir=terraform init, plan, apply.
4. Скопировать ansible/inventory.ini.example в ansible/inventory.ini, указать IP из terraform output.
5. ansible-galaxy collection install -r ansible/requirements.yml
6. ansible-playbook -i ansible/inventory.ini ansible/site.yml
7. Повторить шаг 6 и проверить changed=0.
8. Для доступа к интерфейсам использовать SSH-туннели (например ssh -L 8000:127.0.0.1:8000 -L 3000:127.0.0.1:3000 devops@VM_IP).

Для полного smoke-теста запустить tests/smoke.py на VM либо пробросить все порты из Compose.
GitLab integration требует выделенного shell runner с Docker, Python3 и свободными портами; не запускать на общем runner без согласования. Kubernetes namespace пока не настроен: нужны параметры доступа и ограничения преподавателя.

Фактические terraform apply, идемпотентность и запуск в университетском CI ещё не проверены.
