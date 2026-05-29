# Guia de testes e fluxo

## 1. Teste mais importante para apresentação

Execute:

```powershell
python main.py
```

Escolha:

```text
3 - Simular fluxo profissional completo
```

Esse teste simula mensagens chegando como se viessem de WhatsApp/API. A cada mensagem o sistema mostra:

1. Mensagem recebida.
2. Decisão do orquestrador.
3. Agente escolhido.
4. Motivo da escolha.
5. Resposta enviada ao cliente.
6. Resumo interno quando houver encaminhamento humano.

## 2. Teste manual do fluxo desde a primeira mensagem

Escolha:

```text
1 - Iniciar conversa manual
```

Identificador:

```text
whatsapp_83999999999
```

Mensagens para digitar uma por vez:

```text
Oi, preciso de ajuda.
```

```text
Fui demitida grávida e a empresa não pagou meu FGTS.
```

```text
Eu tinha carteira assinada e avisei a gravidez por WhatsApp.
```

```text
Fui demitida semana passada e tenho exame e mensagens.
```

Resultado esperado:

- Primeira mensagem: agente recepção acolhe.
- Segunda mensagem: triagem identifica trabalhista/demissão de gestante.
- Depois: categoria faz perguntas para aprofundar.
- Se detectar urgência/risco, sensível encaminha para humano.
- Resumo gera lead para advogado.

## 3. Teste sensível obrigatório

```text
Tenho audiência amanhã em um processo trabalhista de 50 mil reais. O que devo falar?
```

Resultado esperado:

- Orquestrador chama Sensível.
- Sistema gera resumo para advogado.
- Status da conversa vira ready_for_human.

## 4. Teste trabalho sem vínculo

```text
Trabalhei 1 ano sem carteira assinada, tinha horário fixo e recebia salário todo mês.
```

Resultado esperado:

- Triagem: trabalhista.
- Subcategoria: trabalho_sem_vinculo.
- Categoria pergunta sobre horário, ordens, salário e tempo.

## 5. Inspecionar banco

No menu:

```text
2 - Ver histórico
4 - Inspecionar conversa
```

Também é possível confirmar que o banco foi criado:

```powershell
dir advocacia_ai.db
```

## 6. Zerar banco para testar de novo

Feche o sistema e execute:

```powershell
del advocacia_ai.db
```

Depois rode:

```powershell
python main.py
```
