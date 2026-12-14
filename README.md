# Força bruta com Medusa e Kali Linux

Projeto que fiz no bootcamp de Cyber Security da [DIO](https://www.dio.me/). A ideia foi montar um laboratório fechado pra entender, na prática, como funciona um ataque de força bruta em serviços como FTP, formulário web e SMB — e, principalmente, o que dá pra fazer pra se proteger disso.

Deixo logo um aviso importante antes de qualquer coisa.

## Aviso

Tudo aqui foi feito dentro de um laboratório meu, isolado, com máquinas que já vêm propositalmente vulneráveis pra estudo (Metasploitable 2 e DVWA). As VMs ficam numa rede interna, sem internet e sem encostar em nada de terceiros.

Não use nada disso contra sistema, rede ou conta que não seja sua ou que você não tenha autorização por escrito pra testar. No Brasil isso é crime (Lei 12.737/2012). O objetivo do projeto é defensivo: mostrar por que senha fraca e serviço mal configurado são um problema, e como corrigir.

## O que eu quis aprender aqui

- Como funciona um ataque de força bruta em serviços diferentes (FTP, web e SMB)
- Usar o Kali e o Medusa pra auditar senhas num ambiente controlado
- Enxergar o ataque pela ótica de quem defende, pra entender as contramedidas
- Documentar o processo de um jeito que outra pessoa consiga seguir

## Como montei o laboratório

Usei duas máquinas virtuais no VirtualBox, as duas em **rede interna (host-only)**. Não deixei NAT nem bridge ligados de propósito, pra garantir que nada saísse pra internet.

- **Kali Linux** — máquina de onde rodei o Medusa e o Nmap. No meu caso ficou com IP `192.168.56.10`.
- **Metasploitable 2** — o alvo. Ficou com `192.168.56.101`. O DVWA já vem instalado dentro dele.

Pra confirmar os IPs usei `ip a` no Kali e `ifconfig` no Metasploitable (o login dele é `msfadmin` / `msfadmin`). Depois testei se as duas se enxergavam:

```bash
ping -c 3 192.168.56.101
```

O DVWA abre em `http://192.168.56.101/dvwa` (login `admin` / `password`). Nos primeiros testes deixei o nível de segurança dele em **low**.

## Entendendo a força bruta

Força bruta é basicamente tentar adivinhar usuário e senha testando muitas combinações de forma automática até acertar. As variações que mais apareceram no estudo:

- **Ataque de dicionário** — testa palavras de uma lista (as senhas mais comuns, vazamentos). É o mais usado no dia a dia.
- **Password spraying** — em vez de martelar uma conta com mil senhas, testa poucas senhas comuns contra muitos usuários. É esperto porque foge do bloqueio por tentativas.
- **Força bruta pura** — testa todas as combinações possíveis de caracteres. Só vale pra senha bem curta.

O Medusa é a ferramenta que amarra tudo isso: ele testa as combinações em paralelo e tem módulos prontos pra FTP, HTTP, SMB, SSH e vários outros.

## Antes de atacar: reconhecimento

A primeira coisa foi olhar o que estava aberto no alvo, com o Nmap:

```bash
nmap -p 21,80,139,445 -sV 192.168.56.101
```

Isso me mostrou os serviços abertos no alvo — entre eles o SMB (portas 135/139/445), o servidor web do DVWA e o FTP.

![Nmap mostrando os serviços abertos no alvo](images/01-nmap.png)

As listas de usuário e senha que usei estão na pasta [`wordlists`](wordlists/). São listas curtas de propósito, com senhas fracas e padrão (as do próprio Metasploitable), só pra mostrar como senha ruim cai rápido.

## Cenário 1 — FTP

Comecei confirmando que o FTP estava mesmo aberto:

```bash
nmap -p 21 -sV 192.168.56.101
```

Era um **vsFTPd 2.3.4**:

![Nmap na porta 21 mostrando o vsFTPd 2.3.4](images/06-ftp-nmap.png)

Com isso, rodei o Medusa contra o serviço:

```bash
medusa -h 192.168.56.101 -U wordlists/usuarios.txt -P wordlists/senhas.txt -M ftp
```

As flags: `-h` é o alvo, `-U` a lista de usuários, `-P` a lista de senhas e `-M` o serviço. Ele achou a conta `msfadmin` com a senha `msfadmin` — `ACCOUNT FOUND ... [SUCCESS]`:

![Medusa encontrando a credencial do FTP](images/07-ftp-medusa.png)

Pra confirmar que funcionava de verdade, entrei no FTP na mão:

```bash
ftp 192.168.56.101
```

O servidor aceitou o login com um `230 Login successful` — acesso liberado com uma senha fraquíssima:

![Login no FTP bem-sucedido](images/08-ftp-login.png)

## Cenário 2 — formulário web (DVWA)

Esse deu mais trabalho. Pra atacar um login web, o Medusa precisa saber a URL do formulário, os nomes dos campos, qual texto aparece quando a senha está errada e o cookie de sessão. O comando que funcionou pra mim ficou nessa linha:

```bash
medusa -h 192.168.56.101 -U wordlists/usuarios.txt -P wordlists/senhas.txt -M http \
       -m DIR:/dvwa/vulnerabilities/brute/ \
       -m FORM:"username=^USER^&password=^PASS^&Login=Login" \
       -m DENY-SIGNAL:"Username and/or password incorrect"
```

Vale avisar que essa sintaxe muda conforme a versão do Medusa e a configuração do DVWA (cookie, token). Tive que ajustar até funcionar — e acho que essa parte de "quebrar a cabeça" foi onde eu mais aprendi. No fim ele achou várias contas com senhas fracas, tipo `123456` e `password`.

![Medusa rodando contra o formulário de login do DVWA](images/02-dvwa-bruteforce.png)

## Cenário 3 — enumeração e password spraying no SMB

Antes de testar senhas, olhei o que o SMB expunha. Com o `smbclient` dá pra listar os compartilhamentos:

```bash
smbclient -L //192.168.56.101 -U msfadmin
```

![smbclient listando os compartilhamentos SMB](images/03-smb-enum-shares.png)

E com o `enum4linux` peguei a lista de usuários da máquina:

```bash
enum4linux -U 192.168.56.101
```

![enum4linux listando os usuários da máquina](images/04-smb-enum-users.png)

Com os usuários em mãos, fiz o password spraying: em vez de martelar uma conta com mil senhas, testei uma lista curta de senhas comuns contra vários usuários — assim é menos provável disparar um bloqueio por tentativas.

```bash
medusa -h 192.168.56.101 -U wordlists/usuarios.txt -P wordlists/senhas.txt -M smbnt -t 2
```

No meu lab a conta `msfadmin` caiu com a senha `msfadmin` (`ACCOUNT FOUND ... [SUCCESS (ADMIN$ - Access Allowed)]`).

![Medusa encontrando a credencial via SMB](images/05-smb-spraying.png)

## A parte que mais importa: como se defender

Fazer o ataque só valeu a pena porque me obrigou a pensar em como barrar cada um deles. Deixei alguns arquivos de apoio na pasta [`configs`](configs/).

**Senha forte e política de senha.** Mínimo de 12 a 14 caracteres, nada de senha comum ou reaproveitada. No Linux dá pra forçar isso com o `pam_pwquality`.

**Bloqueio por tentativas.** Foi o que mais chamou atenção: com o `fail2ban`, depois de X tentativas erradas o IP é banido e o ataque simplesmente para. Minha config de exemplo está em [`configs/fail2ban-jail.local`](configs/fail2ban-jail.local).

**MFA (segundo fator).** Na prática é a defesa mais forte: mesmo que o atacante acerte a senha, sem o segundo fator ele não entra.

**Endurecer os serviços.** Trocar FTP por SFTP; no SSH, desligar login de senha e usar chave (exemplo em [`configs/sshd_config_hardening.conf`](configs/sshd_config_hardening.conf)); no SMB, desligar o SMBv1.

**Monitorar.** Dá pra perceber o ataque olhando os logs. Fiz um script simples em [`scripts/analisa_logs.py`](scripts/analisa_logs.py) que lê o `auth.log` e aponta os IPs com muitas falhas de login em pouco tempo — que é a cara de uma força bruta.

Resumindo o que cada ataque pede de defesa:

| Ataque | Defesas principais |
|---|---|
| Força bruta FTP | senha forte, fail2ban, SFTP, MFA |
| Força bruta web (DVWA) | rate limit, CAPTCHA, bloqueio por tentativas, MFA |
| Password spraying SMB | senha forte, bloqueio por tentativas, desligar SMBv1, MFA |

## O que tem no repositório

```
desafio-medusa-bruteforce/
├── README.md
├── wordlists/     listas curtas usadas no lab
├── scripts/       script defensivo + comandos documentados
├── configs/       fail2ban e hardening de SSH
├── docs/          relatório dos testes
└── images/        meus prints
```

## O que ficou de aprendizado

O que mais me marcou foi a velocidade: uma senha fraca cai em segundos. Depois disso, "use senha forte e MFA" deixou de ser conselho chato e virou algo que eu entendo o porquê.

Entender o lado do atacante também fez cada defesa fazer mais sentido — pra cada flag do Medusa tem uma contramedida do outro lado. E separar o laboratório da internet me ensinou que fazer isso com responsabilidade é parte do trabalho, não um detalhe.

## Referências

- [DIO](https://www.dio.me/)
- [Kali Linux](https://www.kali.org/)
- [DVWA](https://github.com/digininja/DVWA)
- [Medusa (wiki)](https://github.com/jmk-foofus/medusa/wiki)
- [Nmap](https://nmap.org/book/man.html)
- [OWASP — Blocking Brute Force Attacks](https://owasp.org/www-community/controls/Blocking_Brute_Force_Attacks)

---

Davi (Why`</>`) — [github.com/DavizeraXxx](https://github.com/DavizeraXxx)
