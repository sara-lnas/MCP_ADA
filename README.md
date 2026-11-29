# Caçador de Vagas (MCP local)

Projeto final **"Meu conector, minha vida"** · Sara Letícia · ADA TECH / 1759

Servidor MCP em Python que organiza a busca de emprego direto pelo Claude: salva vagas,
filtra, ranqueia pelo meu perfil, remove duplicadas e avisa quais candidaturas estão sem
resposta. Os dados ficam 100% locais, em SQLite.

## O problema

Procurar emprego tem volume: dezenas de vagas, cada uma com empresa, tecnologias e
modalidade. Com tudo espalhado entre favoritos, prints e e-mails, é fácil esquecer onde me
candidatei, não cobrar retorno e comparar vagas no achismo. Este conector junta tudo num
lugar só e deixa eu consultar em linguagem natural.

```
Eu → Claude Desktop → Servidor MCP (Docker) → SQLite (volume)
```

## Estrutura

```
├── server.py            # servidor MCP (FastMCP, transporte stdio)
├── requirements.txt     # dependências (mcp[cli] < 2)
├── Dockerfile           # imagem do servidor
├── .dockerignore / .gitignore
├── prompts.md           # prompts de utilização (modelo CPTF), perguntas e respostas
├── apresentacao.html    # apresentação do projeto (7 páginas)
├── apresentacao.pdf     # mesma apresentação em PDF
└── src/img/             # capturas de tela dos testes no Claude Desktop
```

## Requisitos

- **Com Docker (recomendado):** Docker Desktop instalado e aberto, e Claude Desktop.
- **Sem Docker:** Python 3.10+ e Claude Desktop.

> `requirements.txt` fixa `mcp[cli]>=1.2.0,<2`, porque a versão 2.x renomeou o `FastMCP`
> e quebra este código.

## Opção 1: Docker (recomendado)

O servidor usa stdio, então o container roda em modo interativo (`-i`), **sem `-t`**.
O banco fica no volume `vagas-data` (montado em `/data`), então as vagas não se perdem.

**1. Construir a imagem** (dentro da pasta do projeto, com o ponto no final):
```bash
docker build -t mcp_ada .
```
O nome da imagem deve ser em letras minúsculas. Pode ser qualquer um, desde que seja o
mesmo no passo 3.

**2. Testar (opcional):** o terminal deve ficar parado, sem erro; saia com Ctrl+C.
```bash
docker run -i --rm -v vagas-data:/data mcp_ada
```

**3. Conectar ao Claude Desktop:** Configurações → Aplicativo para desktop → Extensões →
Editar configuração, e use:
```json
{
  "mcpServers": {
    "cacador-de-vagas": {
      "command": "docker",
      "args": ["run", "-i", "--rm", "-v", "vagas-data:/data", "mcp_ada"]
    }
  }
}
```

**4.** Salve, feche o Claude por completo (no Windows: ícone perto do relógio → Sair),
deixe o Docker Desktop aberto e abra o Claude de novo. O servidor deve aparecer como
**Em execução**.

## Opção 2: sem Docker

```bash
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt
mcp dev server.py                 # abre o MCP Inspector para testar
```

Configuração do Claude Desktop (caminhos absolutos):
```json
{
  "mcpServers": {
    "cacador-de-vagas": {
      "command": "/caminho/completo/venv/bin/python",
      "args": ["/caminho/completo/server.py"]
    }
  }
}
```
Windows: `"command": "C:\\caminho\\venv\\Scripts\\python.exe"`.

## Tools

| Tool | O que faz |
|---|---|
| `adicionar_vaga` | Salva uma vaga (título, empresa, tecnologias, modalidade...). Bloqueia duplicatas (mesmo título + empresa) |
| `buscar_vagas` | Filtra por termo, status, modalidade e tecnologia |
| `atualizar_status` | Move a vaga no funil e registra observação com data |
| `definir_perfil` | Guarda minhas habilidades e modalidade preferida |
| `ranquear_vagas` | Ordena vagas abertas por compatibilidade (%) e mostra o que falta |
| `followups_pendentes` | Lista candidaturas paradas há N dias |
| `remover_vaga` | Apaga uma vaga pelo número (não dá para desfazer) |
| `remover_duplicadas` | Apaga repetidas, mantendo a mais antiga de cada grupo |
| `resumo_funil` | Conta as vagas por etapa |

Status válidos: `interessada`, `candidatado`, `entrevista`, `oferta`, `recusada`, `descartada`.

## Demonstração

Prompt no modelo CPTF (Contexto, Persona, Tarefa, Formato) e a resposta do Claude usando as
tools do servidor:

| Prompt | Resposta |
|---|---|
| ![Prompt CPTF](src/img/img_prompt.png) | ![Resposta do Claude](src/img/img_resposta.png) |

Mais exemplos, com prints, em [`prompts.md`](prompts.md). A apresentação completa está em
[`apresentacao.pdf`](apresentacao.pdf).

## Exemplos de uso

Em uma conversa com o Claude:

- "Salve a vaga de Analista de Dados Jr na Acme, remoto, com python e sql."
- "Minhas habilidades são python, sql e docker. Qual vaga combina mais comigo?"
- "Me candidatei na vaga 1." / "Como está meu funil?"
- "Remova as vagas duplicadas."

## Dados

- O banco `vagas.db` fica em `/data` no Docker (volume `vagas-data`) ou na pasta do
  servidor, sem Docker. O caminho pode ser trocado com a variável `VAGAS_DB`.
- Para apagar todas as vagas no Docker: feche o Claude e rode `docker volume rm vagas-data`.

## Solução de problemas

| Problema | Solução |
|---|---|
| `invalid tag ... must be lowercase` | O nome da imagem precisa ser em minúsculas |
| `No module named 'mcp.server.fastmcp'` | Use `mcp<2` no `requirements.txt` e reconstrua com `docker build --no-cache` |
| Servidor "Falhou" / "Server disconnected" | Docker Desktop fechado, ou nome da imagem no JSON diferente do `docker build -t` |
| Servidor não aparece no Claude | JSON com erro de sintaxe, ou Claude não foi fechado por completo |
| Menos tools do que o esperado | Imagem antiga: refaça o `docker build` e reinicie o Claude |

**Atenção:** em stdio nunca use `print()` no servidor, pois isso quebra a comunicação.
Use `logging` (saída em stderr).

## Evolução

Importar vagas colando o texto do anúncio, resources com o currículo, prompts MCP para
preparar entrevistas, lembretes de prazo e exportação para planilha.