# FlowTask — Diagnóstico de Retenção e Conversão (Product Analytics Case Study)

## 1. Contexto Executivo
O **FlowTask** é um aplicativo multiplataforma (iOS, Android e Web) de organização pessoal e gestão de tarefas. Nos últimos 6 meses, o app recebeu **15.000 novos cadastros** impulsionados por tráfego pago e criadores de conteúdo.

Apesar do alto volume de aquisição, dois sintomas críticos travam o crescimento sustentável:
- **Churn D7 de ~68%**: a maioria dos usuários abandona o aplicativo na primeira semana.
- **Conversão para o Plano Pro de 2,4%–3,6% em 30 dias**: abaixo do benchmark de mercado para apps de produtividade (4% a 6%).

**Objetivo:** Investigar a jornada do usuário, identificar o gargalo de ativação, definir o **Aha! Moment** e propor um plano de ação com desenho de **Teste A/B** para elevar retenção e monetização.

---

## 2. Metodologia e Estrutura do Repositório
1. **Taxonomia de Eventos (Tracking Plan):** Definição dos 6 eventos-chave da jornada (`user_signed_up`, `onboarding_completed`, `task_created`, `task_completed`, `paywall_viewed`, `subscription_started`).
2. **Geração de Dados (`01_data_generator.py`):** Simulação calibrada de **15.000 usuários** (`data/users.csv`) e **144.341 eventos** (`data/events.csv`).
3. **Análise em SQL (`02_product_analysis.sql`):** Queries de funil de conversão, matriz de coorte (D1/D7/D14/D30), LTV por canal/plataforma, correlação do Aha! Moment e abandono de paywall.
4. **Dashboard Interativo (`03_dashboard.py`):** Painel em Streamlit + Plotly com filtros por canal e plataforma, funil, heatmap de coorte e análise de paywall.

---

## 3. Taxonomia de Eventos (Tracking Plan)
| Evento | Quando Dispara | Propriedades Principais |
|---|---|---|
| `user_signed_up` | Usuário conclui o cadastro | `user_id`, `platform` (`iOS`, `Android`, `Web`), `acquisition_channel` (`Orgânico`, `Instagram Ads`, `TikTok`, `Indicação`) |
| `onboarding_completed` | Usuário finaliza configuração inicial | `user_id`, `goal_selected` (`Trabalho`, `Estudos`, `Pessoal`), `time_spent_sec` |
| `task_created` | Usuário cria uma tarefa | `user_id`, `has_due_date` (boolean), `has_reminder` (boolean), `used_template` (boolean) |
| `task_completed` | Usuário marca tarefa como concluída | `user_id`, `days_since_signup` |
| `paywall_viewed` | Usuário visualiza a tela de assinatura Pro | `user_id`, `trigger_source` (`Limite de projetos`, `Lembrete recorrente`, `Banner`) |
| `subscription_started` | Usuário conclui assinatura paga | `user_id`, `plan_type` (`Mensal`, `Anual`), `price_brl` |

---

## 4. Principais Descobertas

### A. Funil de Conversão (Onde os usuários morrem)
- **Cadastro → Onboarding:** 78,4% concluem o onboarding.
- **Onboarding → 1ª Tarefa:** 51,8% criam a primeira tarefa — **primeiro grande vazamento (~26% da base)** cai em uma tela em branco pós-onboarding sem saber por onde começar.
- **1ª Tarefa → Conclusão:** 45,8% concluem uma tarefa.
- **Paywall → Assinatura:** 20,5% chegam ao paywall e apenas uma fração converte para o plano Pro.

### B. Segmentação por Canal e Plataforma
- **TikTok:** alto volume de instalações, mas **retenção D7 de ~12%** (tráfego curioso, baixa intenção).
- **Web (Desktop):** taxa de conversão para o plano Pro **~2,5x maior** que Mobile (`iOS`/`Android`), pois usuários organizam fluxos de trabalho mais complexos.

### C. Descoberta do Aha! Moment
Cruzando o comportamento nas primeiras 48h com a retenção no Dia 30 (D30):
- **Sem Aha! Moment (tarefas soltas / sem lembrete):** ~8% de retenção D30.
- **Com Aha! Moment (≥ 3 tarefas com `has_reminder = true` e ≥ 1 tarefa concluída em 48h):** **~46% de retenção D30** (quase 6x mais).
- *Insight:* o valor real do FlowTask não é apenas anotar tarefas, mas **ser lembrado e concluir**.

### D. Gargalo no Paywall
- Cerca de **70%+ dos usuários** que clicam em **Lembrete recorrente** abandonam o paywall sem assinar, mas continuam usando o app. O desejo pela funcionalidade existe, porém a ausência de um **Free Trial de 7 dias** trava a conversão.

---

## 5. Impacto Financeiro Estimado
Considerando a base de 15.000 cadastros/semestre e ticket médio ponderado (Mensal R\$ 19,90 / Anual R\$ 149,90):
- Elevar a taxa de **Aha! Moment** de 22% para 32% e introduzir o **Trial de 7 dias** no gatilho de Lembrete Recorrente tem potencial para aproximar a conversão Pro do benchmark de **4,5%–5,0%** (+200 a +350 novos assinantes por semestre), além de reduzir o CAC efetivo ao realocar 30% da verba do TikTok para Web/Search.

---

## 6. Próximos Passos & Desenho de Teste A/B

### Ação 1 (Produto / UX — Ativação)
Substituir a tela em branco pós-onboarding por **3 templates prontos** baseados no `goal_selected` (`Trabalho`, `Estudos` ou `Pessoal`), já com lembretes pré-configurados.
- **Hipótese:** Apresentar um template pré-preenchido com 3 tarefas e 1 lembrete ativo logo após o onboarding elevará a taxa de usuários atingindo o Aha! Moment em 48h de **22% para 32%**.
- **Métrica Primária:** % de usuários com ≥ 3 tarefas com lembrete e ≥ 1 conclusão em 48h.
- **Métrica Guarda-chuva:** Taxa de desinstalação / abandono no D1.

### Ação 2 (Growth — Monetização)
Introduzir **Free Trial de 7 dias** do plano Pro especificamente quando o usuário tentar configurar o primeiro **Lembrete Recorrente**.

### Ação 3 (Aquisição — Marketing)
Realocar **30% da verba de anúncios do TikTok** para campanhas focadas em **Desktop/Web (Google Search e YouTube)**, onde o LTV é comprovadamente maior.

---

## Como Executar Localmente
```bash
pip install -r requirements.txt
python 01_data_generator.py
streamlit run 03_dashboard.py
```
