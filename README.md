# Núcleo Multiagente Jurídico v2

Protótipo funcional de um núcleo de atendimento jurídico utilizando arquitetura multiagente com Inteligência Artificial.

O objetivo do projeto é validar um fluxo onde diferentes agentes especializados trabalham em conjunto para receber mensagens de clientes, compreender o contexto jurídico, classificar demandas, identificar situações sensíveis e preparar informações organizadas para análise de um advogado humano.

---

## Objetivo do Projeto

Este projeto simula um atendimento jurídico inicial semelhante a um fluxo via WhatsApp/API Meta, considerando usuários que podem possuir baixa escolaridade ou dificuldade em explicar problemas jurídicos.

A IA deve:

- interpretar mensagens simples e com possíveis erros;
- acolher o usuário;
- coletar informações importantes;
- classificar o tipo de problema jurídico;
- identificar urgência;
- detectar casos sensíveis;
- gerar resumo estruturado para o advogado.

---

# Arquitetura Multiagente

O sistema é dividido em agentes especializados:

## RecepcaoAgent

Responsável pelo primeiro contato.

Funções:

- acolher o usuário;
- utilizar linguagem simples;
- evitar respostas jurídicas prematuras;
- coletar informações iniciais.

---

## TriagemAgent

Responsável por entender o problema informado.

Identifica:

- área jurídica;
- categoria do problema;
- palavras-chave;
- urgência;
- informações faltantes.

Exemplos:

- Trabalhista
- Família
- Criminal
- Tributário
- Civil

---

## CategoriaAgent

Responsável pelo aprofundamento do caso.

Exemplo:

Caso trabalhista:

- demissão de gestante;
- ausência de FGTS;
- horas extras;
- trabalho sem carteira assinada.

Solicita informações importantes antes do encaminhamento.

---

## SensivelAgent

Responsável pela análise de risco.

Detecta situações como:

- prazos judiciais próximos;
- audiência;
- prisão;
- ameaça;
- violência;
- gestante;
- valores elevados.

Pode recomendar encaminhamento humano.

---

## ResumoAgent

Gera uma síntese estruturada para o advogado.

Inclui:

- relato principal;
- classificação;
- urgência;
- informações coletadas;
- dados pendentes.

---

# Fluxo do Sistema


Cliente
 ↓
Recepção
 ↓
Triagem
 ↓
Categoria Jurídica
 ↓
Análise Sensível
 ↓
Resumo para Advogado


---

# Tecnologias utilizadas

- Python
- Arquitetura baseada em agentes
- Ollama
- Llama 3.2
- OpenAI API (opcional)
- SQLite
- dotenv
- Rich Console
- Pytest

---

# Integração com Inteligência Artificial

Inicialmente foi planejado utilizar a API da OpenAI.

Durante os testes foi identificado que a API necessita de créditos ativos para utilização.

Para continuar o desenvolvimento e validar o funcionamento dos agentes sem custo, foi integrado suporte ao Ollama executando modelos localmente.

Modelo utilizado nos testes:

```
llama3.2:3b
```

Dessa forma o sistema possui dois modos:

- IA local gratuita via Ollama
- IA via OpenAI API

---

# Configuração do ambiente

Clone o projeto:

```powershell
git clone URL_DO_REPOSITORIO
```

Entre na pasta:

```powershell
cd nucleo-multiagente-juridico-v2
```

Crie ambiente virtual:

```powershell
python -m venv .venv
```

Ative:

Windows:

```powershell
.\.venv\Scripts\Activate.ps1
```

Instale dependências:

```powershell
pip install -r requirements.txt
```

---

# Configuração das variáveis

Copie:

```powershell
copy .env.example .env
```

Configuração usando Ollama:

```env
MOCK_LLM=false

LLM_PROVIDER=ollama

OLLAMA_MODEL=llama3.2:3b
```

---

# Instalar modelo local

Instalar Ollama:

https://ollama.com


Baixar modelo:

```powershell
ollama pull llama3.2:3b
```


Testar:

```powershell
ollama run llama3.2:3b
```

---

# Executar o projeto

Rodar:

```powershell
python main.py
```


Menu disponível:

```
1 - Iniciar conversa manual
2 - Ver histórico
3 - Simular fluxo profissional completo
4 - Inspecionar conversa
0 - Sair
```

---

# Teste sugerido

Exemplo de usuário:

```
oi preciso de ajuda
```

Depois:

```
trabalhei dois anos numa loja e nunca assinaram minha carteira
```

O sistema deve:

- entender a linguagem simples;
- identificar problema trabalhista;
- acionar triagem;
- aprofundar informações;
- verificar risco;
- gerar resumo.

---

# Banco de Dados

As conversas são armazenadas em SQLite contendo:

- mensagens;
- histórico;
- classificações;
- decisões dos agentes;
- resumo final.

---

# Status Atual

Implementado:

✔ Arquitetura multiagente  
✔ Comunicação entre agentes  
✔ Integração com IA local  
✔ Classificação jurídica inicial  
✔ Detecção de casos sensíveis  
✔ Geração de resumo para advogado  
✔ Histórico persistente  


Melhorias futuras:

- Integração WhatsApp/API Meta
- Interface Web
- Base jurídica com RAG
- Validação com especialistas jurídicos
- Melhoria dos prompts
- Testes com usuários reais


---

Projeto em desenvolvimento .....