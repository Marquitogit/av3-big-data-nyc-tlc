"""
main.py
-------
Orquestrador Completo do Pipeline - Trabalho Avaliativo AV3
Disciplina: Análises de Negócios com Uso de Big Data

Executa na ordem correta todas as etapas do projeto:
  1. src/01_obtencao_importacao.py  (Obtenção dos 6 arquivos .parquet oficiais e auditoria volumétrica)
  2. src/02_limpeza_preparacao.py   (Higienização de 8 problemas de qualidade e avaliação de normalização)
  3. src/03_analise_estatistica.py  (Análise exploratória, testes de hipóteses e geração de 8 gráficos 300 DPI)
  4. src/04_gerar_relatorio_pdf.py  (Compilação automatizada do Relatório Técnico em PDF)
"""

import subprocess
import sys
import time
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
SRC_DIR = BASE_DIR / "src"

SCRIPTS_ORDER = [
    "01_obtencao_importacao.py",
    "02_limpeza_preparacao.py",
    "03_analise_estatistica.py",
    "04_gerar_relatorio_pdf.py",
]


def main() -> None:
    start_all = time.time()
    print("#" * 80)
    print("INICIANDO PIPELINE COMPLETO - AV3: ANÁLISES DE NEGÓCIOS COM USO DE BIG DATA")
    print("#" * 80)

    for idx, script_name in enumerate(SCRIPTS_ORDER, start=1):
        script_path = SRC_DIR / script_name
        if not script_path.exists():
            print(f"[ERRO] Script não encontrado: {script_path}")
            sys.exit(1)

        print(f"\n>>> [{idx}/{len(SCRIPTS_ORDER)}] Executando {script_name}...")
        t0 = time.time()
        result = subprocess.run([sys.executable, str(script_path)], cwd=str(BASE_DIR), check=False)
        elapsed = time.time() - t0

        if result.returncode != 0:
            print(f"[ERRO] Falha na execução de {script_name} (código {result.returncode}).")
            sys.exit(result.returncode)
        print(f">>> [{idx}/{len(SCRIPTS_ORDER)}] {script_name} concluído em {elapsed:.2f}s.")

    total_elapsed = time.time() - start_all
    print("\n" + "#" * 80)
    print(f"PIPELINE CONCLUÍDO COM SUCESSO EM {total_elapsed:.2f} SEGUNDOS!")
    print("• Dados processados (.parquet): data/processed/")
    print("• Tabelas analíticas (.csv):    results/tables/")
    print("• Gráficos 300 DPI (.png):      results/figures/")
    print("• Relatório final (.pdf):       docs/Relatorio_AV3_Big_Data.pdf")
    print("#" * 80)


if __name__ == "__main__":
    main()
