#!/usr/bin/env python3
"""
analisa_logs.py  —  Detector DEFENSIVO de força bruta em logs de autenticação.

Lê um log no estilo do /var/log/auth.log (Linux) e aponta os IPs com muitas
falhas de login num curto intervalo — o padrão típico de um ataque de força
bruta. É a contrapartida defensiva dos cenários de ataque deste projeto:
mostra COMO um defensor percebe o ataque e pode reagir (ex.: banir o IP).

Uso:
    python3 analisa_logs.py /var/log/auth.log
    python3 analisa_logs.py auth.log --limite 5 --janela 60

Sem argumento de arquivo, roda sobre uma amostra embutida para demonstração.
"""

from __future__ import annotations

import argparse
import re
import sys
from collections import defaultdict
from datetime import datetime, timedelta

# Casa linhas de falha de autenticação comuns (SSH/FTP/PAM).
PADRAO_FALHA = re.compile(
    r"(?P<mes>\w{3})\s+(?P<dia>\d+)\s+(?P<hora>\d{2}:\d{2}:\d{2}).*"
    r"(?:Failed password|authentication failure|FAIL LOGIN).*"
    r"(?:from\s+)?(?P<ip>\d{1,3}(?:\.\d{1,3}){3})",
    re.IGNORECASE,
)

AMOSTRA = """\
Dec 13 10:00:01 lab sshd[1001]: Failed password for root from 192.168.56.10 port 51000 ssh2
Dec 13 10:00:03 lab sshd[1002]: Failed password for root from 192.168.56.10 port 51001 ssh2
Dec 13 10:00:05 lab sshd[1003]: Failed password for admin from 192.168.56.10 port 51002 ssh2
Dec 13 10:00:06 lab sshd[1004]: Failed password for admin from 192.168.56.10 port 51003 ssh2
Dec 13 10:00:08 lab sshd[1005]: Failed password for msfadmin from 192.168.56.10 port 51004 ssh2
Dec 13 10:00:09 lab sshd[1006]: Failed password for user from 192.168.56.10 port 51005 ssh2
Dec 13 11:30:00 lab sshd[2001]: Failed password for joao from 192.168.56.55 port 40000 ssh2
Dec 13 12:00:00 lab sshd[3001]: Accepted password for joao from 192.168.56.55 port 40200 ssh2
"""


def parse_timestamp(mes: str, dia: str, hora: str) -> datetime | None:
    # auth.log não traz o ano; assume o ano corrente (suficiente p/ laboratório).
    ano = datetime.now().year
    try:
        return datetime.strptime(f"{ano} {mes} {dia} {hora}", "%Y %b %d %H:%M:%S")
    except ValueError:
        return None


def analisar(linhas, limite: int, janela_seg: int):
    eventos: dict[str, list[tuple[datetime | None, str]]] = defaultdict(list)

    for linha in linhas:
        m = PADRAO_FALHA.search(linha)
        if not m:
            continue
        ts = parse_timestamp(m["mes"], m["dia"], m["hora"])
        eventos[m["ip"]].append((ts, linha.strip()))

    suspeitos = []
    janela = timedelta(seconds=janela_seg)

    for ip, lista in eventos.items():
        total = len(lista)
        pico = total  # fallback se não houver timestamps válidos

        marcas = sorted(ts for ts, _ in lista if ts is not None)
        if marcas:
            # Maior nº de falhas dentro de qualquer janela deslizante.
            pico = 1
            inicio = 0
            for fim in range(len(marcas)):
                while marcas[fim] - marcas[inicio] > janela:
                    inicio += 1
                pico = max(pico, fim - inicio + 1)

        if pico >= limite:
            suspeitos.append((ip, total, pico))

    return sorted(suspeitos, key=lambda x: x[2], reverse=True)


def main() -> int:
    ap = argparse.ArgumentParser(description="Detector defensivo de força bruta em logs.")
    ap.add_argument("arquivo", nargs="?", help="Caminho do log (auth.log). Omitir usa amostra.")
    ap.add_argument("--limite", type=int, default=5, help="Falhas na janela p/ alertar (padrão 5).")
    ap.add_argument("--janela", type=int, default=60, help="Janela em segundos (padrão 60).")
    args = ap.parse_args()

    if args.arquivo:
        try:
            with open(args.arquivo, "r", encoding="utf-8", errors="replace") as f:
                linhas = f.readlines()
        except OSError as e:
            print(f"Erro ao abrir '{args.arquivo}': {e}", file=sys.stderr)
            return 1
        origem = args.arquivo
    else:
        linhas = AMOSTRA.splitlines()
        origem = "(amostra de demonstração)"

    suspeitos = analisar(linhas, args.limite, args.janela)

    print(f"Fonte analisada : {origem}")
    print(f"Critério        : >= {args.limite} falhas em {args.janela}s\n")

    if not suspeitos:
        print("Nenhum IP suspeito encontrado. 🎉")
        return 0

    print(f"{'IP':<18}{'Falhas (total)':<16}{'Pico na janela':<16}")
    print("-" * 50)
    for ip, total, pico in suspeitos:
        print(f"{ip:<18}{total:<16}{pico:<16}")

    print("\n⚠️  Possível força bruta detectada.")
    print("    Ações sugeridas: banir o IP (fail2ban), exigir MFA, revisar senhas.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
