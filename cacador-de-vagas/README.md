# Caçador de Vagas (MCP local)

Servidor MCP em Python que organiza minha busca de emprego: salva vagas, filtra,
ranqueia pelo meu perfil e lembra de cobrar retorno. Dados 100% locais (SQLite).

## Instalação
```bash
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## Testar no MCP Inspector
```bash
mcp dev server.py
```

## Conectar ao Claude Desktop
Settings → Developer → Edit Config, e adicione (caminhos absolutos; reinicie o app):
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
Windows: `C:\\caminho\\venv\\Scripts\\python.exe`.

## Tools
| Tool | O que faz |
|---|---|
| `adicionar_vaga` | Salva uma vaga (título, empresa, tecnologias, modalidade...) |
| `buscar_vagas` | Filtra por termo, status, modalidade e tecnologia |
| `atualizar_status` | Move a vaga no funil e registra observação com data |
| `definir_perfil` | Guarda minhas habilidades e modalidade preferida |
| `ranquear_vagas` | Ordena vagas abertas por compatibilidade (%) e mostra o que falta |
| `followups_pendentes` | Candidaturas paradas há N dias |
| `resumo_funil` | Contagem de vagas por etapa |

O banco `vagas.db` é criado na pasta do servidor (ou em `VAGAS_DB`, se definida).
**Atenção:** em stdio nunca use `print()` no servidor; use `logging`.
