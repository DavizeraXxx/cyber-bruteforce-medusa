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
| VM atacante | Kali Linux — IP [192.168.56.10] |
| VM alvo | Metasploitable 2 — IP [192.168.56.20] |
| Rede | Interna / host-only, sem internet |

## 3. Reconhecimento (Nmap)

Comando:
```
nmap -p 21,80,139,445 -sV [IP_ALVO]
```
Resultado resumido:

| Porta | Serviço | Versão |
|---|---|---|
| 21 | ftp | [vsftpd x.x] |
| 80 | http | [Apache] |
| 445 | smb | [Samba] |

## 4. Execução dos cenários

### 4.1 FTP
- Comando: `medusa -h [IP] -U wordlists/usuarios.txt -P wordlists/senhas.txt -M ftp`
- Credencial encontrada: [usuário / senha]
- Validação do acesso: [descreva o login FTP bem-sucedido]
- Evidência: `images/01-ftp-medusa.png`

### 4.2 DVWA (web)
- Comando / parâmetros que funcionaram: [cole aqui]
- Credencial encontrada: [ ]
- Evidência: `images/02-dvwa-bruteforce.png`

### 4.3 SMB (password spraying)
- Enumeração de usuários: [ferramenta e resultado]
- Comando: `medusa -h [IP] -U wordlists/usuarios.txt -p "[senha]" -M smbnt`
- Resultado: [ ]
- Evidência: `images/03-smb-spraying.png`

## 5. Vulnerabilidades e mitigações

| Serviço | Vulnerabilidade | Impacto | Mitigação recomendada |
|---|---|---|---|
| FTP | Senha fraca/padrão | Acesso total aos arquivos | Senha forte, SFTP, fail2ban, MFA |
| Web (DVWA) | Sem lockout/rate limit | Sequestro de conta | CAPTCHA, lockout, rate limit, MFA |
| SMB | Senha fraca + SMBv1 | Acesso a compartilhamentos | Senha forte, desabilitar SMBv1, lockout |

## 6. Conclusão e aprendizados

[Escreva, com suas palavras, as principais dificuldades, o que te surpreendeu
e o que você levaria para um ambiente real.]
