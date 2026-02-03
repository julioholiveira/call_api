# API Caller

Script Python para realizar chamadas HTTP paralelas (GET ou POST) a endpoints de API de forma eficiente e assíncrona.

## 📋 Funcionalidades

- Suporte para requisições GET e POST
- Execução paralela de múltiplas requisições
- Configuração de timeout e workers
- Logs detalhados com modo verbose
- Tratamento de erros robusto
- Relatório de requisições bem-sucedidas e falhas

## 🚀 Instalação

### Pré-requisitos

- Python 3.14 ou superior
- [uv](https://github.com/astral-sh/uv) - gerenciador de pacotes Python moderno

### Instalando o uv

Se você ainda não tem o `uv` instalado, instale-o com:

```bash
# macOS/Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# Ou com pip
pip install uv
```

### Instalando as dependências

No diretório do projeto, crie um ambiente virtual (caso deseje). Lembrando que recomendamos versão superior a 3.14 do Python:

```bash
uv venv --python 3.14.2 .venv
```

Ainda no diretório do projeto, execute:

```bash
uv sync
```

Isso irá criar um ambiente virtual e instalar todas as dependências necessárias automaticamente.

## 💻 Uso

### Sintaxe básica

```bash
python call_api.py --method <get|post> --endpoint <url> [opções]
```

### Exemplos

#### Requisição GET simples

```bash
python call_api.py --method get --endpoint https://api.exemplo.com/dados
```

#### Múltiplas requisições GET paralelas

```bash
python call_api.py \
  --method get \
  --endpoint https://economia.awesomeapi.com.br/json/last/USD-BRL,EUR-BRL \
  --count 20 \
  --workers 5
```

#### Requisição POST com payload

```bash
python call_api.py \
  --method post \
  --endpoint https://api.exemplo.com/criar \
  --payload '{"nome": "teste", "valor": 123}' \
  --count 10
```

#### Com logs detalhados

```bash
python call_api.py \
  --method get \
  --endpoint https://api.exemplo.com/dados \
  --count 100 \
  --workers 20 \
  --timeout 60 \
  --verbose
```

### Parâmetros disponíveis

| Parâmetro    | Tipo    | Obrigatório | Padrão | Descrição                                    |
|--------------|---------|-------------|--------|----------------------------------------------|
| `--method`   | string  | Não         | get    | Método HTTP (get ou post)                    |
| `--endpoint` | string  | Sim         | -      | URL do endpoint da API                       |
| `--payload`  | string  | Não*        | -      | Payload JSON para POST (*obrigatório em POST)|
| `--count`    | int     | Não         | 1      | Número de requisições a realizar             |
| `--workers`  | int     | Não         | 10     | Número de workers paralelos                  |
| `--timeout`  | int     | Não         | 30     | Timeout em segundos para cada requisição     |
| `--verbose`  | flag    | Não         | -      | Habilita logs detalhados                     |

## ⚙️ Configuração

Para personalizar headers ou o payload padrão, edite a configuração no arquivo [call_api.py](call_api.py#L216-L223):

```python
config = APIConfig(
    endpoint=args.endpoint,
    headers={
        "Content-Type": "application/json",
        # "Authorization": "Bearer SEU_TOKEN"  # Adicione se necessário
    },
    payload={
        "example": "data",
        "timestamp": "2024-01-01"
    }
)
```

## 📊 Saída

O script exibe:
- Logs de progresso durante a execução
- Resumo final com número de requisições bem-sucedidas e falhas
- Respostas de cada requisição (quando em modo verbose)

Exemplo de saída:

```
2024-01-01 10:00:00 - INFO - Iniciando 20 requisições com 5 workers
2024-01-01 10:00:05 - INFO - Requisições concluídas - Sucesso: 20, Falhas: 0

Response [1]: {'USDBRL': {'code': 'USD', 'high': '5.12', ...}}
Response [2]: {'USDBRL': {'code': 'USD', 'high': '5.12', ...}}
...
```

## 🛠️ Desenvolvimento

### Estrutura do projeto

```
.
├── call_api.py      # Script principal
├── pyproject.toml   # Configuração do projeto e dependências
└── README.md        # Este arquivo
```

### Dependências

- `httpx>=0.28.1` - Cliente HTTP assíncrono de alto desempenho

## 📝 Licença

Este projeto é de código aberto e está disponível para uso livre.

## 🤝 Contribuições

Contribuições são bem-vindas! Sinta-se à vontade para abrir issues ou pull requests.
