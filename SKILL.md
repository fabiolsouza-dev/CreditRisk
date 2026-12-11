---
name: redesign-portais-html
description: Redesenha portais e páginas HTML existentes (intranet, dashboards, hubs de links, formulários) com design intencional e fora do visual padrão de IA, preservando conteúdo e funções.
---

# Redesign de portais HTML (anti "cara de IA")

Objetivo: pegar um portal HTML que já existe e devolvê-lo com design de produto sério — feito para aquele uso e aquele público — sem perder nenhum conteúdo, link, script ou dado.

Por que o visual de IA acontece: sem restrições, o modelo gera a "média estatística" da web 2019-2024 (Inter, roxo/índigo, cards arredondados iguais, sombra difusa, gradiente). A correção é decidir a estratégia antes da estética e checar o resultado renderizado contra uma lista de vícios.

## 0. Regras que vencem todo o resto

1. **Preservar a verdade do portal.** Todo texto, número, link, `href`, `id`, `name` de formulário, `onclick`, `<script>` e integração continua funcionando. Não inventar dados, métricas, depoimentos nem textos novos; se um texto parecer ruim, sugerir a troca e perguntar.
2. **Redesign substitui; refinamento preserva.** Perguntar qual dos dois o usuário quer se não estiver claro. Nunca fazer "meio termo" (polir o visual antigo pela metade).
3. **Identidade da marca manda.** Se houver manual de marca, cores ou fonte corporativa, elas têm prioridade sobre qualquer gosto pessoal ou regra desta skill.
4. **Trabalhar numa cópia.** O original fica intacto; o resultado sai como novo arquivo (ex.: `portal_v2.html`).
5. **Arquivo único e autocontido** quando o original for assim (CSS e JS embutidos), para continuar funcionando na intranet.

## 1. Diagnóstico do original (antes de mexer)

Ler o HTML inteiro e registrar, em poucas linhas:
- **Tipo de superfície** (define o nível de ousadia):
  - *Operar* — dashboards, painéis, hubs de sistemas, formulários, admin. Prioridade: escaneabilidade, densidade adequada, consistência. A marca aparece nos detalhes, não em efeitos.
  - *Ler* — comunicados, manuais, FAQ, políticas. Prioridade: leitura confortável (linha de 65–75 caracteres, hierarquia clara).
  - *Convencer* — página de campanha, lançamento interno. Aqui cabe mais expressão.
- **Público e cenário de uso**: quem usa, em que tela (monitor de escritório, TV de operação, celular), com que frequência.
- **A ação principal** de cada tela (ex.: "achar o sistema certo em 3 segundos").
- **Inventário**: seções, links, formulários, tabelas, gráficos, scripts e dependências externas (CDNs, APIs).
- **Vícios atuais** encontrados (usar a lista da seção 4).
- Renderizar o original (seção 5) e olhar o screenshot antes de propor algo.

## 2. Perguntas (só as que mudam o resultado)

Usar a ferramenta de perguntas, com 2–4 opções cada, no máximo 3 perguntas, e só se o contexto não responder:
- Redesign completo ou refinamento do visual atual?
- Há identidade visual obrigatória (cores, fonte, logo)?
- O portal roda em ambiente sem internet (fontes/CDN bloqueados)?
- Modo claro, escuro ou os dois?

## 3. Direção (decidir em palavras antes do código)

Escrever em prosa curta, antes de qualquer CSS:
1. **3 a 5 adjetivos** que o portal deve transmitir (ex.: "preciso, sóbrio, rápido, confiável") e uma essência em 3 palavras.
2. **Gerar 3 direções possíveis**, da mais óbvia à mais incomum, e **descartar a mais óbvia** (é a zona da "cara de IA"). Escolher uma e se comprometer com ela.
3. **Tipografia**: uma fonte de títulos com personalidade + uma de texto bem legível; máximo 2–3 famílias. Evitar Inter, Roboto, Arial e fonte do sistema como voz principal, salvo se for a fonte corporativa. Escala modular com razão declarada (ex.: 1,25). Números de tabela com `font-variant-numeric: tabular-nums`.
4. **Cor**: definir em OKLCH ou HEX com papéis fixos — `bg`, `surface`, `fg`, `muted`, `border`, `accent`, `accent-fg`, `success`, `warning`, `error`. Uma cor dominante, um acento forte usado com parcimônia (~60-30-10). Fugir da faixa roxo/índigo/violeta salvo se for a marca. Hierarquia primeiro em tons neutros; acento por último.
5. **Tokens** em variáveis CSS (`:root`): fontes, escala de tipo, unidade de espaçamento (ex.: 4 ou 8 px), no máximo 2 raios, UMA abordagem de profundidade (borda definida OU sombra suave, nunca as duas no mesmo elemento), durações e curvas de animação. Nada de cor ou px solto fora dos tokens.
6. **Movimento assinatura**: nomear UM detalhe que torna o portal memorável e próprio (ex.: barra de busca de sistemas com atalho de teclado; régua tipográfica forte nos títulos de seção; tabela com cabeçalho fixo bem desenhado). Só um.

## 4. Lista de vícios "cara de IA" (não usar por reflexo)

Estrutura:
- Grade de cards iguais (ícone + título + texto) como estrutura da página inteira; cards dentro de cards.
- Template "número gigante + rótulo pequeno + estatísticas + acento" sem necessidade real.
- Rótulo pequeno ("eyebrow"/kicker) em cima de todo título.
- Numeração decorativa de seções (01 / 02 / 03) quando a ordem não importa.
- Tudo centralizado numa coluna de largura máxima; espaçamento idêntico em todo lugar.
- Modal para tarefa que não precisa interromper.

Superfície:
- Gradiente roxo/azul, texto com gradiente, "glassmorphism" decorativo, brilhos radiais e grades de fundo sem função.
- Barra colorida só num lado do card (borda lateral de destaque).
- Borda fina + sombra difusa no mesmo elemento; sombra colorida "neon"; sombra dura deslocada sem estética neobrutalista.
- Raio enorme (> 16 px) em cards pequenos; fundo creme/bege por reflexo.
- Emoji ou caractere Unicode no lugar de ícones; misturar estilos de ícone. Usar uma biblioteca só (ex.: Lucide, Phosphor, Tabler) com traço e peso consistentes, ou SVG próprio.
- Monoespaçada como "fantasia de tecnologia" (só para código, dados ou medidas).
- Ponto pulsante de status, marquee automático ou contador animado em dado que não é ao vivo.
- Animação em tudo, easing elástico/bounce, mesma entrada repetida em cada seção.
- Escuro ou claro escolhido "por categoria" — escolher pelo cenário de uso.

Componentes:
- Botões só no estado de repouso; botões coloridos por significado em vez de hierarquia (primário / secundário / terciário).
- Placeholder no lugar de label em formulários.
- Colunas numéricas centralizadas ou sem numerais tabulares.
- Foco de teclado removido sem substituto.

## 5. Construção e verificação

1. Escrever o `:root` de tokens primeiro, depois o layout, depois os componentes.
2. Cada componente interativo com estados completos: padrão, hover, ativo, foco visível, desabilitado, carregando, erro, vazio.
3. Detalhes que denunciam "montado" vs "projetado" — tematizar com a paleta: seleção de texto (`::selection`), `accent-color`, barras de rolagem, anel de foco, `text-underline-offset`.
4. Movimento: ease-out abaixo de 300 ms, animar só `transform` e `opacity`, respeitar `prefers-reduced-motion`. No máximo um momento de movimento autoral.
5. Fontes: carregar do Google Fonts/Fontshare; se o portal rodar sem internet, embutir a fonte em base64 ou declarar uma pilha de fallback adequada e avisar o usuário.
6. Acessibilidade (critério de aprovação, não opcional): contraste ≥ 4,5:1 em texto e ≥ 3:1 em texto grande; alvos de clique ≥ 24 px; navegação por teclado; cor nunca como único sinal; labels reais.
7. **Renderizar e olhar.** Com Playwright (Python ou Node; instalar com `pip install playwright --break-system-packages && playwright install chromium` se faltar), tirar screenshots do original e da nova versão em 1440, 1024, 768 e 390 px de largura; ler o console em busca de erros de JS. Olhar as imagens de verdade, corrigir tudo o que uma olhada mostrar, e só então olhar de novo.
8. **Teste de regressão funcional**: comparar o inventário da seção 1 com a nova versão — mesmos links (contar `href`), mesmos campos de formulário, mesmos scripts e IDs que o JS usa. Listar qualquer diferença.

## 6. Autoauditoria antes de entregar

- Passar a nova versão pela lista da seção 4; se algum vício aparecer sem justificativa da marca ou do briefing, refazer aquele trecho.
- Olhar a estrutura "crua" (sem cores): ainda parece o template padrão de IA? Se sim, a mudança foi só de pele — rever o layout.
- Conferir se a ação principal de cada tela é encontrável em segundos.
- Conferir os adjetivos escolhidos contra o screenshot, como se visse pela primeira vez.

## 7. Entrega

- Novo arquivo HTML (o original intacto) + screenshots antes/depois lado a lado.
- Resumo curto: direção escolhida e por quê, tokens principais (fontes e cores), o movimento assinatura, o que mudou de estrutura, e qualquer limitação ou pendência (ex.: fonte que precisa de internet, texto que sugeri trocar).
- Ser honesto sobre o que não foi possível verificar (ex.: integração com API que não roda fora da intranet).

## Créditos e fontes de inspiração

Síntese adaptada (paráfrase, não cópia) de skills públicas do GitHub:
- anthropics/skills — `frontend-design` (Anthropic)
- pbakaus/impeccable — modos de superfície, refinamento vs redesign, "craft floor" (Apache 2.0)
- samber/cc-skills — `frontend-design-deslop`: estratégia antes da estética, tokens, lista de vícios (MIT)
- Leonxlnx/taste-skill — `design-taste-frontend` (MIT)
- ConardLi/web-design-skill — `web-design-engineer` (MIT)
