#!/usr/bin/env python3

"""
Pynames - Ferramenta CLI Avançada para Renomear Arquivos em Lote.

Uma ferramenta de portfólio robusta que vai além do básico,
incluindo modo de simulação (dry-run), detecção de conflitos,
suporte a padrões sequenciais e feedback colorido.
"""

import argparse
import os
import sys
import re

# --- Bloco de Cores ANSI para o "Fator Wow" ---
# (Funciona na maioria dos terminais modernos)
class c:
    """Classe de conveniência para cores de terminal."""
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    END = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'

def natural_sort_key(s):
    """
    Chave de ordenação "natural" para que 'foto_10.jpg' venha depois de 'foto_2.jpg'.
    """
    return [int(text) if text.isdigit() else text.lower()
            for text in re.split('([0-9]+)', s)]

def main():
    """Função principal que configura o argparse e inicia o processo."""
    
    # --- Configuração do argparse ---
    parser = argparse.ArgumentParser(
        description=f"{c.BOLD}{c.BLUE}Pynames - Renomeador de Arquivos em Lote{c.END}",
        formatter_class=argparse.RawTextHelpFormatter,
        epilog=f"""
{c.BOLD}Exemplos de Uso:{c.END}

  1. {c.BOLD}Renomeação Sequencial (Modo Padrão):{c.END}
     Use {{n}} para o número e {{ext}} para a extensão.
     {c.GREEN}python rename.py *.jpg --pattern "viagem-{{n:03d}}{{ext}}"{c.END}
     (Renomeia para: viagem-001.jpg, viagem-002.jpg, ...)

     Use {{name}} para o nome original (sem extensão):
     {c.GREEN}python rename.py *.png --pattern "{{n}}-{{name}}{{ext}}" --start 5{c.END}
     (Renomeia para: 5-logo_antigo.png, 6-icone.png, ...)

  2. {c.BOLD}Adicionar Prefixo/Sufixo (Modo Modificador):{c.END}
     {c.GREEN}python rename.py *.txt --prefix "doc_"{c.END}
     (Renomeia 'relatorio.txt' para 'doc_relatorio.txt')

  3. {c.BOLD}Substituir Texto:{c.END}
     {c.GREEN}python rename.py *.* --replace "draft:final"{c.END}
     (Renomeia 'relatorio_draft.pdf' para 'relatorio_final.pdf')

  4. {c.BOLD}Combinar Modificadores (executa na ordem: prefix, suffix, replace):{c.END}
     {c.GREEN}python rename.py *.md --prefix "new_" --replace "_":"-" --suffix "-v2"{c.END}

  5. {c.BOLD}MODO SEGURO (Simulação):{c.END}
     {c.GREEN}python rename.py *.jpg --pattern "ferias-{{n}}{{ext}}" --dry-run{c.END}
     (Apenas mostra o que seria feito, sem alterar arquivos)
"""
    )

    # --- Argumentos ---
    parser.add_argument('files', nargs='+',
                        help="Os arquivos a serem renomeados. Use globbing (ex: *.jpg).")

    # Grupo 1: Modo Padrão (Sequencial)
    pattern_group = parser.add_argument_group(f'{c.BOLD}Modo Padrão Sequencial{c.END}')
    pattern_group.add_argument('--pattern',
                               help="Define um padrão sequencial. Use {n} para o número, "
                                    "{name} para o nome original e {ext} para a extensão.")
    pattern_group.add_argument('--start', type=int, default=1,
                               help="Número inicial para a tag {n} (default: 1).")
    pattern_group.add_argument('--pad', type=int, default=0,
                               help="[Obsoleto: use a formatação {n:03d} no pattern]")


    # Grupo 2: Modo Modificador (não pode ser usado com --pattern)
    modifier_group = parser.add_argument_group(f'{c.BOLD}Modo Modificador (Empilhável){c.END}')
    modifier_group.add_argument('-p', '--prefix', help="Adiciona um prefixo ao nome.")
    modifier_group.add_argument('-s', '--suffix', help="Adiciona um sufixo (antes da extensão).")
    modifier_group.add_argument('-r', '--replace', dest='replacements', action='append',
                                help="Substitui texto. Formato: 'antigo:novo'. Pode ser usado várias vezes.")
    modifier_group.add_argument('-e', '--extension',
                                help="Força uma nova extensão (inclua o '.'). Ex: '.jpg'")

    # Opções de Segurança e Execução
    safety_group = parser.add_argument_group(f'{c.BOLD}Opções de Segurança e Execução{c.END}')
    safety_group.add_argument('-d', '--dry-run', action='store_true',
                              help="Modo de simulação. Mostra as mudanças sem executá-las.")
    safety_group.add_argument('-f', '--force', action='store_true',
                              help="Força a renomeação mesmo se o arquivo de destino já existir (PERIGOSO).")

    args = parser.parse_args()

    # --- Validação de Argumentos ---
    if args.pattern and (args.prefix or args.suffix or args.replacements or args.extension):
        print(f"{c.RED}Erro: Você não pode usar --pattern em conjunto com "
              f"--prefix, --suffix, --replace ou --extension.{c.END}")
        sys.exit(1)

    if not args.pattern and not (args.prefix or args.suffix or args.replacements or args.extension):
        print(f"{c.RED}Erro: Nenhuma operação de renomeação especificada.{c.END}")
        print("Use --pattern para renomeação sequencial ou --prefix/--suffix/--replace para modificações.")
        sys.exit(1)

    process_files(args)


def process_files(args):
    """Lógica principal para processar e renomear os arquivos."""
    
    # Ordenação natural garante que 10.jpg venha depois de 2.jpg
    files_to_process = sorted(args.files, key=natural_sort_key)
    
    counter = args.start
    rename_plan = [] # Armazena tuplas (antigo_path, novo_path)
    all_new_paths = set() # Para detectar conflitos dentro do lote
    has_errors = False

    # --- Etapa 1: Construir o Plano de Renomeação ---
    for old_path in files_to_process:
        if not os.path.isfile(old_path):
            print(f"{c.YELLOW}Aviso: '{old_path}' não é um arquivo ou não foi encontrado. Pulando.{c.END}")
            continue

        directory = os.path.dirname(old_path)
        original_full_name = os.path.basename(old_path)
        original_name, original_ext = os.path.splitext(original_full_name)

        new_name = original_name
        new_ext = original_ext

        if args.pattern:
            # --- Modo Padrão Sequencial ---
            try:
                new_full_name = args.pattern.format(
                    n=counter,
                    name=original_name,
                    ext=original_ext
                )
                new_path = os.path.join(directory, new_full_name)
                counter += 1
            except (KeyError, ValueError) as e:
                print(f"{c.RED}Erro no formato do --pattern: '{args.pattern}'{c.END}")
                print(f"{c.RED}Detalhe: {e}{c.END}")
                print(f"Lembre-se: use {{n}}, {{name}}, {{ext}}.")
                has_errors = True
                continue

        else:
            # --- Modo de Modificadores Empilhados ---
            if args.prefix:
                new_name = args.prefix + new_name
            if args.suffix:
                new_name = new_name + args.suffix
            if args.replacements:
                for rep in args.replacements:
                    try:
                        old_txt, new_txt = rep.split(':', 1)
                        new_name = new_name.replace(old_txt, new_txt)
                    except ValueError:
                        print(f"{c.RED}Erro: Formato de --replace inválido: '{rep}'. Use 'antigo:novo'.{c.END}")
                        has_errors = True
                        continue
            if args.extension:
                new_ext = args.extension
            
            new_path = os.path.join(directory, new_name + new_ext)
        
        # Adiciona ao plano
        rename_plan.append((old_path, new_path))
        all_new_paths.add(new_path)

    if has_errors:
        print(f"\n{c.RED}Erros encontrados. Abortando antes de executar.{c.END}")
        sys.exit(1)

    # --- Etapa 2: Validar o Plano e Mostrar (Dry Run) ---
    print(f"\n{c.BOLD}Plano de Renomeação:{c.END} ({len(rename_plan)} arquivos)")
    
    has_collisions = False
    files_to_rename = [] # Lista final de (antigo, novo) desconsiderando os que não mudam

    for old, new in rename_plan:
        if old == new:
            print(f"  {c.BLUE}Manter: {os.path.basename(old)}{c.END}")
            continue
        
        files_to_rename.append((old, new))
        collision = False
        
        # Conflito: 1. O novo arquivo já existe E não estamos forçando
        #           2. O novo arquivo é o *mesmo* que um arquivo antigo
        #              (que não seja ele mesmo) - Ex: A->B, C->B
        if not args.force and (os.path.exists(new) or len([p for o, p in rename_plan if p == new]) > 1):
             collision = True
             has_collisions = True

        color = c.GREEN
        arrow = "->"
        if collision:
            color = c.RED
            arrow = f"{c.RED}!!>{c.END}"
        if args.dry_run:
            color = c.YELLOW

        print(f"  {color}{os.path.basename(old)} {arrow} {os.path.basename(new)}{c.END}")

    if has_collisions:
        print(f"\n{c.RED}{c.BOLD}ERRO: Colisão de nomes detectada!{c.END}")
        print(f"{c.RED}Um ou mais arquivos de destino já existem ou seriam sobrescritos.{c.END}")
        print(f"{c.RED}Use {c.YELLOW}-f (--force){c.END}{c.RED} para sobrescrever (PERIGOSO). Operação abortada.{c.END}")
        sys.exit(1)

    if not files_to_rename:
        print(f"\n{c.YELLOW}Nenhum arquivo precisa ser renomeado.{c.END}")
        return

    if args.dry_run:
        print(f"\n{c.YELLOW}{c.BOLD}DRY RUN{c.END}{c.YELLOW} concluído. Nenhum arquivo foi alterado.{c.END}")
        return

    # --- Etapa 3: Execução (Com Renomeação em 2 Etapas) ---
    print(f"\n{c.BLUE}Aplicando {len(files_to_rename)} mudanças...{c.END}")

    temp_plan = []
    final_plan = []

    try:
        # Etapa 3a: Renomear todos para nomes temporários
        # Isso evita conflitos (ex: A->B e B->A)
        for old, new in files_to_rename:
            temp_suffix = ".pynames-temp"
            temp_path = new + temp_suffix
            
            i = 0
            while os.path.exists(temp_path): # Garante um nome temp único
                temp_path = f"{new}.pynames-temp{i}"
                i += 1
            
            os.rename(old, temp_path)
            temp_plan.append(temp_path)
            final_plan.append((temp_path, new))

        # Etapa 3b: Renomear dos nomes temporários para os finais
        for temp, new in final_plan:
            os.rename(temp, new)
            
        print(f"{c.GREEN}{c.BOLD}Sucesso!{c.END} {len(files_to_rename)} arquivos foram renomeados.{c.END}")

    except OSError as e:
        print(f"\n{c.RED}{c.BOLD}ERRO DURANTE A OPERAÇÃO:{c.END}")
        print(f"{c.RED}{e}{c.END}")
        print(f"{c.YELLOW}ALERTA: A operação falhou no meio do caminho.{c.END}")
        print(f"{c.YELLOW}Pode ser necessário reverter manualmente arquivos com a extensão '.pynames-temp'.{c.END}")
        sys.exit(1)
    except Exception as e:
        print(f"\n{c.RED}{c.BOLD}UM ERRO INESPERADO OCORREU:{c.END}")
        print(f"{c.RED}{e}{c.END}")
        sys.exit(1)


if __name__ == "__main__":
    # Garante que as cores funcionem no Windows
    if os.name == 'nt':
        os.system('')
    main()