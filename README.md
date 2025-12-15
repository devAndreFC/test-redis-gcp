# API de Contador de Acessos (Django + Redis)

Projeto minimalista em Django com um único endpoint que incrementa um contador global de acessos usando o Redis como backend de cache via `django-redis`.

## Stack
- Django
- Redis (local via Docker ou externo, ex.: Memorystore)
- `django-redis` para backend de cache
- `gunicorn` para produção em container

## Arquivo .env
- O projeto carrega automaticamente o `.env` da raiz em `core/settings.py`.
- No Docker, `docker-compose.yml` usa `env_file: .env` para injetar variáveis.
- `REDIS_URL` tem prioridade; se não definido, o URL é montado a partir dos componentes abaixo.
- Exemplo de `.env`:
```
DJANGO_DEBUG=1
SECRET_KEY=dev-secret-key
ALLOWED_HOSTS=*

REDIS_HOST=redis
REDIS_PORT=6379
REDIS_DB=0
REDIS_TLS=false
REDIS_USERNAME=
REDIS_PASSWORD=
# Alternativa direta:
# REDIS_URL=redis://redis:6379/0
```

## Endpoint
- `GET /api/v1/acesso/`
  - Incrementa um contador global armazenado no Redis (via cache do Django).
  - Resposta de sucesso: `{"contador": <numero>}`

## Executando com Docker
1) Crie/edite o `.env` conforme seu ambiente (desenvolvimento ou GCP).
2) Suba os serviços:
```
docker compose up -d --build
```
3) Acesse:
```
curl http://localhost:8000/api/v1/acesso/
```
4) Requisite múltiplas vezes para ver o contador subir.

## Deploy na GCP (Cloud Run)
- Build e push da imagem (Artifact Registry):
  - Crie o repositório (uma vez): `gcloud artifacts repositories create meu-repo --repository-format=docker --location=us-central1`
  - Configure Docker: `gcloud auth configure-docker us-central1-docker.pkg.dev`
  - Crie a imagem: `docker build -t us-central1-docker.pkg.dev/<PROJECT_ID>/meu-repo/contador-redis:latest .`
  - Faça push: `docker push us-central1-docker.pkg.dev/<PROJECT_ID>/meu-repo/contador-redis:latest`
- Deploy:
  - `gcloud run deploy contador-redis --image us-central1-docker.pkg.dev/<PROJECT_ID>/meu-repo/contador-redis:latest --region us-central1 --platform managed --allow-unauthenticated`
  - Defina variáveis:
    - `--set-env-vars REDIS_URL=redis://<HOST>:6379/0,COUNTER_TTL_MINUTES=15,LOG_LEVEL=INFO,DJANGO_LOG_LEVEL=WARNING,ALLOWED_HOSTS=*`
    - Alternativa sem `REDIS_URL`: `--set-env-vars REDIS_HOST=<HOST>,REDIS_PORT=6379,REDIS_DB=0,REDIS_TLS=false`
- Portas:
  - A aplicação respeita a variável `PORT` injetada pelo Cloud Run (padrão 8080).
- Health check:
  - Endpoint de status do Redis: `GET /api/v1/status/redis/` (retorna `{"connected": true|false}`)
- Teste:
  - `curl https://<SERVICE_URL>/api/v1/acesso/`
  - `curl https://<SERVICE_URL>/api/v1/status/redis/`

## Executando sem Docker
1) Crie/edite o `.env` com suas variáveis.
2) Instale dependências:
```
python -m pip install -r requirements.txt
```
3) Execute o servidor:
```
python manage.py runserver 0.0.0.0:8000
```
4) Teste o endpoint:
```
curl http://localhost:8000/api/v1/acesso/
```

## Variáveis de ambiente
- `REDIS_URL` (se definido, tem prioridade; padrão: `redis://localhost:6379/0`)
- Componentes do Redis (usados para montar `REDIS_URL` quando `REDIS_URL` não está definido):
  - `REDIS_HOST` (default `localhost`)
  - `REDIS_PORT` (default `6379`)
  - `REDIS_DB` (default `0`)
  - `REDIS_TLS` (`true`/`1` para TLS, usa `rediss://`)
- `DJANGO_DEBUG` (`1` para debug)
- `SECRET_KEY` (defina em produção)
- `ALLOWED_HOSTS` (ex.: `*` ou lista de hosts)

Valores padrão para desenvolvimento (via `.env`):
```
REDIS_HOST=redis
REDIS_PORT=6379
REDIS_DB=0
DJANGO_DEBUG=1
ALLOWED_HOSTS=*
```

## Conexão com Memorystore (Redis gerenciado)
- Preencha o `.env` com os dados da sua instância:
  - Sem TLS:
    ```
    REDIS_HOST=<IP_PRIVADO_DO_MEMORYSTORE>
    REDIS_PORT=6379
    REDIS_DB=0
    REDIS_TLS=false
    ```
  - Com TLS:
    ```
    REDIS_HOST=<HOST_TLS>
    REDIS_PORT=6379
    REDIS_DB=0
    REDIS_TLS=true
    REDIS_USERNAME=<USUARIO_OPCIONAL>
    REDIS_PASSWORD=<SENHA_OPCIONAL>
    ```
- Alternativamente, defina diretamente:
  - Sem TLS: `redis://<HOST>:6379/0`
  - Com TLS: `rediss://<HOST>:6379/0`
- Configure a rede/segurança para permitir o tráfego da aplicação ao Memorystore.
- Reinicie o serviço após alterar a variável.


## Implementação (referências)
- Roteamento: `core/urls.py`
- Endpoint: `api_teste/views.py`
- Configuração de cache Redis: `core/settings.py`

## Detalhes do Contador
- Chave: `global_access_count`
- Armazenada via cache do Django (`django-redis`)
- Sem expiração (`TIMEOUT=None`)

## Estrutura de diretórios (principal)
```
core/            # projeto Django
api_teste/       # app com endpoint
Dockerfile
docker-compose.yml
requirements.txt
README.md
.env
```

## Observações
- Em produção, defina `SECRET_KEY`, `ALLOWED_HOSTS` e `REDIS_URL` corretamente.
- O arquivo `.env` está listado em `.gitignore` para evitar exposição de credenciais.
