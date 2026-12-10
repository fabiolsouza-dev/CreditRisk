# Skills para o Claude

Coleção de skills (arquivos `SKILL.md` com instruções e scripts) para uso no Claude e no Claude Code.

| Skill | Para que serve |
|---|---|
| [`analise-limite-credito-b2b`](skills/analise-limite-credito-b2b/SKILL.md) | Sugere limite de crédito, prazo e condições para clientes B2B (um cliente ou carteira), com score, bloqueios, concentração por grupo econômico, alçada e parecer. |
| [`redesign-portais-html`](skills/redesign-portais-html/SKILL.md) | Redesenha portais HTML existentes com design intencional e fora do visual padrão de IA, preservando conteúdo e funções. |

## Como instalar

**No Claude (claude.ai / app):** compacte a pasta da skill (ex.: `skills/analise-limite-credito-b2b`) em um `.zip` e envie na área de Skills das configurações, se a sua organização permitir.

**No Claude Code:** copie a pasta da skill para `~/.claude/skills/` (todas as sessões) ou para `.claude/skills/` dentro de um projeto.

## Avisos

- `analise-limite-credito-b2b`: os parâmetros em `references/politica_modelo.json` (pesos, faixas, percentuais, tetos e alçadas) são **exemplos não validados**. Troque pelos da política de crédito da sua empresa antes de usar em decisão real. A skill recomenda; a decisão de crédito é humana.
- Não publique neste repositório, se ele for público, a política de crédito real nem dados de clientes.

## Créditos

As skills são sínteses próprias, inspiradas (sem cópia de código) em projetos open source citados no fim de cada `SKILL.md`.

## Licença

MIT
