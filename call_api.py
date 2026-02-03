import argparse
import asyncio
import logging
import sys
from typing import Dict, Any, Optional
from dataclasses import dataclass
import httpx

#!/usr/bin/env python3
"""
Script para realizar chamadas POST ou GET paralelas a um endpoint API.
Uso: python call_api.py --method <get|post> --endpoint <url> --payload <json> --count 5000 [--workers 10] [--timeout 30]
"""


# Configuração do logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


@dataclass
class APIConfig:
    """Configuração do endpoint API"""
    endpoint: str = "https://api.exemplo.com/endpoint"
    headers: Dict[str, str] = None
    payload: Dict[str, Any] = None
    
    def __post_init__(self):
        if self.headers is None:
            self.headers = {
                "Content-Type": "application/json",
                "User-Agent": "API-Caller/1.0"
            }


class APIClient:
    """Cliente para realizar chamadas paralelas à API"""
    
    def __init__(self, config: APIConfig, timeout: int = 30, method: str = "get"):
        self.config = config
        self.timeout = timeout
        self.method = method
        self.successful_calls = 0
        self.failed_calls = 0

    async def make_get_request(
        self, 
        client: httpx.AsyncClient, 
        request_id: int
    ) -> Optional[Dict[str, Any]]:
        """Realiza uma requisição GET ao endpoint"""
        try:
            response = await client.get(
                self.config.endpoint,
                headers=self.config.headers,
                timeout=self.timeout
            )
            response.raise_for_status()
            self.successful_calls += 1
            logger.debug(f"Requisição {request_id} concluída com sucesso")
            return response.json()
                
        except httpx.HTTPError as e:
            self.failed_calls += 1
            logger.error(f"Erro na requisição {request_id}: {e}")
            return None
        except Exception as e:
            self.failed_calls += 1
            logger.error(f"Erro inesperado na requisição {request_id}: {e}")
            return None
    
    async def make_post_request(
        self, 
        client: httpx.AsyncClient, 
        request_id: int
    ) -> Optional[Dict[str, Any]]:
        """Realiza uma requisição POST ao endpoint"""
        try:
            response = await client.post(
                self.config.endpoint,
                json=self.config.payload,
                headers=self.config.headers,
                timeout=self.timeout
            )
            response.raise_for_status()
            self.successful_calls += 1
            logger.debug(f"Requisição {request_id} concluída com sucesso")
            return response.json()
                
        except httpx.HTTPError as e:
            self.failed_calls += 1
            logger.error(f"Erro na requisição {request_id}: {e}")
            return None
        except Exception as e:
            self.failed_calls += 1
            logger.error(f"Erro inesperado na requisição {request_id}: {e}")
            return None
        
    async def make_request(
        self, 
        client: httpx.AsyncClient, 
        request_id: int
    ) -> Optional[Dict[str, Any]]:
        """Realiza uma requisição ao endpoint com base no método especificado"""
        if self.method == "post":
            return await self.make_post_request(client, request_id)
        else:
            return await self.make_get_request(client, request_id)
    
    async def run_requests(self, count: int, workers: int = 10):
        """Executa múltiplas requisições em paralelo"""
        logger.info(f"Iniciando {count} requisições com {workers} workers")
        
        limits = httpx.Limits(
            max_connections=workers,
            max_keepalive_connections=workers
        )
        
        async with httpx.AsyncClient(limits=limits, verify=True) as client:
            tasks = [
                self.make_request(client, i) 
                for i in range(1, count + 1)
            ]
            
            # Executa as tarefas com limite de concorrência
            results = await asyncio.gather(*tasks, return_exceptions=True)
            
        logger.info(f"Requisições concluídas - Sucesso: {self.successful_calls}, "
                   f"Falhas: {self.failed_calls}")
        
        return results


def parse_arguments():
    """Processa argumentos da linha de comando"""
    parser = argparse.ArgumentParser(
        description="Realiza chamadas POST ou GET paralelas a um endpoint API"
    )

    parser.add_argument(
        "--method",
        type=str,
        default="get",
        help="Método HTTP (post or get) a ser usado (padrão: get)"
    )

    parser.add_argument(
        "--endpoint",
        type=str,
        required=True,
        help="URL do endpoint API"
    )

    parser.add_argument(
        "--payload",
        type=str,
        required=False,
        help="Payload JSON para requisições POST (obrigatório se método for POST)"
    )
    
    parser.add_argument(
        "--count",
        type=int,
        default=1,
        required=False,
        help="Número de requisições a realizar"
    )
    
    parser.add_argument(
        "--workers",
        type=int,
        default=10,
        help="Número de workers paralelos (padrão: 10)"
    )
    
    parser.add_argument(
        "--timeout",
        type=int,
        default=30,
        help="Timeout em segundos para cada requisição (padrão: 30)"
    )
    
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Habilita logs detalhados"
    )
    
    return parser.parse_args()


async def main():
    """Função principal"""
    args = parse_arguments()
    
    if args.verbose:
        logger.setLevel(logging.DEBUG)
    
    # Validações de entrada
    if args.count <= 0:
        logger.error("O número de requisições deve ser maior que zero")
        sys.exit(1)
    
    if args.workers <= 0:
        logger.error("O número de workers deve ser maior que zero")
        sys.exit(1)

    if args.method.lower() not in ["post", "get"]:
        logger.error("Método HTTP inválido. Use 'POST' ou 'GET'.")
        sys.exit(1)
    
    # Configuração da API (CUSTOMIZE AQUI)
    config = APIConfig(
        endpoint=args.endpoint,  # Altere para seu endpoint
        headers={
            "Content-Type": "application/json",
            # "Authorization": "Bearer YOUR_TOKEN"  # Adicione se necessário
        },
        payload={
            "example": "data",
            "timestamp": "2024-01-01"
        }
    )
    
    # Executa as requisições
    client = APIClient(config, timeout=args.timeout, method=args.method.lower())
    
    try:
        responses = await client.run_requests(args.count, args.workers)
        print('\n')
        for line_number, response in enumerate(responses, start=1):
            print(f"Response [{line_number}]: {response}\n")

    except KeyboardInterrupt:
        logger.warning("Execução interrompida pelo usuário")
        sys.exit(130)
    except Exception as e:
        logger.error(f"Erro fatal: {e}")
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())