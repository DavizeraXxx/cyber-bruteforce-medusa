# Relatório de testes — Força bruta com Medusa

> Modelo para você preencher com os dados do **seu** laboratório.
> Substitua os campos entre colchetes. Anexe os prints em `/images`.

## 1. Identificação

- **Autor:** Davi — Why`</>` (github.com/DavizeraXxx)
- **Data dos testes:** [dd/mm/aaaa]
- **Curso:** Bootcamp Cyber Security — DIO
- **Escopo:** laboratório pessoal, isolado (rede host-only), VMs próprias.

## 2. Ambiente

| Item | Valor |
|---|---|
| Hypervisor | VirtualBox [versão] |
| VM atacante | Kali Linux — IP 192.168.56.10 |
| VM alvo | Metasploitable 2 — IP 192.168.56.101 |
| Rede | Interna / host-only, sem internet |

## 3. Reconhecimento (Nmap)

Comando:
```
nmap -p 21,80,139,445 -sV 192.168.56.101
```
Resultado resumido:

| Porta | Serviço | Versão |
|---|---|---|
| 21 | ftp | vsftpd 2.3.4 |
| 80 | http | Apache (DVWA) |
| 139/445 | smb | Samba 3.0.20 |

## 4. Execução dos cenários

### 4.1 FTP
- Comando: `medusa -h 192.168.56.101 -U wordlists/usuarios.txt -P wordlists/senhas.txt -M ftp`
- Credencial encontrada: `msfadmin` / `msfadmin`
- Validação do acesso: login no FTP com `230 Login successful`
- Evidências: `images/06-ftp-nmap.png`, `images/07-ftp-medusa.png`, `images/08-ftp-login.png`

### 4.2 DVWA (web)
- Comando: `medusa -h 192.168.56.101 -U wordlists/usuarios.txt -P wordlists/senhas.txt -M http` (com os parâmetros de FORM/DIR do DVWA)
- Credenciais encontradas: `admin/123456`, `root/123456`, `user/password`, entre outras
- Evidência: `images/02-dvwa-bruteforce.png`

### 4.3 SMB (enumeração + password spraying)
- Enumeração: `smbclient -L` (compartilhamentos) e `enum4linux` (usuários)
- Comando: `medusa -h 192.168.56.101 -U wordlists/usuarios.txt -P wordlists/senhas.txt -M smbnt -t 2`
- Resultado: `msfadmin` / `msfadmin` — acesso ao `ADMIN$`
- Evidências: `images/03-smb-enum-shares.png`, `images/04-smb-enum-users.png`, `images/05-smb-spraying.png`

## 5. Vulnerabilidades e mitigações

| Serviço | Vulnerabilidade | Impacto | Mitigação recomendada |
|---|---|---|---|
| FTP | Senha fraca/padrão | Acesso total aos arquivos | Senha forte, SFTP, fail2ban, MFA |
| Web (DVWA) | Sem lockout/rate limit | Sequestro de conta | CAPTCHA, lockout, rate limit, MFA |
| SMB | Senha fraca + SMBv1 | Acesso a compartilhamentos | Senha forte, desabilitar SMBv1, lockout |

## 6. Conclusão e aprendizados

[Escreva, com suas palavras, as principais dificuldades, o que te surpreendeu
e o que você levaria para um ambiente real.]
