# Arquitetura do MCP Bridge

O MCP Bridge é um servidor de ferramentas. Um cliente de IA compatível descobre as ferramentas disponíveis e pode chamá-las durante uma conversa. O modelo de IA fica no cliente; este projeto não contém nem hospeda um modelo.

## Caminho de uma chamada

1. A pessoa faz uma solicitação no aplicativo de IA.
2. O aplicativo, se aceitar MCP e decidir usar uma ferramenta, envia uma chamada ao servidor MCP Bridge.
3. O servidor valida os parâmetros da ferramenta.
4. A ferramenta consulta a API oficial permitida ou executa uma função local restrita.
5. O servidor devolve apenas os campos selecionados ao aplicativo.
6. O aplicativo apresenta a resposta à pessoa.

O comportamento de confirmação de ferramentas depende do cliente. O MCP Bridge não pode obrigar um host a mostrar uma janela de confirmação.

## Dois transportes

- **`stdio`:** o cliente de desktop inicia o processo local e se comunica por entrada e saída padrão. É a opção local recomendada. O cliente precisa suportá-la e executar Python 3.11+ no ambiente configurado.
- **Streamable HTTP:** o servidor escuta um endpoint `/mcp`. O código exige `MCP_BEARER_TOKEN` ao escutar fora do loopback. A barreira bearer é compartilhada e não implementa OAuth. Uma conexão remota pública ainda precisa de HTTPS, gestão segura de segredos e um cliente que aceite esse método de autenticação.

## Conectores atuais

- **GitHub:** pesquisa repositórios públicos com a API pública, sem token de conta. Não lê repositórios privados nem modifica GitHub.
- **TikTok:** usa a Display API após autorização do usuário. Perfil requer o escopo `user.info.basic`; lista de vídeos requer `video.list`. Não publica, remove, baixa nem altera vídeos.
- **Redação de texto:** aplica regras locais para padrões conhecidos de credenciais. Não garante detecção completa de dados sensíveis.

O diagrama-fonte está em [`arquitetura.mmd`](arquitetura.mmd). O README exibe a versão renderizada para facilitar a leitura.
