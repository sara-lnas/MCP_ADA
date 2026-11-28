# Prompts de utilização

> Respostas abaixo foram geradas rodando as tools do servidor. Substitua/complete com
> prints do seu Claude Desktop antes de entregar.

## 1. Cadastrar vagas
**Pergunta:** "Salva uma vaga: Analista de Dados Jr na Acme, remoto, São Paulo, R$ 5000, com python, sql e power bi."
**Resposta:** Vaga #1 salva: Analista de Dados Jr @ Acme (status: interessada).

## 2. Definir perfil e ranquear
**Pergunta:** "Minhas habilidades são Python, SQL e Docker, e prefiro remoto. Qual vaga combina mais comigo?"
**Resposta:**
```
77% - #1 [interessada] Analista de Dados Jr @ Acme (remoto | São Paulo | R$ 5000)
   faltam: power bi
50% - #2 [interessada] Dev Backend @ Beta (híbrido | Barueri)
   faltam: aws, django
```

## 3. Atualizar status
**Pergunta:** "Me candidatei na vaga 1, enviei o CV hoje."
**Resposta:** Vaga #1 agora está como 'candidatado'.

## 4. Busca filtrada
**Pergunta:** "Mostre as vagas que pedem python."
**Resposta:** lista as vagas #2 e #1 com status e modalidade.

## 5. Funil
**Pergunta:** "Como está meu funil?"
**Resposta:**
```
Funil de vagas:
- interessada: 1
- candidatado: 1
Total: 2
```

## 6. Follow-up
**Pergunta:** "Alguma candidatura sem resposta há mais de 7 dias?"
**Resposta (dentro do prazo):** Nenhuma candidatura parada há 7+ dias.

## 7. Casos de erro e limite
- **Pergunta:** "Marque a vaga 1 como 'contratado'."
  **Resposta:** Status inválido. Use um destes: interessada, candidatado, entrevista, oferta, recusada, descartada.
- **Pergunta:** "Busque vagas de 'astronauta'."
  **Resposta:** Nenhuma vaga encontrada com esses filtros.
- **Pergunta:** "Ranqueie as vagas" (sem perfil definido).
  **Resposta:** Defina seu perfil primeiro com definir_perfil.
