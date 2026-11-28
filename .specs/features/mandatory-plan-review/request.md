# Request

Fala, tudo meu, truta. É o seguinte: é algo que eu já tinha notado antes. Acho que talvez a gente até tenha um briefing aqui, mas é o seguinte: quando tivermos um app, um planejamento a ser feito, acho que temos a opção de rodar subagentes para verificar o plano, tentar encontrar gaps, tentar quebrar o plano, tentar encontrar praticamente problemas do plano para que a gente possa corrigir antes da implementação.

Eu acho que hoje nosso workflow só sugere isso, mas não obriga. Eu gostaria que isso fosse, de fato, um processo trivial de nosso planejamento de tarefas.

## Answers given on 2026-11-28

- When must the adversarial plan review be mandatory? "Todo plano de feature (Recomendado)" - every
  `plan.md` of `wtk-lean` is reviewed before human approval; only checks-only features stay out.
- Who sets the reviewers? "Padrão automático (Recomendado)" - a default reviewer from the role table
  is dispatched without asking (verifier; verifier-risk on a risk surface); reviewers named in the
  request replace the default.
- Who decides which findings enter `plan.md`? "Planner corrige, você vê tudo (Recomendado)" - the
  planner applies the valid blockers and nits, records each in the disposition table, and presents the
  revised plan; changed `Landing` decisions become a question. One stop: the approval.

Captures: none
