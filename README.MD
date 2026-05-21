# TechChallenge Fase 4
> A API permite coletar (***via Web Scrape***) dados da B3 utilizando a lib yfinance, efetuar treinamento e predição de direção de preço de ações.

**Pipeline**


- Pipeline

```mermaid
---
config:
  layout: fixed
---
flowchart LR
    n1["Scrape"] -- Scrape --> n2["Yfinance"]
    n1 --> n3["SQL"] & n10["Rota Post"]
    n4["Treinamento"] --> n3 & n6["Deploy"]
    n5["Predição"] --> n3 & n7["Rotas Get"] & n6
    n7 --> n8["Consumidor"]
    n9["Rotas Post"] --> n4

    n1@{ shape: rounded}
    n2@{ shape: rect}
    n3@{ shape: cyl}
    n10@{ shape: rect}
    n4@{ shape: rect}
    n6@{ shape: rounded}
    n5@{ shape: rounded}
    n7@{ shape: rect}
    n8@{ shape: rect}
    n9@{ shape: rect}
     n1:::Aqua
     n2:::Rose
     n3:::Class_01
     n4:::Aqua
     n6:::Ash
    classDef Rose stroke-width:1px, stroke-dasharray:none, stroke:#FF5978, fill:#FFDFE5, color:#8E2236
    classDef Class_01 fill:#AA00FF
    classDef Aqua stroke-width:1px, stroke-dasharray:none, stroke:#46EDC8, fill:#DEFFF8, color:#378E7A
    classDef Ash stroke-width:1px, stroke-dasharray:none, stroke:#999999, fill:#EEEEEE, color:#000000
    style n3 color:#DEFFF8
```

# 📚 B3 API

<!-- **URL Base** '/api/v1/login' -->
> API desenvolvida com **FastAPI** e **SQLAlchemy** para realizar web scraping de ações da B3 e armazenar os dados em um banco **SQLite**.

## 🚀 Tecnologia
|Tecnologia|Descrição|
|-------------|------------|
| **FastAPI** | Framework para criação de endpoints rápidos e tipados |
| **SQLAlchemy** | ORM para manipulação de dados |
| **SQLite** | Banco de dados leve e local |
| **Prometheus**| Coleta de metricas de aplicação|
| **Grafana**| Ferramente de observabilidade|

---
### Execução do Projeto

1. **Instalação do Docker desktop**
1. **Clone o repositório** 
    ```bash
    git clone git@github.com:souzapaulosergio/techchallenge_fase4.git

3. **Crie a ambiente virtual
    ````bash
    python -m  venv venv
3. **Ative o ambiente virtual**    
    ```bash 
    🪟 Windows
    venv\Scripts\activate

    🐧 Linux
    source venv/bin/activate
4. **Instale as depêndencias**
    ```bash
    pip install -r requirements.txt
5. **Execute o Servidor
    ```bash
    python -m uvicorn main:app --reload

6. **Subir dados para Conteiner Dock**
    - docker compose down
    - docker compose build
    - docker compose up
7. Grafana
    user: admin
    senha: admin
    
## 🌐 EndPoints

## 📘 Web Scraping
### GET /tickers/get_history_tickers_history__symbol__get
Realiza o scraping da lib Yfinance


| Método | Endpoint                                  | Descrição                      |
| ------ | ----------------------------------------- | ------------------------------ |
| `GET`  | `/tickers/get_history_tickers_history__symbol__get`| Obter dados B3          |
| `GET`  | `/tickers/predict_tickers_predict__symbol__get`| Prever direção de uma Ativo |
| `POST`  | `/tickers/train_tickers_train__symbol__post` | efertuar Treinamento para previsão de direção|
| `GET`  | `/default/metrics_metrics_get`      | obter metricas de monitoramento |

```bash
Techchallenge_v2
├── 📁 app
│   ├── api/
│   |   ├── middleware
|   |   ├── routes/
|   |   |   ├── __init__.py
|   |   |   └── ticker_routes.py
|   |   ├──schemas
|   |   |   └── Tickers
|   |   └── __init__.py
│   ├──📁 application
|   |   ├── services/
|   |   |   ├── __init__.py
|   |   |   ├── b3_service.py
|   |   └── __init__.py
│   ├──📁 core
|   |   ├── __init__.py
|   |   ├── b3.db  
|   |   ├── config.py
|   |   └── database.py
│   ├──📁 domain
|   |   |   ├── __init__.py
|   |   |   └── ticker.py
│   ├──📁 infrastructure
|   |   ├── __init__.py
|   |   └── 📁 database
|   |   |    └── 📁 models
|   |   |    |   ├── session.py
|   |   |    |   └── ticket_model
|   |   ├── 📁 external
|   |   |      └── yfinance_client
|   |   ├── 📁 ml
|   |   |    └── lstm_model.py
|   |   ├── 📁 monitoring
|   |   |   └── metrics.py
|   |   └── 📁 repositories
|   |       └── b3_repository.py
|   ├──📁 grafana
|   |   ├── fastapi-dashboard.json
|   |   └── ml-dashboard.json
|   ├──📁 provisioning
|   |   ├── 📁 dashboards
|   |   |   └── dashboard.yml
|   |   ├── 📁 datasources
|   |   |   └── datasources.yml
|   ├──📁 mlruns
|   |  └── 📁 models 
|   ├──📁 models
├── 📁 venv
├── docker-compose.yml
├── dockerfile
├── main.py
├── mlflow.db
├── prometheus.yml
├──🛑 .gitignore
├── README.md
├── requeirements.txt
```

### Ferramentas de Desenvolvimento

- FastAPI
- SQLAlchemy ORM
- Uvicorn
- SQLite
- Grafan
- Prometheus