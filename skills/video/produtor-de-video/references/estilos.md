# Estilos

Um estilo é uma pasta com dois arquivos. As cenas não mudam quando o estilo
muda, porque os componentes só usam classes.

| estilo | cara | bom para |
|---|---|---|
| `documentario-historico` | papel envelhecido, molduras douradas, cópias com legenda, carimbos, letreiro datilografado, mapas de atlas antigo, grão; EB Garamond + Playfair Display | história, ficção especulativa tratada como história, biografia, geopolítica |
| `moderno-limpo` | fundo escuro liso, cartões claros, cantos suaves, um azul de destaque, sem grão; Inter + Montserrat | ciência, tecnologia, economia atual, explicativos |

## `estilo.css`
Define as classes usadas pelos componentes: `#root`, `.a`, `.h`, `.dsp`,
`.paper`, `.wall`, `.marble`, `.spot`, `.vig`, `.date`, `.ficha` (`.bf .n .t .d`),
`.frame` (`.in .glow`), `.print` (`.ph .lg`), `.panel` (`.pk .pt .ps .rule .lg .src`),
`.mapw`, `.lbl`, `.card` (`.k .tt`), `.big`, `.num`, `.stamp`, `.cred`, `.fade`.
Copie um estilo pronto e mude cores, fontes, bordas e sombras. Medidas
assumem 1920×1080. Texto de leitura ≥ 28 px.

## `estilo.json`
```json
{"nome": "...", "resumo": "uma frase para a sabatina",
 "fontes": {"texto": "'EB Garamond',Georgia,serif", "titulo": "'Playfair Display',Georgia,serif"},
 "paleta": {"tinta": "#1d140a", "papel": "#efe4c8", "vermelho": "#8e2b1f", "ouro": "#b8913a", "series": ["#8fa67a", "#a3392c", "..."]},
 "mapa": {"mar": "#b9c6bf", "terra": "#e6d8b6", "tinta": "#3b2c1c", "ondas": true, "papel": true, "vinheta": true,
          "fonte_cidade": "EB Garamond", "fonte_regiao": "Playfair Display"},
 "rua": {"saturacao": 30, "tingir": "#8a6a3a", "tingir_pct": 16},
 "grao": {"arquivo": "grao.png", "opacidade": 0.10},
 "fade_cena": 0.22,
 "ilustracao": {"retrato": "prefixo de prompt...", "foto_arquivo": "...", "cedula": "...", "bandeira": "..."},
 "som": {"carimbo": "termo de busca", "typing": "...", "whoosh-short": "...", "impacto": "..."}}
```
`paleta.series` alimenta os mapas (`"series:N"`) e as legendas. `ilustracao`
são os prefixos que `gerar_imagens.py` põe antes de cada prompt pelo `tipo`.
`som` são os termos que `baixar_sfx.py` usa para os efeitos dos componentes.

## Criar um estilo novo
Na sabatina, quando o usuário descreve outra cara ("jornal dos anos 30",
"neon cyberpunk", "caderno de viagem"): copie o estilo mais próximo para
`estilo/<nome>/` no projeto, ajuste o CSS e o JSON, monte uma cena de teste
com foto, ficha, carimbo e mapa, tire um snapshot e mostre ao usuário antes de
produzir o resto. Se ficar bom e servir para outros vídeos, proponha copiar
para `assets/estilos/` da skill.
