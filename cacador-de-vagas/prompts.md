# Prompts de utilização (modelo CPTF)

CPTF = **C**ontexto · **P**ersona · **T**arefa · **F**ormato

> As respostas abaixo são o que as tools do servidor retornam. Substitua/complete com
> prints do seu Claude Desktop antes de entregar.

---

## Prompt completo (fluxo inteiro)

**Contexto:** Estou procurando emprego na área de dados em São Paulo (aceito remoto, híbrido ou presencial). Tenho um servidor MCP local chamado "cacador-de-vagas" que guarda minhas vagas num banco SQLite. Encontrei 4 vagas interessantes:
1) Analista de Dados Júnior, Petroplus, presencial (São Paulo - Itaim Bibi), salário a combinar, tecnologias/ferramentas: excel avançado, power query, power bi, sql, python, ia. 
2) Analista de Dados Júnior (Operations), Shopee, híbrido (São Paulo), salário não informado, tecnologias/ferramentas: sql, google sheets, excel, data warehouse, python.
3) Analista de Compras e Dados Júnior, Seletiva Serviços e Recursos Humanos, presencial (Piracicaba, SP), salário a combinar, tecnologias/ferramentas: excel intermediário, erp, marketplaces, ia.
4) Engenheiro(a) de Dados Júnior (Time de Riscos), CERC, híbrido (São Paulo), salário não informado, tecnologias/ferramentas: sql, python, power bi, databricks (data lake), etl/elt, apis, rpa.
Minhas habilidades: python, sql, docker, excel. Prefiro remoto e/ou hibrido.

**Persona:** Atue como um consultor de carreira e recrutador sênior de tecnologia, objetivo e honesto sobre pontos fracos.

**Tarefa:** Use as ferramentas do servidor para (a) cadastrar as 4 vagas, (b) salvar meu perfil, (c) ranquear as vagas pela compatibilidade, (d) marcar a melhor vaga como "candidatado" e (e) mostrar meu funil. Depois diga qual vaga priorizar e o que devo estudar para melhorar minha pontuação.

**Formato:** Responda em português, com passos numerados do que foi feito, uma tabela (vaga | compatibilidade | o que falta) e, no final, uma recomendação de no máximo 3 linhas.

Resultado: 

![alt text](<Captura de tela 2026-11-28 192836-1.png>)

**Tools acionadas:** adicionar_vaga (x3), definir_perfil, ranquear_vagas, atualizar_status, resumo_funil

---
<!-- 
## Pergunta 1: Cadastrar uma vaga -->

**Contexto:** Vi uma vaga hoje e quero guardá-la no meu servidor de vagas.
**Persona:** Você é meu assistente de organização da busca de emprego.
**Tarefa:** Salve a vaga de Analista Júnior de Planejamento De Transportes na empresa Shopee, híbrido, São Paulo, com as tecnologias excel, sql e power bi.
**Formato:** Confirme em uma frase com o número da vaga.

Resultado: 

![alt text](<Captura de tela 2026-11-28 200117.png>)

**Tool:** `adicionar_vaga`
**Resposta:** Vaga #1 salva: Analista Júnior de Planejamento De Transportes @ Shoppe (status: interessada).

## Pergunta 2: Perfil e ranking

**Contexto:** Já tenho 1 vaga salva (Analista de Dados Jr na Shopee). Sei python, sql e docker, e prefiro trabalho remoto e hibrido.
**Persona:** Aja como recrutador que avalia candidatos com franqueza.
**Tarefa:** Salve meu perfil e me diga qual vaga combina mais comigo e o que falta para cada uma.
**Formato:** Lista ordenada da maior para a menor compatibilidade, com a porcentagem e as tecnologias que faltam.

Resultado: 

![alt text](<Captura de tela 2026-11-28 193802.png>)

**Tools:** `definir_perfil`, `ranquear_vagas`
**Resposta:**
```
77% - #1 [interessada] Analista de Dados Jr @ Acme (remoto | São Paulo | R$ 5000)
   faltam: power bi
50% - #2 [interessada] Dev Backend @ Beta (híbrido | Barueri)
   faltam: aws, django
```

## Pergunta 3: Atualizar o funil

**Contexto:** Hoje enviei meu currículo para a vaga da Cerc pelo site da empresa.
**Persona:** Você é meu assistente de organização.
**Tarefa:** Marque a vaga 1 como candidatado e registre a observação "CV enviado pelo site".
**Formato:** Uma frase de confirmação.

Resultado: 

![alt text](<Captura de tela 2026-11-28 193941.png>)

**Tool:** `atualizar_status`
**Resposta:** Vaga #1 agora está como 'candidatado'.

## Pergunta 4: Busca filtrada

**Contexto:** Quero focar nas vagas que usam power bi, mas só nas hibridas.
**Persona:** Aja como analista que filtra oportunidades para mim.
**Tarefa:** Liste as vagas salvas que pedem power bi e são hibridas.
**Formato:** Lista simples com número, status, título, empresa e salário.

Resultado:

 ![alt text](<Captura de tela 2026-11-28 195405.png>)

**Tool:** `buscar_vagas` (tecnologia="python", modalidade="remoto")
**Resposta:** #1 [candidatado] Analista de Dados Jr @ Acme (remoto | São Paulo | R$ 5000)

## Pergunta 5: Funil e cobranças

**Contexto:** Faz alguns dias que estou me candidatando e quero saber como estou.
**Persona:** Seja meu coach de busca de emprego, direto e motivador.
**Tarefa:** Mostre meu funil e diga se alguma candidatura está sem resposta há mais de 7 dias.
**Formato:** Primeiro o funil em lista, depois uma frase dizendo quem devo cobrar hoje.

Resultado: 

![alt text](<Captura de tela 2026-11-28 195550.png>)

**Tools:** `resumo_funil`, `followups_pendentes`
**Resposta:**
```
Funil de vagas:
- interessada: 1
- candidatado: 1
Total: 2
Nenhuma candidatura parada há 7+ dias.
```

---

## Casos de erro e limite

- **Pedido:** "Marque a vaga 1 como contratado."
  **Resposta:** Status inválido. Use um destes: interessada, candidatado, entrevista, oferta, recusada, descartada.
- **Pedido:** "Busque vagas de astronauta."
  **Resposta:** Nenhuma vaga encontrada com esses filtros.
- **Pedido:** "Ranqueie as vagas" (sem perfil salvo).
  **Resposta:** Defina seu perfil primeiro com definir_perfil.
