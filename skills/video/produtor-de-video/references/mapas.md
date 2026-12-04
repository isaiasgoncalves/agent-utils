# Mapas

Dois tipos, os dois feitos de dados reais e no tom do estilo.

## 1. Atlas de região (IBGE) — `mapas.py`
Uma vez por projeto: `python3 <SKILL>/scripts/baixar_malhas.py` (municípios em
duas resoluções, estados, centroides com nome e UF, países e rios).

Depois descreva os mapas em `geo/mapas.json`:
```json
{
 "categorias": {"br": {"nome": "Brasil", "cor": "series:0"},
                "cv": {"nome": "Território do Comando", "cor": "series:1"}},
 "estados": {
   "inicio": {"padrao": "br"},
   "cerco":  {"herda": "inicio", "municipios": {"Maracanaú/CE": "cv", "Pacatuba/CE": "cv"}},
   "queda":  {"herda": "cerco", "uf": {"RJ": "cv"}, "municipios": {"Fortaleza/CE": "cv"}}
 },
 "mapas": {
   "gfor": {"centro": [-38.62, -3.84], "largura_graus": 1.05, "malha": "int", "estado": "inicio",
            "transicoes": [{"para": "cerco", "origem": "Itaitinga/CE"}, {"para": "queda", "origem": "Fortaleza/CE"}],
            "cidades": [["Fortaleza/CE", 38, "d"], ["Caucaia/CE", 34, "e"], ["Pecém", -38.85, -3.55, 28, "e"]],
            "regioes": [], "mares": [["OCEANO ATLÂNTICO", -38.33, -3.62, 34]]},
   "br": {"centro": [-54, -14.5], "largura_graus": 45, "malha": "min", "estado": "queda",
          "regioes": [["BRASIL", -52, -11, 56]], "rios": true}
 }
}
```
- `categorias`: o que as cores significam. `"series:N"` usa a cor N da paleta
  do estilo (o mapa troca de cor junto com o estilo); hex fixo também vale.
- `estados`: quem é o quê em cada momento da história. `herda` + `uf` +
  `municipios` ("Nome/UF" ou código IBGE). Sem categorias = mapa de localização.
- `transicoes`: cada uma vira uma camada que se pinta no vídeo, em ondas a
  partir de `origem`. `grupos` (padrão 24) = quantas ondas.
- `cidades`: `["Nome/UF", tamanho, lado]` acha o município; ou
  `["Rótulo", lon, lat, tamanho, lado]` para um ponto qualquer. Lado: d, e, c.
- `largura_graus`: quanto de longitude cabe na largura do quadro (1 = metrópole,
  8–20 = região, 45–70 = Brasil). `malha`: `min` para país inteiro, `int` para
  o resto. Outro país: `"malha": "geo/x.geojson", "campo_id": "id"`.
- `rios`, `escurecer`, `paises` (vizinhos; padrão nos mapas largos).

`python3 <SKILL>/scripts/mapas.py [nome ...]` grava `assets/mapas/<nome>.jpg`,
`<nome>-rot.png` e `geo/mapas/<nome>.json` (projeção, camadas, `pontos` das
cidades em pixels).

Na cena:
```python
s.mapa("m", "gfor")                                    # base + rótulos
s.painel("pn", "Março de 2067", "Fortaleza", "O cerco pelo sul", legenda("br", "cv"), .6,
         saida=s.W("governo") - .3, fonte="Malha municipal IBGE · cenário fictício")
s.pintar("m", "gfor", 0, s.W("cercou"), dur=2.2)       # camada 0 (inicio -> cerco)
x, y = proj("gfor", *municipio("Fortaleza", "CE"))
s.camera("m", x, y, 1.8, s.W("fortaleza"), centro=(1270, 540))   # painel à esquerda
```
"Um mapa por cena, focado no essencial": enquadre só a região da cena,
rotule só as cidades faladas, e pinte no instante em que a fala diz.

## 2. Cidade com ruas reais — `mapa_ruas.py`
```bash
python3 <SKILL>/scripts/mapa_ruas.py rio --centro -43.228,-22.909 --zoom 16 --escala 3 \
   --areas geo/bairros.geojson --campo nome --pontos '{"São Januário": [-43.2285, -22.8908]}'
```
Tiles Esri (`esri-ruas`, `esri-satelite`, `esri-cinza`), em cache em
`geo/tiles/`, tingidos pelo estilo. `--areas` desenha polígonos (bairros de
um GeoJSON) em `info["areas"]`; `--pontos` dá posições em pixel. Na cena use
`info = s.mapa("r", "rio")` e `info["pontos"]["São Januário"]` para marcadores
e câmera. Bairros do Rio, de SP etc. costumam estar nos portais de dados abertos
das prefeituras (GeoJSON). Créditos do mapa base entram no `creditos.py`.
