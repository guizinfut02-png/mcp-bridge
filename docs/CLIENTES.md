# Compatibilidade de clientes MCP

A compatibilidade depende do cliente de IA, do plano, do tipo de conta e do transporte. O protocolo MCP não habilita integrações em aplicativos que não implementam MCP.

## Situação documentada

| Cliente ou contexto | Transporte descrito nas fontes oficiais | O que isso significa para o MCP Bridge |
|---|---|---|
| Claude Code | Servidor local `stdio` e servidor remoto HTTP | Pode usar o modo local ou remoto conforme a configuração e as permissões da conta. |
| Claude remoto / API | Conector a servidores remotos MCP | Precisa de endpoint acessível, autenticação e servidor confiável. |
| ChatGPT Business | Conexões MCP personalizadas no ChatGPT web | O workspace e os administradores controlam criação e publicação de conexões. |
| ChatGPT Enterprise/Edu | Conexões MCP personalizadas no ChatGPT web | Permissões e controles administrativos do workspace se aplicam. |
| ChatGPT Android ou plano não mencionado | A documentação consultada não garante a conexão personalizada MCP | Não anunciar compatibilidade até o cliente confirmar suporte nessa plataforma e conta. |
| Outros apps de IA para Windows ou celular | Varia por produto | É necessário verificar se o app implementa MCP e aceita o transporte/autenticação disponíveis. |

A tabela reflete a documentação oficial consultada em **31 de dezembro de 2026**. Os produtos podem mudar; consulte as páginas oficiais antes de configurar uma implantação.

## Transporte que combina com cada cenário

- **Mesmo computador Windows:** use `stdio` com um cliente desktop que aceite servidor MCP local.
- **Outro dispositivo ou serviço na nuvem:** use Streamable HTTP em endpoint HTTPS acessível. O servidor precisa permanecer disponível e a autenticação precisa ser compatível com o cliente.
- **Celular:** o aplicativo precisa aceitar servidor remoto. Ter MCP instalado no PC não faz a conexão aparecer automaticamente no telefone.

## Fontes oficiais

- [Claude Code MCP](https://docs.anthropic.com/en/docs/claude-code/mcp)
- [Claude remote MCP servers](https://docs.anthropic.com/en/docs/agents-and-tools/remote-mcp-servers)
- [OpenAI: conectar servidores MCP personalizados ao ChatGPT](https://help.openai.com/en/articles/12584461-connecting-custom-mcp-servers-in-chatgpt)
- [SDK oficial Python do MCP: transportes](https://py.sdk.modelcontextprotocol.io/run/)
