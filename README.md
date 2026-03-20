# CLI Tool em Python
Uma aplicação utilitária de **Linha de Comando (CLI)** desenvolvida para proporcionar agilidade e automação de tarefas diretamente através do terminal do sistema operacional.
## Destaques da Ferramenta

- **Processamento de Argumentos:** Suporte a parâmetros dinâmicos passados via shell.
- **Interface Minimalista:** Execução leve e focada em performance, sem consumo de recursos gráficos.
- **Documentação Integrada:** Uso de flags de ajuda (help) para guiar o usuário na utilização.
- **Extensibilidade:** Estrutura modular que permite adicionar novos comandos facilmente.

## Status de Desenvolvimento
- [x] Implementar parser de argumentos básico
- [x] Criar sistema de ajuda interativo
- [ ] Adicionar suporte a arquivos de configuração (.env ou .json)
- [ ] Criar instalador global via Pip
## Exemplo de Código (Argumentos)
Abaixo, um exemplo clássico de como a ferramenta utiliza a biblioteca *argparse* para capturar comandos:
```python

import argparse
parser = argparse.ArgumentParser(description="Minha CLI Utility")
parser.add_argument("--nome", help="Seu nome para saudação")
parser.add_argument("--executar", action="store_true", help="Ativa a função principal")
args = parser.parse_args()
if args.executar:
print(f"Olá, {args.nome}! Executando tarefa...")

```
## Como Utilizar
> [!TIP]
> Para listar todos os comandos disponíveis e entender como a ferramenta funciona, basta executar o script com a flag `--help` no seu terminal.
## Guia de Comandos Básicos
| Comando | Descrição | Exemplo |
| --- | --- | --- |
| --help | Exibe o manual de instruções | python main.py --help |
| --versao | Mostra a versão atual do script | python main.py -v |
| --saida | Define o diretório de destino | python main.py --saida ./logs |
