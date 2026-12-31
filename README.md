# MCP Bridge

[![Testes](https://github.com/guizinfut02-png/mcp-bridge/actions/workflows/tests.yml/badge.svg)](https://github.com/guizinfut02-png/mcp-bridge/actions/workflows/tests.yml) [![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/) [![Licença MIT](https://img.shields.io/badge/licen%C3%A7a-MIT-green.svg)](LICENSE) [![MCP](https://img.shields.io/badge/protocolo-MCP-6C5CE7)](https://modelcontextprotocol.io/)

**Uma ponte de ferramentas para clientes de IA que aceitam o Model Context Protocol (MCP).** O mesmo servidor oferece ferramentas locais no Windows e um transporte HTTP para clientes remotos compatíveis. Nesta primeira versão, as integrações são de leitura e o usuário mantém controle das próprias credenciais.

![Imagem conceitual do MCP Bridge: computador, celular e serviços conectados por uma ponte protegida.](assets/hero-mcp-bridge.jpg)

> A imagem acima foi criada com IA para ilustrar a ideia. Não é uma captura de tela do programa e não representa uma conexão real.

**Atenção:** “qualquer app” não significa qualquer aplicativo instalado. O aplicativo precisa ter suporte a MCP. O MCP Bridge não consegue adicionar esse suporte a um app que não o oferece.

## Para que serve

Um cliente de IA, como um aplicativo de assistente, pode usar ferramentas disponibilizadas por um servidor MCP. O servidor recebe a chamada e conversa com a API oficial do serviço autorizado. O modelo de IA continua dentro do cliente escolhido; o MCP Bridge não é um novo modelo de IA.

Uma comparação simples: o cliente de IA pede uma ação, o MCP define o formato desse pedido, e o servidor faz apenas o que suas ferramentas permitem. O protocolo não concede acesso automático a contas nem substitui a autorização do provedor.

## O que já dá para fazer

| Ferramenta MCP | O que faz | Acesso nesta versão |
|---|---|---|
| `bridge_status` | Mostra quais integrações estão configuradas, sem revelar tokens | Local |
| `github_search_repositories` | Pesquisa repositórios públicos por assunto, linguagem ou tópico | Somente leitura; sem token de conta |
| `tiktok_get_profile` | Lê campos básicos do perfil que autorizou o app | Display API oficial; somente leitura |
| `tiktok_list_videos` | Lista metadados de vídeos recentes da conta autorizada | Display API oficial; somente leitura |
| `redact_sensitive_text` | Oculta padrões comuns de tokens, senhas e credenciais em um texto | Local; heurística revisável |

**O MCP Bridge não publica, apaga nem altera vídeos.** Também não executa comandos arbitrários no computador nem dá à IA acesso geral aos seus arquivos. O TikTok exige app de desenvolvedor e autorização do usuário; nesta versão, a configuração do token é técnica e não inclui uma tela de login OAuth pronta.

## Como a conexão funciona

![Ilustração conceitual de um servidor MCP conectando clientes e serviços.](assets/mcp-bridge-visual.jpg)

O diagrama abaixo mostra os caminhos reais que este projeto implementa. O transporte local é `stdio`; o transporte remoto é Streamable HTTP. Os serviços só são chamados pelas ferramentas específicas listadas acima.

![Diagrama técnico do MCP Bridge](docs/arquitetura.png)

A imagem conceitual não substitui o diagrama técnico. Consulte também o [arquivo Mermaid editável](docs/arquitetura.mmd) e a [explicação da arquitetura](docs/ARQUITETURA.md).

## Onde funciona — e onde depende do cliente

| Onde você quer usar | O que precisa existir | Situação |
|---|---|---|
| Windows com cliente MCP de desktop | Cliente que suporte MCP local via `stdio` e Python 3.11+ | Compatível; configuração varia por cliente |
| Outro computador na rede | Cliente MCP com Streamable HTTP, rede alcançável e token | Suportado para teste protegido; não é uma implantação pública |
| Celular | App móvel que aceite MCP remoto e um servidor acessível por HTTPS | Depende do app e de hospedagem persistente; ainda não foi hospedado |
| ChatGPT | Conexão MCP personalizada permitida pela conta/workspace e acesso ao endpoint remoto | A documentação atual descreve suporte no ChatGPT web para Business e Enterprise/Edu, sujeito a permissões do workspace; isso não garante suporte no Android nem em todos os planos |
| Claude | Cliente Claude que aceite o tipo de conexão usado | Claude Code documenta servidores locais e HTTP; disponibilidade no app móvel depende dos recursos da conta |

**“Compatível com MCP” não quer dizer “testado em todos os aplicativos”.** Cada host controla como instala servidores, quais autenticações aceita e se pede confirmação antes de chamar uma ferramenta. Confira a [matriz detalhada de clientes](docs/CLIENTES.md) antes de escolher onde conectar.

## Instalação no Windows

Instale o Python 3.11 ou superior e abra o PowerShell na pasta do projeto:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
```

Para iniciar manualmente o transporte local:

```powershell
python -m mcp_bridge --transport stdio
```

Normalmente o próprio cliente MCP inicia esse processo. Exemplo de configuração genérica — ajuste o caminho da pasta e use a seção de configuração MCP do seu aplicativo:

```json
{
  "mcpServers": {
    "mcp-bridge": {
      "command": "C:\\caminho\\mcp-bridge\\.venv\\Scripts\\python.exe",
      "args": ["-m", "mcp_bridge", "--transport", "stdio"]
    }
  }
}
```

O arquivo de exemplo está em [`examples/cliente-local.json`](examples/cliente-local.json). Os nomes e os locais de configuração mudam entre clientes. No Claude Code, por exemplo, a documentação explica como adicionar servidores pelo comando `claude mcp add`.

## Configuração do TikTok

O conector usa a **Display API oficial** para ler perfil e vídeos. Para ativá-lo, o dono da conta precisa autorizar um app de desenvolvedor TikTok com os escopos aprovados. O perfil básico requer `user.info.basic`; a lista de vídeos requer `video.list`.

Depois de concluir o fluxo oficial de autorização do TikTok, configure o token de acesso apenas no ambiente em que o servidor será iniciado. No PowerShell, a configuração temporária é:

```powershell
$env:TIKTOK_ACCESS_TOKEN = "TOKEN_DE_ACESSO_AUTORIZADO_PELO_USUARIO"
```

Reinicie o servidor e peça ao cliente de IA para chamar `tiktok_get_profile` ou `tiktok_list_videos`. O token não deve ser enviado no chat, salvo em arquivo versionado ou incluído em uma captura de tela. O arquivo `.env.example` contém somente nomes de variáveis e valores vazios.

Este projeto não renova tokens automaticamente. Também não solicita a senha do TikTok. A aprovação de produtos, permissões e uso da API depende das regras publicadas pelo próprio TikTok.

## Uso pelo celular ou pela internet

O modo `stdio` é um processo local iniciado pelo cliente do computador. Um celular não consegue acessá-lo automaticamente. Para acessar de outro dispositivo, é necessário que o app móvel suporte MCP remoto e que o servidor esteja disponível por HTTPS.

O projeto oferece um transporte Streamable HTTP com uma barreira de bearer token. Para testar somente no próprio computador:

```powershell
$env:MCP_BEARER_TOKEN = "gere-um-segredo-aleatorio-com-pelo-menos-24-caracteres"
python -m mcp_bridge --transport streamable-http --host 127.0.0.1 --port 8000
```

O endpoint MCP local é `/mcp`. O servidor recusa escutar fora do próprio computador se `MCP_BEARER_TOKEN` não estiver definido. Essa barreira é uma proteção mínima por segredo compartilhado; ela não é um servidor OAuth e não substitui TLS. Alguns clientes remotos só aceitam OAuth.

**Não exponha a porta HTTP sem TLS diretamente à internet.** Para uso remoto real, ainda é necessário escolher uma hospedagem persistente, configurar HTTPS, proteger/rotacionar segredos e confirmar que o cliente escolhido aceita esse método de autenticação. Nenhuma conta TikTok foi conectada e nenhum servidor foi publicado ou hospedado por este repositório.

## Segurança e limites

- As ferramentas do GitHub e do TikTok são somente de leitura.
- Não há ferramenta de postagem, exclusão, alteração de conta, shell arbitrário ou navegação geral de arquivos.
- Tokens são lidos de variáveis de ambiente e não são devolvidos pelas ferramentas.
- O modo HTTP usa bearer token compartilhado. Não é uma solução completa de autenticação de produção.
- A ferramenta de redação de texto reconhece padrões comuns, mas pode deixar passar segredos ou ocultar texto normal. Revise o resultado antes de compartilhar.
- Um host MCP pode enviar solicitações de ferramentas ao servidor. Conecte somente clientes e servidores em que confia.

Leia a [política de segurança](SECURITY.md) antes de executar o modo remoto.

## Desenvolvimento e testes

O SDK oficial Python do MCP exige Python 3.11 ou mais recente. Para instalar ferramentas de desenvolvimento e rodar verificações:

```bash
python -m pip install -e ".[dev]"
pytest -q
ruff check .
ruff format --check .
```

A suíte cobre validação de entradas, seleção de dados públicos do GitHub, redação heurística, proteção do token e registro das cinco ferramentas. O fluxo MCP também foi testado em `stdio` e Streamable HTTP local. A CI roda os testes e o lint em Python 3.11, 3.12 e 3.13.

Para propor uma mudança, leia [`CONTRIBUTING.md`](CONTRIBUTING.md). O histórico de versões está em [`CHANGELOG.md`](CHANGELOG.md).

## Próximas etapas

1. Implementar autorização OAuth e renovação de token com armazenamento seguro.
2. Adicionar outros conectores oficiais, somente após definir permissões e limites por integração.
3. Preparar implantação remota com HTTPS e autenticação adequada para os clientes escolhidos.
4. Testar as instruções em cada cliente e dispositivo suportados.

A prioridade é ampliar os conectores sem dar permissões desnecessárias. A lista de próximos serviços deve ser decidida com base nas APIs oficiais e na autorização do usuário.

## Referências oficiais

- [SDK oficial Python do Model Context Protocol](https://py.sdk.modelcontextprotocol.io/)
- [TikTok Display API — início rápido](https://developers.tiktok.com/doc/display-api-get-started/)
- [TikTok Content Posting API — requisitos de publicação](https://developers.tiktok.com/doc/content-posting-api-get-started)
- [Diretrizes de compartilhamento do TikTok](https://developers.tiktok.com/doc/content-sharing-guidelines)
- [MCP no Claude Code](https://docs.anthropic.com/en/docs/claude-code/mcp)
- [Servidores MCP personalizados no ChatGPT](https://help.openai.com/en/articles/12584461-connecting-custom-mcp-servers-in-chatgpt)

## English summary

MCP Bridge is a small, read-only-first MCP server for compatible AI hosts. It supports local `stdio` and protected Streamable HTTP, with tools for public GitHub repository search, authorized TikTok profile/video metadata, and heuristic text redaction. It is not hosted, does not implement consumer OAuth or token refresh, and cannot make unsupported Windows or mobile apps MCP-compatible. See the Portuguese guide above for setup, transport limits, and security details.
